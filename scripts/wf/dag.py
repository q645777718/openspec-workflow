"""DAG scheduling: serial, read-only parallel, isolated parallel.

Execution metadata only (leases, waves). The workpad stays the single
authoritative state source; a lease is not a status.
"""

from __future__ import annotations

import json
import os
import time
import uuid
from pathlib import Path

import task_graph as TG

from .errors import Rejected

MODES = ("serial", "read_only_parallel", "isolated_parallel")


def _pid_alive(pid) -> bool:
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return True  # unknown owner: stay conservative
    if pid <= 0:
        return True
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return True
    return True


def graph_mode(graph: dict) -> str:
    mode = (graph.get("collaboration") or {}).get("mode", "serial")
    if mode not in MODES:
        raise Rejected(f"unknown collaboration mode: {mode!r}")
    return mode


def _is_done(task: dict) -> bool:
    return task.get("status") == "done"


def _read_only(task: dict) -> bool:
    return not task.get("write_set")


def write_conflict(a: dict, b: dict) -> bool:
    """Conservative pairwise check across every declared write pattern."""
    left = a.get("write_set") or []
    right = b.get("write_set") or []
    if not left or not right:
        return True
    return any(TG.write_sets_conflict(x, y) for x in left for y in right)


def plan_waves(graph: dict, mode: str | None = None) -> list[list[str]]:
    """Return dependency- and write-safe waves of task ids.

    A wave is the maximal set that may be dispatched concurrently under the
    declared mode. In serial mode every wave has exactly one task.
    """
    mode = mode or graph_mode(graph)
    tasks = {t["task_id"]: t for t in graph.get("tasks", [])}
    cycle = TG.find_cycle(tasks)
    if cycle:
        raise Rejected(f"dependency cycle: {' -> '.join(cycle)}")
    done = {tid for tid, t in tasks.items() if _is_done(t)}
    pending = {tid for tid, t in tasks.items() if not _is_done(t)}
    waves: list[list[str]] = []
    guard = 0
    while pending:
        guard += 1
        if guard > len(tasks) + 1:
            raise Rejected("dependency graph cannot make progress")
        ready = sorted(
            tid for tid in pending
            if all(dep in done for dep in tasks[tid].get("depends_on", []))
        )
        if not ready:
            raise Rejected(f"tasks blocked by unfinished dependencies: {sorted(pending)}")
        if mode == "serial":
            wave = ready[:1]
        elif mode == "read_only_parallel":
            wave = [tid for tid in ready if _read_only(tasks[tid])]
            if not wave:
                # A write task must run alone even in a read-only-parallel graph.
                wave = ready[:1]
        else:  # isolated_parallel
            wave = []
            for tid in ready:
                task = tasks[tid]
                if not task.get("worktree"):
                    raise Rejected(f"{tid}: isolated_parallel requires a worktree")
                if any(write_conflict(task, tasks[other]) for other in wave):
                    continue
                wave.append(tid)
            if not wave:
                wave = ready[:1]
        waves.append(wave)
        for tid in wave:
            pending.discard(tid)
            done.add(tid)
    return waves


class LeaseStore:
    """One exclusive lease file per active task. Stale leases are taken over."""

    def __init__(self, directory: Path, runner_id: str, ttl: int = 900):
        self.dir = Path(directory)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.runner = runner_id
        self.ttl = ttl

    def _path(self, task_id: str) -> Path:
        return self.dir / f"{task_id}.lease.json"

    def active(self) -> dict[str, dict]:
        out = {}
        now = time.time()
        for path in self.dir.glob("*.lease.json"):
            try:
                lease = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if lease.get("pid") and not _pid_alive(lease.get("pid")):
                try:
                    path.unlink()
                except OSError:
                    pass
                continue
            if lease.get("expires_at", 0) > now:
                out[lease["task_id"]] = lease
            else:
                stale = path.with_suffix(".stale")
                try:
                    os.replace(path, stale)
                except OSError:
                    pass
        return out

    def acquire(self, task_id: str, mode: str = "serial") -> dict:
        """Acquire an exclusive lease. ``mode`` may be passed as ``graph_mode``."""
        mode = mode if mode in MODES else "serial"
        active = self.active()
        others = {k: v for k, v in active.items() if k != task_id}
        if mode == "serial" and others:
            raise Rejected(f"serial mode: another task is active: {sorted(others)}")
        if task_id in active and active[task_id].get("runner") != self.runner:
            raise Rejected(f"{task_id} is leased by another runner")
        lease = {
            "task_id": task_id, "runner": self.runner, "token": uuid.uuid4().hex,
            "pid": os.getpid(),
            "acquired_at": time.time(), "expires_at": time.time() + self.ttl,
        }
        path = self._path(task_id)
        tmp = path.with_suffix(f".{uuid.uuid4().hex}.tmp")
        tmp.write_text(json.dumps(lease), encoding="utf-8")
        try:
            os.link(tmp, path)  # fails if the lease already exists
        except FileExistsError:
            existing = active.get(task_id)
            if not existing or existing.get("runner") != self.runner:
                raise Rejected(f"{task_id} already leased")
        finally:
            if tmp.exists():
                tmp.unlink()
        return lease

    def renew(self, task_id: str, token: str) -> dict:
        path = self._path(task_id)
        lease = json.loads(path.read_text(encoding="utf-8"))
        if lease.get("token") != token:
            raise Rejected("lease token mismatch")
        lease["expires_at"] = time.time() + self.ttl
        path.write_text(json.dumps(lease), encoding="utf-8")
        return lease

    def release(self, task_id: str, token: str | None = None) -> None:
        path = self._path(task_id)
        if not path.exists():
            return
        if token is not None:
            try:
                lease = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                lease = {}
            if lease.get("token") != token:
                raise Rejected("lease token mismatch on release")
        path.unlink()


def next_dispatchable(graph: dict, active: dict[str, dict], mode: str | None = None) -> list[str]:
    """Tasks that may start now given the active leases (WIP / conflict checks)."""
    mode = mode or graph_mode(graph)
    tasks = {t["task_id"]: t for t in graph.get("tasks", [])}
    done = {tid for tid, t in tasks.items() if _is_done(t)}
    candidate = [
        tid for tid, t in tasks.items()
        if t.get("status") in ("pending", "ready")
        and all(dep in done for dep in t.get("depends_on", []))
        and tid not in active
    ]
    if mode == "serial":
        return candidate[:1] if not active else []
    if mode == "read_only_parallel":
        return [tid for tid in candidate if _read_only(tasks[tid])]
    chosen: list[str] = []
    occupied = [tasks[t] for t in active if t in tasks]
    for tid in candidate:
        task = tasks[tid]
        if not task.get("worktree"):
            raise Rejected(f"{tid}: isolated_parallel requires a worktree")
        if any(write_conflict(task, other) for other in occupied + [tasks[c] for c in chosen]):
            continue
        chosen.append(tid)
    return chosen
