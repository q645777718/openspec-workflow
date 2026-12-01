#!/usr/bin/env python3
"""Six-phase control plane for the Cline runtime integration.

The controller is the only writer of execution state. It drives the project's
existing gates (preflight → reconcile → dispatch) and, in Phase 3, produces
*deferred* candidates, applies them to isolated worktrees, runs the declared
tests, and records evidence. It never marks a gate pass, never writes
``verified=true``, and never turns a candidate directly into ``done``.

Phases 0–2, 4 and 5 are gate-driven: the controller runs the real gate commands
and reports what is missing. It does not fabricate human approval, architecture
review, or independent code review.

Exit codes: 0 = every requested step completed; 1 = rejected/failed;
2 = blocked / not evaluated (never treat as success).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

import _ext_common as C
import flow_gate as FG
import task_graph as TG
import workflow_run as W

import wf
from wf import audit as AUDIT
from wf import context as CTX
from wf import dag as DAG
from wf import recovery as RECOVERY
from wf import sandbox as SANDBOX
from wf import docker as DOCKER
from wf import testrun as TESTRUN
from wf.apply import apply_candidate
from wf.provider import RoleRouter, resolve as resolve_provider
from wf import decision as DECISION

ROOT = Path(__file__).resolve().parent.parent


# ---------------------------------------------------------------- utilities

def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def emit(payload: dict, as_json: bool, human: list[str] | None = None) -> None:
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2, default=str))
    else:
        for line in human or []:
            print(line)


def load_graph(change: Path) -> dict:
    return json.loads((change / "task-graph.json").read_text(encoding="utf-8"))


def save_graph(change: Path, graph: dict) -> None:
    path = change / "task-graph.json"
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(graph, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def transition(graph: dict, task_id: str, to: str, reason: str) -> dict:
    task = next(t for t in graph["tasks"] if t["task_id"] == task_id)
    current = task.get("status") or ""
    allowed = TG.TRANSITIONS.get(current, set())
    if to not in allowed:
        raise wf.Rejected(f"illegal task transition {task_id}: {current!r} -> {to!r}")
    task.setdefault("status_log", []).append(
        {"at": now(), "from": current, "to": to, "reason": reason})
    task["status"] = to
    return task


def run_gate_json(action: str, target: Path, change: Path, *, phase: str | None = None,
                  task: str | None = None) -> tuple[int, dict]:
    args = [sys.executable, str(ROOT / "scripts/flow_gate.py"), action,
            "--change-dir", str(change), "--json"]
    if action in ("phase", "dispatch", "task-done", "merge", "done"):
        args += ["--repo", str(target)]
    if phase is not None:
        args += ["--phase", phase]
    if task is not None:
        args += ["--task", task]
    proc = subprocess.run(args, cwd=str(ROOT), capture_output=True, text=True, timeout=120)
    try:
        return proc.returncode, json.loads(proc.stdout)
    except json.JSONDecodeError:
        return proc.returncode, {"status": "NOT EVALUATED", "lines": [proc.stderr[-500:]]}


def expand_write_set(target: Path, task: dict) -> list[str]:
    explicit = [o for o in (task.get("outputs") or []) if isinstance(o, str) and o]
    if explicit:
        return sorted({W.canonical(p) for p in explicit})
    found = []
    for pattern in task.get("write_set") or []:
        for path in target.rglob("*"):
            if not path.is_file():
                continue
            rel = path.relative_to(target).as_posix()
            if W.write_allowed(rel, [pattern]):
                found.append(rel)
    return sorted(set(found))[:50]


def input_hash(target: Path, change: Path, task: dict, files: dict) -> str:
    stamp = W.current_stamp(target, change, files, task)
    return AUDIT.sha256_text(AUDIT.canonical(stamp))


# ---------------------------------------------------------------- worktrees

class Worktree:
    def __init__(self, target: Path, change: str, task_id: str, base: str = "HEAD"):
        self.target = target
        self.change = change
        self.task_id = task_id
        self.branch = f"openspec/{change}/{task_id}"
        self.path = target.parent / f".openspec-wt-{change}-{task_id}-{os.getpid()}".replace("/", "-")
        self.base = base

    def _prune_stale(self) -> None:
        """Remove worktrees left by a hard-killed controller for this task.

        A SIGKILL bypasses ``cleanup()``; the branch stays checked out in the old
        worktree and a new ``worktree add -B`` would fail. Only the exact task
        branch/name is touched, so other tasks are unaffected.
        """
        proc = subprocess.run(["git", "-C", str(self.target), "worktree", "list", "--porcelain"],
                              capture_output=True, text=True)
        entries, current = [], {}
        for line in (proc.stdout or "").splitlines():
            if line.startswith("worktree "):
                current = {"path": line[len("worktree "):]}
            elif line.startswith("branch "):
                current["branch"] = line[len("branch "):]
            elif not line.strip() and current:
                entries.append(current)
                current = {}
        if current:
            entries.append(current)
        branch_ref = f"refs/heads/{self.branch}"
        prefix = f".openspec-wt-{self.change}-{self.task_id}-".replace("/", "-")
        for entry in entries:
            path = entry.get("path") or ""
            if entry.get("branch") != branch_ref and not Path(path).name.startswith(prefix):
                continue
            subprocess.run(["git", "-C", str(self.target), "worktree", "remove", "--force", path],
                           capture_output=True, text=True)
            shutil.rmtree(path, ignore_errors=True)
        subprocess.run(["git", "-C", str(self.target), "worktree", "prune"],
                       capture_output=True, text=True)

    def __enter__(self):
        self._prune_stale()
        if self.path.exists():
            subprocess.run(["git", "-C", str(self.target), "worktree", "remove", "--force", str(self.path)],
                           capture_output=True, text=True)
            shutil.rmtree(self.path, ignore_errors=True)
        proc = subprocess.run(
            ["git", "-C", str(self.target), "worktree", "add", "-B", self.branch, str(self.path), self.base],
            capture_output=True, text=True)
        if proc.returncode != 0:
            raise wf.NotEvaluated(f"cannot create worktree: {proc.stderr.strip()[:200]}")
        self.base_sha = subprocess.run(["git", "-C", str(self.path), "rev-parse", "HEAD"],
                                       capture_output=True, text=True).stdout.strip()
        return self

    def __exit__(self, *exc):
        return False

    def commit(self, message: str) -> str:
        subprocess.run(["git", "-C", str(self.path), "add", "-A"], check=True,
                       capture_output=True, text=True)
        proc = subprocess.run(
            ["git", "-C", str(self.path), "-c", "user.name=openspec-controller",
             "-c", "user.email=openspec@local.invalid", "commit", "-m", message],
            capture_output=True, text=True)
        if proc.returncode != 0:
            raise wf.Rejected(f"worktree commit failed: {proc.stderr.strip()[:200]}")
        return subprocess.run(["git", "-C", str(self.path), "rev-parse", "HEAD"],
                              capture_output=True, text=True).stdout.strip()

    def diff(self) -> str:
        base = getattr(self, "base_sha", self.base)
        return subprocess.run(["git", "-C", str(self.path), "diff", f"{base}..HEAD", "--stat"],
                              capture_output=True, text=True).stdout

    def cleanup(self):
        subprocess.run(["git", "-C", str(self.target), "worktree", "remove", "--force", str(self.path)],
                       capture_output=True, text=True)
        shutil.rmtree(self.path, ignore_errors=True)


# ---------------------------------------------------------------- phase 3

def _provider(args):
    pre = getattr(args, "resolved_provider", None)
    if pre is not None:
        return pre
    return resolve_provider(
        provider_config=getattr(args, "provider_config", None),
        from_zcode=getattr(args, "from_zcode", None),
        provider=getattr(args, "provider", None), model=getattr(args, "model", None),
        base_url=getattr(args, "base_url", None))


def _produce(args, target: Path, change: Path, task: dict, run_dir: Path, router: RoleRouter,
             attempt: int):
    """Run the worker and write a candidate. Writes no graph/business state."""
    task_id = task["task_id"]
    writes = expand_write_set(target, task)
    reads = sorted(set(writes) | {p for p in (task.get("read_set") or []) if isinstance(p, str)})
    if not writes and task.get("collaboration") != "read_only_parallel":
        raise wf.NotEvaluated(f"{task_id}: no writable files could be derived from write_set/outputs")
    out = run_dir / "candidates" / f"{task_id}-{attempt}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    provider = router.for_role(task.get("owner", ""))
    namespace = argparse.Namespace(
        runtime="cline", target=str(target), change_dir=str(change), task=task_id,
        read=reads, write=writes, provider=provider.provider, model=provider.model,
        provider_config=None, from_zcode=None, base_url=provider.base_url,
        resolved_provider=provider,
        out=str(out), run_dir=str(run_dir), sandbox=getattr(args, "sandbox", "auto"),
        codegraph_query=(task.get("goal") or task.get("title")) if getattr(args, "codegraph", False) else None,
        timeout=int(getattr(args, "timeout", 600)), tokens=int(getattr(args, "tokens", 50000)),
        tool_calls=int(getattr(args, "tool_calls", 50)),
        budget_tokens=int(getattr(args, "budget_tokens", 0) or 10_000_000),
        budget_cost=float(getattr(args, "budget_cost", 0.0)),
        skip_gates=True, quiet=True,
        context_strategy=task.get("context_strategy"),
        retry_session=(attempt > 1),
        context_token_budget=(getattr(args, "context_token_budget", None)
                             or int(getattr(args, "tokens", 50000))),
        diff_file=None,
    )
    rc = W.execute(namespace)
    if rc != 0:
        raise wf.NotEvaluated(f"{task_id}: candidate runner returned {rc}")
    return out, json.loads(out.read_text(encoding="utf-8")), attempt, writes, reads


def _finalize(args, target: Path, change: Path, graph: dict, task: dict, run_dir: Path,
              out: Path, candidate: dict, attempt: int, writes: list[str], reads: list[str]) -> dict:
    """Apply to an isolated worktree, run tests, commit, checkpoint. Main thread only."""
    task_id = task["task_id"]
    if task.get("status") == "ready":
        transition(graph, task_id, "running", "candidate produced")
        save_graph(change, graph)
    AUDIT.EvidenceIndex(run_dir / "evidence.json").add(
        kind="candidate", link={"change": change.name, "task": task_id, "attempt": attempt},
        artifact=out)
    AUDIT.AuditLog(run_dir / "audit.jsonl").append(
        "candidate", {"task": task_id, "attempt": attempt, "usage": candidate.get("usage")})

    wt = Worktree(target, change.name, task_id)
    with wt:
        applied = apply_candidate(wt.path, candidate, write_set=task.get("write_set"))
        reuse_path = change / "evidence" / "reuse-analysis.json"
        if reuse_path.is_file():
            from wf import code_assets as CA
            analysis = json.loads(reuse_path.read_text(encoding="utf-8"))
            text = "\n".join(str(c.get("content") or "") for c in candidate.get("changes", []))
            check = CA.verify_applied(analysis, text)
            if not check["ok"]:
                raise wf.Rejected(f"{task_id}: reuse verification failed: {check['reason']}")
        test_result = {"status": "NE", "reason": "no test_command declared", "isolation": {"enforced": False}}
        if task.get("test_command"):
            test_result = TESTRUN.run(
                task["test_command"], wt.path, timeout=int(getattr(args, "test_timeout", 1800)),
                sandbox_mode=(getattr(args, "test_sandbox", None)
                              or getattr(args, "sandbox", "auto")),
                allow_network=bool(getattr(args, "test_network", False)),
                image=getattr(args, "test_image", None))
            log = run_dir / "tests" / f"{task_id}-{attempt}.log"
            log.parent.mkdir(parents=True, exist_ok=True)
            log.write_text(test_result.get("output", ""), encoding="utf-8")
            AUDIT.EvidenceIndex(run_dir / "evidence.json").add(
                kind="test", link={"change": change.name, "task": task_id, "attempt": attempt,
                                   "exit": test_result.get("exit_code"),
                                   "isolation": test_result.get("isolation", {}).get("enforced")},
                artifact=log)
            if test_result["status"] == "FAIL":
                raise wf.Rejected(f"{task_id}: tests failed (exit {test_result.get('exit_code')})")
            if test_result["status"] == "NE":
                raise wf.NotEvaluated(f"{task_id}: tests not evaluated")
        commit = wt.commit(f"{change.name}: {task_id} candidate\n\n"
                           f"candidate-sha256: {AUDIT.sha256_bytes(out.read_bytes())}")
        diff = wt.diff()
        AUDIT.AuditLog(run_dir / "audit.jsonl").append(
            "applied", {"task": task_id, "commit": commit, "applied": applied["applied"],
                        "tests": test_result.get("status"),
                        "isolation": test_result.get("isolation")})
        RECOVERY.RunStore(run_dir).save_checkpoint({
            "task_id": task_id, "change": change.name, "attempt": attempt,
            "status": "CANDIDATE", "candidate_sha256": AUDIT.sha256_bytes(out.read_bytes()),
            "input_hash": input_hash(target, change, task,
                                     {p: W.read_file(target, p, True) for p in set(reads) | set(writes)}),
            "worktree_branch": wt.branch, "commit": commit,
            "test_status": test_result.get("status"), "usage": candidate.get("usage"),
            "at": now(),
        })
        transition(graph, task_id, "review", "candidate applied in worktree; awaiting review")
        save_graph(change, graph)
        result = {"task": task_id, "status": "review", "candidate": str(out), "commit": commit,
                  "tests": test_result.get("status"), "diff": diff,
                  "worktree_branch": wt.branch}
    wt.cleanup()
    return result


def _attempt_number(run_dir: Path, task_id: str) -> int:
    base = run_dir / "candidates"
    return (len(list(base.glob(f"{task_id}-*.json"))) + 1) if base.exists() else 1


def run_task(args, target: Path, change: Path, graph: dict, task: dict, run_dir: Path,
             leases: DAG.LeaseStore, router: RoleRouter, ledger) -> dict:
    task_id = task["task_id"]
    lease = leases.acquire(task_id, graph_mode_safe(graph))
    try:
        if task.get("status") in ("", "pending"):
            transition(graph, task_id, "ready", "controller preflight")
        save_graph(change, graph)
        action, payload = run_gate_json("dispatch", target, change, task=task_id)
        if action != 0:
            raise wf.Rejected(f"dispatch gate blocked: {payload.get('lines')}")
        DECISION.DecisionGate(change).require_clear(
            phase="3", task_id=task_id,
            decision_types=task.get("decision_types") or [])
        out, candidate, attempt, writes, reads = _produce(
            args, target, change, task, run_dir, router, _attempt_number(run_dir, task_id))
        return _finalize(args, target, change, graph, task, run_dir, out, candidate, attempt, writes, reads)
    finally:
        try:
            leases.release(task_id, lease["token"])
        except wf.Rejected:
            pass


def run_parallel_batch(args, target: Path, change: Path, graph: dict, tasks: list[dict],
                       run_dir: Path, leases: DAG.LeaseStore, router: RoleRouter) -> list[dict]:
    """Produce candidates concurrently (separate processes), finalize serially.

    True overlap happens in the expensive worker phase. Applying, testing and
    committing stay serial so the graph/checkpoints have a single writer.
    """
    from concurrent.futures import ThreadPoolExecutor, as_completed

    leases_by_task = {}
    attempts = {}
    try:
        for task in tasks:
            tid = task["task_id"]
            leases_by_task[tid] = leases.acquire(tid, graph_mode_safe(graph))
            if task.get("status") in ("", "pending"):
                transition(graph, tid, "ready", "controller preflight")
            attempts[tid] = _attempt_number(run_dir, tid)
        save_graph(change, graph)
        for task in tasks:
            action, payload = run_gate_json("dispatch", target, change, task=task["task_id"])
            if action != 0:
                raise wf.Rejected(f"dispatch gate blocked for {task['task_id']}: {payload.get('lines')}")
            DECISION.DecisionGate(change).require_clear(
                phase="3", task_id=task["task_id"],
                decision_types=task.get("decision_types") or [])

        produced = {}
        failures = {}
        with ThreadPoolExecutor(max_workers=len(tasks)) as pool:
            futures = {pool.submit(_produce, args, target, change, task, run_dir, router,
                                   attempts[task["task_id"]]): task for task in tasks}
            for future in as_completed(futures):
                task = futures[future]
                try:
                    produced[task["task_id"]] = (task, future.result())
                except Exception as exc:  # noqa: BLE001
                    failures[task["task_id"]] = exc

        for tid, exc in failures.items():
            fresh = load_graph(change)
            current = next(t for t in fresh["tasks"] if t["task_id"] == tid)
            if current.get("status") == "ready":
                transition(fresh, tid, "blocked", f"parallel produce failed: {type(exc).__name__}")
                save_graph(change, fresh)
            AUDIT.AuditLog(run_dir / "audit.jsonl").append(
                "parallel-failed", {"task": tid, "error": f"{type(exc).__name__}: {exc}"[:300]})
        if failures:
            first = next(iter(failures.values()))
            raise first

        results = []
        for task in tasks:
            tid = task["task_id"]
            _, (out, candidate, attempt, writes, reads) = produced[tid]
            results.append(_finalize(args, target, change, graph, task, run_dir, out, candidate,
                                     attempt, writes, reads))
        return results
    finally:
        for tid, lease in leases_by_task.items():
            try:
                leases.release(tid, lease["token"])
            except wf.Rejected:
                pass


def graph_mode_safe(graph: dict) -> str:
    try:
        return DAG.graph_mode(graph)
    except wf.Rejected:
        return "serial"


def run_phase3(args, target: Path, change: Path, run_dir: Path) -> dict:
    graph = load_graph(change)
    mode = DAG.graph_mode(graph)
    leases = DAG.LeaseStore(run_dir / "leases", runner_id=f"controller-{os.getpid()}")
    provider = _provider(args)
    router = RoleRouter.load(provider, getattr(args, "role_map", None))
    ledger = AUDIT.CostLedger(run_dir / "cost-ledger.json",
                              {"tokens": int(getattr(args, "budget_tokens", 0) or 10_000_000),
                               "cost": float(getattr(args, "budget_cost", 0.0))})
    AUDIT.AuditLog(run_dir / "audit.jsonl").append(
        "run-start", {"change": change.name, "phase": 3, "mode": mode,
                      "provider": provider.safe(), "routes": router.describe(),
                      "sandbox": SANDBOX.probe().get("mechanism")})
    W.check_predecessors(target, change)
    rc, payload = run_gate_json("start", target, change, phase="0")
    if rc != 0:
        raise wf.Rejected(f"start gate blocked: {payload.get('lines')}")
    rc, payload = run_gate_json("phase", target, change, phase="3")
    if rc != 0:
        raise wf.Rejected(f"phase 3 gate blocked: {payload.get('lines')}")

    done: list[dict] = []
    max_tasks = int(getattr(args, "max_tasks", 0) or 10_000)
    while len(done) < max_tasks:
        graph = load_graph(change)
        ready = DAG.next_dispatchable(graph, leases.active(), mode)
        if not ready:
            break
        if mode != "serial":
            batch_tasks = [next(t for t in graph["tasks"] if t["task_id"] == tid)
                           for tid in ready][: max_tasks - len(done)]
            done.extend(run_parallel_batch(args, target, change, graph, batch_tasks,
                                           run_dir, leases, router))
            continue
        task_id = ready[0]
        task = next(t for t in graph["tasks"] if t["task_id"] == task_id)
        for attempt in range(1, int(getattr(args, "max_attempts", 2)) + 1):
            try:
                done.append(run_task(args, target, change, graph, task, run_dir, leases, router, ledger))
                break
            except (wf.Rejected, wf.NotEvaluated) as exc:
                failure = RECOVERY.classify(str(exc), getattr(exc, "exit_code", None))
                AUDIT.AuditLog(run_dir / "audit.jsonl").append(
                    "task-failed", {"task": task_id, "attempt": attempt, "failure": failure,
                                    "error": str(exc)[:500]})
                if not RECOVERY.RetryPolicy(max_attempts=int(getattr(args, "max_attempts", 2)))\
                        .should_retry(attempt, failure):
                    fresh = load_graph(change)
                    current = next(t for t in fresh["tasks"] if t["task_id"] == task_id)
                    if current.get("status") == "running":
                        transition(fresh, task_id, "blocked", f"controller failure: {failure}")
                        save_graph(change, fresh)
                    raise
    AUDIT.AuditLog(run_dir / "audit.jsonl").append("run-end", {"completed": len(done)})
    return {"change": change.name, "mode": mode, "completed": done,
            "run_dir": str(run_dir)}


# ---------------------------------------------------------------- commands

def cmd_status(args) -> int:
    target = Path(args.target).absolute()
    change = Path(args.change_dir).absolute()
    payload = {"change": change.name, "at": now()}
    rc, gate = run_gate_json("status", target, change)
    payload["gate"] = gate
    graph_path = change / "task-graph.json"
    if graph_path.exists():
        graph = load_graph(change)
        payload["graph"] = {"mode": graph_mode_safe(graph), "overall": TG.overall_status(graph),
                            "tasks": [{"id": t["task_id"], "status": t.get("status"),
                                       "owner": t.get("owner")} for t in graph.get("tasks", [])]}
        try:
            payload["waves"] = DAG.plan_waves(graph)
        except wf.Rejected as exc:
            payload["waves_error"] = str(exc)
    try:
        decision_gate = DECISION.DecisionGate(change)
        payload["decisions"] = decision_gate.evaluate(phase=None).to_dict()
        payload["decision_summary"] = decision_gate.summary()
    except Exception as exc:  # noqa: BLE001 - status must never hide a broken store
        payload["decisions_error"] = str(exc)
    run_dir = Path(args.run_dir) if args.run_dir else change / ".flow" / "run"
    if (run_dir / "audit.jsonl").exists():
        ok, problems = AUDIT.AuditLog(run_dir / "audit.jsonl").verify()
        payload["audit"] = {"verified": ok, "problems": problems}
    human = [f"change={payload['change']}"]
    if payload.get("graph"):
        human.append(f"mode={payload['graph']['mode']} overall={payload['graph']['overall']}")
        for task in payload["graph"]["tasks"]:
            human.append(f"  {task['id']} {task['status']} ({task['owner']})")
    emit(payload, args.json, human)
    return 0


def cmd_run(args) -> int:
    target = Path(args.target).absolute()
    change = Path(args.change_dir).absolute()
    run_dir = Path(args.run_dir) if args.run_dir else change / ".flow" / "run"
    run_dir.mkdir(parents=True, exist_ok=True)
    phase = str(args.phase)
    if phase == "3":
        run_id = f"run-{change.name}-{uuid.uuid4().hex[:12]}"
        _write_run_meta(run_dir, run_id=run_id, change=change.name, phase=phase,
                        status="running", started_at=now(),
                        budget_tokens=int(getattr(args, "budget_tokens", 0) or 0),
                        budget_cost=float(getattr(args, "budget_cost", 0.0) or 0.0),
                        source_revision=_repo_revision())
        try:
            result = run_phase3(args, target, change, run_dir)
        except Exception as exc:  # noqa: BLE001 - failure must be visible in run.json
            _write_run_meta(run_dir, status="failed", finished_at=now(),
                            error=f"{type(exc).__name__}: {exc}"[:500])
            raise
        _write_run_meta(run_dir, status="completed", finished_at=now(),
                        completed=len(result["completed"]))
        emit(result, args.json, [f"completed {len(result['completed'])} task(s) -> review",
                                 f"run_dir={result['run_dir']}"])
        return 0
    # Phases 0,1,2,4,5 are gate-driven and/or human-driven. We run the real
    # gates and report what is missing; we never fabricate approval or review.
    DECISION.DecisionGate(change).require_clear(phase=phase)
    rc, payload = run_gate_json("start", target, change, phase=phase)
    lines = payload.get("lines", [])
    if rc != 0:
        emit({"phase": phase, "status": "BLOCKED", "lines": lines, "note":
              "gate-driven phase: complete the missing artifacts/human decisions, then rerun"},
             args.json, [f"phase {phase}: BLOCKED"] + [f"  {line}" for line in lines])
        return 2
    rc2, payload2 = run_gate_json("phase", target, change, phase=phase)
    emit({"phase": phase, "status": payload2.get("status"), "lines": payload2.get("lines", [])},
         args.json, [f"phase {phase}: {payload2.get('status')}"])
    return 0 if rc2 == 0 else 2


def _write_run_meta(run_dir: Path, **fields) -> dict:
    path = run_dir / "run.json"
    meta = {}
    if path.is_file():
        try:
            meta = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            meta = {}
    meta.update(fields)
    path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return meta


def _repo_revision() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(ROOT),
                              capture_output=True, text=True, timeout=5).stdout.strip()
    except Exception:  # noqa: BLE001 - metadata only, never blocks a run
        return ""


def _read_audit_records(path: Path) -> list[dict]:
    records = []
    if not path.is_file():
        return records
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            records.append({"kind": "<unparsable>", "bad": True})
    return records


def _verify_run(run_dir: Path) -> tuple[str, list[str], dict]:
    """Five-state run verification: NOT_STARTED / RUNNING / FAILED / INCOMPLETE / VERIFIED."""
    problems: list[str] = []
    if not run_dir.is_dir():
        return "NOT_STARTED", [f"run directory does not exist: {run_dir}"], {}
    meta_path = run_dir / "run.json"
    if not meta_path.is_file():
        return "NOT_STARTED", ["run.json is missing: run was never started"], {}
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return "INCOMPLETE", [f"run.json is not valid JSON: {type(exc).__name__}"], {}
    run_status = str(meta.get("status") or "").lower()
    if not str(meta.get("run_id") or "").strip():
        problems.append("run.json: missing run_id")
    if run_status not in ("running", "completed", "failed"):
        problems.append(f"run.json: invalid status {run_status!r}")
    required = {"audit.jsonl": "audit log", "evidence.json": "evidence index",
                "cost-ledger.json": "cost ledger"}
    missing = []
    for name, label in required.items():
        path = run_dir / name
        if not path.is_file():
            missing.append(f"missing {label} ({name})")
        elif path.stat().st_size == 0:
            missing.append(f"empty {label} ({name})")
    problems.extend(missing)

    audit_records = _read_audit_records(run_dir / "audit.jsonl")
    audit_ok, audit_problems = AUDIT.AuditLog(run_dir / "audit.jsonl").verify()
    problems.extend(f"audit: {p}" for p in audit_problems)
    if not audit_records and (run_dir / "audit.jsonl").is_file():
        problems.append("audit log has no records")
    kinds = {r.get("kind") for r in audit_records}
    if audit_records and "run-start" not in kinds:
        problems.append("audit log missing run-start event")
    if run_status == "completed" and "run-end" not in kinds:
        problems.append("run completed but audit log has no run-end event")
    if run_status == "failed" and "run-end" in kinds:
        problems.append("run marked failed but audit log has run-end")

    evidence_ok, evidence_problems = AUDIT.EvidenceIndex(run_dir / "evidence.json").verify()
    problems.extend(f"evidence: {p}" for p in evidence_problems)
    evidence_entries = []
    if (run_dir / "evidence.json").is_file():
        try:
            evidence_entries = json.loads((run_dir / "evidence.json").read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            problems.append(f"evidence index is not valid JSON: {type(exc).__name__}")
        if isinstance(evidence_entries, list) and not evidence_entries:
            problems.append("evidence index is empty")

    budget = {"tokens": int(meta.get("budget_tokens", 0) or 0),
              "cost": float(meta.get("budget_cost", 0.0) or 0.0)}
    ledger = AUDIT.CostLedger(run_dir / "cost-ledger.json", budget)
    ledger_ok, ledger_problems = ledger.verify()
    problems.extend(f"cost: {p}" for p in ledger_problems)
    totals = ledger.totals()
    if totals.get("zero_calls"):
        if evidence_entries:
            problems.append("zero-call run declared but evidence index is non-empty")
    elif (run_dir / "cost-ledger.json").is_file() and not totals.get("entries"):
        problems.append("cost ledger has no entries and no zero_calls declaration")

    usage_events = sum(1 for r in audit_records
                       if r.get("kind") in ("candidate", "decision-required")
                       and isinstance(r.get("data"), dict) and r["data"].get("usage"))
    if totals.get("entries") and usage_events and totals["entries"] > usage_events:
        problems.append(f"cost ledger entries ({totals['entries']}) exceed audited usage events ({usage_events})")

    detail = {"run_id": meta.get("run_id"), "run_status": run_status,
              "audit": {"verified": audit_ok, "problems": audit_problems,
                        "records": len(audit_records)},
              "evidence": {"verified": evidence_ok, "problems": evidence_problems,
                           "entries": len(evidence_entries) if isinstance(evidence_entries, list) else None},
              "cost": {"verified": ledger_ok, "problems": ledger_problems, "totals": totals},
              "source_revision": meta.get("source_revision", ""),
              "finished_at": meta.get("finished_at", "")}
    if run_status == "running":
        return "RUNNING", problems, detail
    if run_status == "failed":
        return "FAILED", problems, detail
    if problems:
        return "INCOMPLETE", problems, detail
    return "VERIFIED", [], detail


def cmd_verify(args) -> int:
    run_dir = Path(args.run_dir).absolute()
    status, problems, detail = _verify_run(run_dir)
    ok = status == "VERIFIED"
    payload = {"run_dir": str(run_dir), "status": status, "verified": ok,
               "problems": problems, **detail}
    if not detail:
        payload["audit"] = {"verified": False, "problems": problems}
        payload["evidence"] = {"verified": False, "problems": problems}
        payload["cost"] = {"verified": False, "problems": problems}
    human = [f"verify: {status}" + (" (PASS)" if ok else "") + f" ({run_dir})"]
    human += [f"  {p}" for p in problems]
    emit(payload, args.json, human)
    if ok:
        return 0
    return 2 if status == "RUNNING" else 1


def cmd_doctor(args) -> int:
    target = Path(args.target).absolute() if args.target else None
    checks = []

    def add(name, ok, detail):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    add("python", sys.version_info >= (3, 10), sys.version.split()[0])
    node = shutil.which("node")
    node_version = subprocess.run([node, "--version"], capture_output=True, text=True).stdout.strip() if node else ""
    add("node>=22", bool(node) and int(node_version.lstrip("v").split(".")[0]) >= 22, node_version or "missing")
    sdk = ROOT / "runtime" / "cline" / "node_modules" / "@cline" / "sdk" / "package.json"
    add("cline-sdk-installed", sdk.exists(), str(sdk))
    info = SANDBOX.probe()
    sandbox_usable = False
    sandbox_detail = info["mechanism"]
    if info.get("enforced") and info.get("available"):
        with tempfile.TemporaryDirectory() as td:
            probe_file = Path(td) / "probe.py"
            probe_file.write_text("X = 1\n", encoding="utf-8")
            spec = SANDBOX.SandboxSpec(allow_network=False, write_roots=(Path(td),))
            res = SANDBOX.readable_under_sandbox(spec, Path(td), "python", [probe_file])
        sandbox_usable = res["ok"]
        sandbox_detail = (f"{info['mechanism']} readable" if sandbox_usable
                          else f"{info['mechanism']} present but sandboxed reads BLOCKED: {res['detail']}")
    add("os-sandbox", sandbox_usable, sandbox_detail)
    dinfo = DOCKER.probe()
    add("docker-isolation", dinfo.get("available"),
        f"{dinfo.get('mechanism')} server={dinfo.get('server')}" if dinfo.get("available")
        else f"{dinfo.get('reason')}")
    add("strong-isolation", bool(sandbox_usable or dinfo.get("available")),
        "docker" if dinfo.get("available") else ("sandbox-exec" if sandbox_usable else "none"))
    cg = shutil.which("codegraph")
    add("codegraph", bool(cg),
        subprocess.run([cg, "version"], capture_output=True, text=True).stdout.strip() if cg else "missing")
    try:
        provider = resolve_provider(provider_config=args.provider_config, from_zcode=args.from_zcode,
                                    provider=args.provider, model=args.model)
        add("provider", bool(provider.api_key), provider.safe())
    except wf.Blocked as exc:
        add("provider", False, str(exc))
    if target is not None:
        add("target-git", (target / ".git").exists(), str(target))
    ok = all(c["ok"] for c in checks if c["check"] not in ("os-sandbox", "docker-isolation"))
    emit({"ok": ok, "checks": checks}, args.json,
         [f"{'PASS' if c['ok'] else 'FAIL'} {c['check']}: {c['detail']}" for c in checks])
    return 0 if ok else 2


def cmd_gate(args) -> int:
    target = Path(args.target).absolute()
    change = Path(args.change_dir).absolute()
    rc, payload = run_gate_json(args.action, target, change, phase=args.phase, task=args.task)
    emit(payload, args.json, [f"{args.action}: {payload.get('status')}"])
    return 0 if rc == 0 else (1 if rc == 1 else 2)




def recover_incomplete(args, target: Path, change: Path, run_dir: Path) -> list[dict]:
    """Finalize crashed candidates without a model call.

    A per-task lease serializes concurrent resume processes: the graph is
    reloaded after acquiring it, so a second process cannot finalize a task
    that the first one already moved to review.
    """
    graph = load_graph(change)
    candidates = run_dir / "candidates"
    if not candidates.exists():
        return []
    leases = DAG.LeaseStore(run_dir / "leases",
                            runner_id=f"resume-{os.getpid()}-{uuid.uuid4().hex[:8]}",
                            ttl=300)
    recovered = []
    for task in graph.get("tasks", []):
        tid = task.get("task_id")
        if task.get("status") not in ("running", "blocked"):
            continue
        lease = None
        try:
            lease = leases.acquire(tid, DAG.graph_mode(graph))
        except wf.Rejected as exc:
            AUDIT.AuditLog(run_dir / "audit.jsonl").append(
                "resume-skip", {"task": tid, "reason": f"lease: {exc}"})
            continue
        try:
            graph = load_graph(change)
            task = next((t for t in graph.get("tasks", [])
                         if t.get("task_id") == tid), None)
            if not task or task.get("status") not in ("running", "blocked"):
                continue
            files = sorted(candidates.glob(f"{tid}-*.json"))
            if not files:
                continue
            out = files[-1]
            try:
                candidate = json.loads(out.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            writes = expand_write_set(target, task)
            reads = sorted(set(writes) | {p for p in (task.get("read_set") or [])
                                          if isinstance(p, str)})
            try:
                stamp = W.current_stamp(target, change,
                                        {p: W.read_file(target, p, True)
                                         for p in set(reads) | set(writes)}, task)
            except Exception as exc:  # noqa: BLE001
                AUDIT.AuditLog(run_dir / "audit.jsonl").append(
                    "resume-skip", {"task": tid,
                                    "reason": f"cannot recompute inputs: {type(exc).__name__}"})
                continue
            if AUDIT.sha256_text(AUDIT.canonical(stamp)) != AUDIT.sha256_text(
                    AUDIT.canonical(candidate.get("inputHashes", {}))):
                AUDIT.AuditLog(run_dir / "audit.jsonl").append(
                    "resume-skip", {"task": tid,
                                    "reason": "input drift; candidate discarded"})
                if task.get("status") != "blocked":
                    transition(graph, tid, "blocked", "resume: input drift")
                    save_graph(change, graph)
                continue
            if task.get("status") == "blocked":
                transition(graph, tid, "running", "resume from existing candidate")
                save_graph(change, graph)
            attempt = (int(out.stem.rsplit("-", 1)[-1])
                       if out.stem.rsplit("-", 1)[-1].isdigit() else 1)
            try:
                result = _finalize(args, target, change, graph, task, run_dir, out,
                                   candidate, attempt, writes, reads)
            except Exception as exc:  # noqa: BLE001
                AUDIT.AuditLog(run_dir / "audit.jsonl").append(
                    "resume-failed", {"task": tid,
                                      "error": f"{type(exc).__name__}: {exc}"[:300]})
                raise
            AUDIT.AuditLog(run_dir / "audit.jsonl").append(
                "resumed", {"task": tid, "candidate": str(out)})
            recovered.append(result)
        finally:
            if lease:
                leases.release(tid, lease.get("token"))
    return recovered

def cmd_resume(args) -> int:
    run_dir = Path(args.run_dir) if args.run_dir else Path(args.change_dir) / ".flow" / "run"
    change_dir = Path(args.change_dir).absolute()
    planner = DECISION.ResumePlanner(change_dir)
    plan = planner.plan()
    if plan["pending"] or not plan["can_resume"]:
        restored = planner.restore() if plan["can_resume"] else None
        emit({"status": "BLOCKED", "reason": "pending human decisions",
              "plan": plan, "restore": restored}, args.json,
             ["BLOCKED: 待人工决策，未自动继续（不会自动批准）"]
             + [f"  {p['decision_id']} {p['status']} {p['decision_type']} -> {p['action']}"
                for p in plan["pending"]])
        return 2
    store = RECOVERY.RunStore(run_dir)
    reusable = 0
    for path in (run_dir / "checkpoints").glob("*.json") if (run_dir / "checkpoints").exists() else []:
        record = store.load_checkpoint(path.stem)
        if record and record.get("status") == "CANDIDATE":
            reusable += 1
    args.max_tasks = int(args.max_tasks) if args.max_tasks else 0
    target = Path(args.target).absolute()
    change = Path(args.change_dir).absolute()
    recovered = recover_incomplete(args, target, change, run_dir)
    result = run_phase3(args, target, change, run_dir)
    result["recovered_from_candidate"] = len(recovered)
    result["reusable_checkpoints"] = reusable
    emit(result, args.json, [f"resumed: {len(result['completed'])} task(s)"])
    return 0


def cmd_decision(args) -> int:
    argv = list(getattr(args, "extra") or [])
    if argv and argv[0] == "--":
        argv = argv[1:]
    return subprocess.call([sys.executable, str(ROOT / "scripts" / "decision_ctl.py"), *argv])


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("status")
    s.add_argument("--target", required=True)
    s.add_argument("--change-dir", required=True)
    s.add_argument("--run-dir")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_status)

    def provider_args(sp):
        sp.add_argument("--provider")
        sp.add_argument("--model")
        sp.add_argument("--provider-config")
        sp.add_argument("--from-zcode")
        sp.add_argument("--base-url")
        sp.add_argument("--role-map")

    s = sub.add_parser("run")
    s.add_argument("--target", required=True)
    s.add_argument("--change-dir", required=True)
    s.add_argument("--phase", required=True, choices=[str(i) for i in range(6)])
    s.add_argument("--run-dir")
    s.add_argument("--sandbox", choices=["auto", "on", "off", "docker"], default="auto")
    s.add_argument("--test-sandbox", choices=["auto", "on", "off", "docker"])
    s.add_argument("--test-image")
    s.add_argument("--codegraph", action="store_true")
    s.add_argument("--max-tasks", type=int, default=0)
    s.add_argument("--max-attempts", type=int, default=2)
    s.add_argument("--timeout", type=int, default=600)
    s.add_argument("--test-timeout", type=int, default=1800)
    s.add_argument("--test-network", action="store_true")
    s.add_argument("--tokens", type=int, default=50000)
    s.add_argument("--tool-calls", type=int, default=50)
    s.add_argument("--budget-tokens", type=int, default=0)
    s.add_argument("--budget-cost", type=float, default=0.0)
    s.add_argument("--json", action="store_true")
    provider_args(s)
    s.set_defaults(func=cmd_run)

    s = sub.add_parser("resume")
    s.add_argument("--target", required=True)
    s.add_argument("--change-dir", required=True)
    s.add_argument("--run-dir")
    s.add_argument("--sandbox", choices=["auto", "on", "off", "docker"], default="auto")
    s.add_argument("--test-sandbox", choices=["auto", "on", "off", "docker"])
    s.add_argument("--test-image")
    s.add_argument("--codegraph", action="store_true")
    s.add_argument("--max-tasks", type=int, default=0)
    s.add_argument("--max-attempts", type=int, default=2)
    s.add_argument("--timeout", type=int, default=600)
    s.add_argument("--test-timeout", type=int, default=1800)
    s.add_argument("--test-network", action="store_true")
    s.add_argument("--tokens", type=int, default=50000)
    s.add_argument("--tool-calls", type=int, default=50)
    s.add_argument("--budget-tokens", type=int, default=0)
    s.add_argument("--budget-cost", type=float, default=0.0)
    s.add_argument("--json", action="store_true")
    provider_args(s)
    s.set_defaults(func=cmd_resume)

    s = sub.add_parser("verify")
    s.add_argument("--run-dir", required=True)
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_verify)

    s = sub.add_parser("doctor")
    s.add_argument("--target")
    s.add_argument("--json", action="store_true")
    provider_args(s)
    s.set_defaults(func=cmd_doctor)

    s = sub.add_parser("decision", add_help=False)
    s.add_argument("extra", nargs=argparse.REMAINDER)
    s.set_defaults(func=cmd_decision)

    s = sub.add_parser("gate")
    s.add_argument("--target", required=True)
    s.add_argument("--change-dir", required=True)
    s.add_argument("--action", required=True,
                   choices=["start", "phase", "dispatch", "task-done", "merge", "done", "archived"])
    s.add_argument("--phase")
    s.add_argument("--task")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_gate)

    args = p.parse_args(argv)
    try:
        return args.func(args)
    except wf.Rejected as exc:
        print(f"REJECTED: {exc}", file=sys.stderr)
        return 1
    except wf.Blocked as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2
    except wf.NotEvaluated as exc:
        print(f"NOT_EVALUATED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
