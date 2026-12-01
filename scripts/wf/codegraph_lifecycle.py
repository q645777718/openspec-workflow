"""CodeGraph lifecycle: probe, consent, init/sync, freshness and explicit degrade.

Design contract
---------------
* Never claim an index is usable without a real ``status``/``query`` result.
* Auto-init is allowed only with a per-target consent bound to the pinned version.
* Every action records command, exit code and output hash (reproducible evidence).
* Missing tooling / failed init / stale index return an explicit DEGRADED/BLOCKED
  result; callers must not treat those as OK.

This module is host-neutral and does not vendor the engine.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
from pathlib import Path

from .audit import sha256_text
from .errors import Rejected

CONSENT_REL = Path(".codegraph") / "consent.json"
STATE_REL = Path(".codegraph") / "lifecycle.json"
EXCLUDE_DIRS = {
    ".git", ".codegraph", ".openspec", ".decisions", ".flow",
    "node_modules", "target", "dist", "build",
    "__pycache__", ".idea", ".mypy_cache", ".pytest_cache",
}
MAX_FILES = 20000


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def pin_version(root: Path | str) -> str:
    path = Path(root) / "scripts" / "codegraph.pin"
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("version="):
                return line.split("=", 1)[1].strip()
    except OSError:
        pass
    return ""


def _run(cmd: list[str], timeout: int = 120) -> dict:
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"command": " ".join(cmd), "exit": None, "error": type(exc).__name__,
                "stdout": "", "stderr": ""}
    return {
        "command": " ".join(cmd),
        "exit": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
        "stdout_sha256": sha256_text(proc.stdout),
        "stderr_sha256": sha256_text(proc.stderr),
    }


def probe(root: Path | str) -> dict:
    """Return installed/version/pin match. Never guesses a version."""
    want = pin_version(root)
    exe = shutil.which("codegraph")
    if not exe:
        return {"ok": False, "installed": False, "exe": None, "pin": want,
                "reason": "codegraph not on PATH"}
    first = _run([exe, "version"], timeout=30)
    text = (first.get("stdout") or "").strip().splitlines()
    got = (text[0].strip().lstrip("v") if text else "")
    ok = bool(got) and (not want or got == want)
    return {
        "ok": ok,
        "installed": True,
        "exe": exe,
        "version": got,
        "pin": want,
        "version_matches_pin": ok,
        "reason": "" if ok else f"version {got or 'unknown'} != pinned {want or 'unknown'}",
        "evidence": first,
    }


def consent_path(target: Path | str) -> Path:
    return Path(target) / CONSENT_REL


def has_consent(target: Path | str, root: Path | str) -> bool:
    path = consent_path(target)
    if not path.is_file():
        return False
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    want = pin_version(root)
    return bool(data.get("granted")) and (not want or data.get("pin") == want)


def grant_consent(target: Path | str, root: Path | str, *, granted_by: str) -> dict:
    """Explicit, per-target authorization to init/sync the index.

    The consent is bound to the pinned version; upgrading the pin requires a new
    grant. It is stored under ``<target>/.codegraph`` (already gitignored).
    """
    if not granted_by or not granted_by.strip():
        raise Rejected("consent requires a non-empty granted_by")
    target = Path(target).resolve()
    payload = {
        "version": 1,
        "kind": "codegraph-consent",
        "granted": True,
        "pin": pin_version(root),
        "target": str(target),
        "granted_by": granted_by.strip(),
        "granted_at": _now(),
        "scope": ["init", "sync"],
    }
    path = consent_path(target)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)
    return payload


def index_status(target: Path | str, *, timeout: int = 60) -> dict:
    exe = shutil.which("codegraph")
    if not exe:
        return {"initialized": False, "ok": False, "reason": "codegraph not on PATH"}
    attempts = [
        [exe, "status", str(target), "--json"],
        [exe, "status", "-p", str(target)],
    ]
    last = None
    for cmd in attempts:
        res = _run(cmd, timeout=timeout)
        last = res
        text = res.get("stdout") or ""
        err = res.get("stderr") or ""
        if res.get("exit") != 0 and "unknown option" in err.lower():
            continue
        initialized = res.get("exit") == 0 and "not initialized" not in text.lower()
        reindex = False
        if initialized and text.strip().startswith("{"):
            try:
                data = json.loads(text)
                initialized = bool(data.get("initialized")) and \
                    (data.get("index", {}).get("state") in (None, "complete"))
                reindex = bool((data.get("index") or {}).get("reindexRecommended"))
            except json.JSONDecodeError:
                pass
        return {"initialized": initialized, "ok": initialized, "reindex": reindex,
                "evidence": res, "reason": "" if initialized else "index not initialized"}
    return {"initialized": False, "ok": False, "evidence": last,
            "reason": "status command unsupported by this codegraph version"}


def _git(target: Path) -> dict:
    head = _run(["git", "-C", str(target), "rev-parse", "HEAD"], timeout=20)
    dirty = _run(["git", "-C", str(target), "status", "--porcelain"], timeout=30)
    tracked = _run(["git", "-C", str(target), "ls-files"], timeout=60)
    meta = (".openspec", ".codegraph", ".decisions", ".flow", "__pycache__")
    lines = [l for l in (dirty.get("stdout") or "").splitlines() if l.strip()]
    def _ignored(path: str) -> bool:
        return (path.endswith(".pyc") or path.endswith(".DS_Store")
                or any(path == m or path.startswith(m + "/") or f"/{m}/" in path for m in meta))
    kept = [l for l in lines if not _ignored(l[3:].strip())]
    return {
        "head": (head.get("stdout") or "").strip() if head.get("exit") == 0 else "",
        "dirty_sha256": sha256_text("\n".join(kept)),
        "dirty_count": len(kept),
        "tracked": [l for l in (tracked.get("stdout") or "").splitlines() if l.strip()],
        "tracked_ok": tracked.get("exit") == 0,
    }


def fingerprint(target: Path | str, root: Path | str) -> dict:
    """Fingerprint that includes uncommitted/new/deleted files, not just HEAD."""
    target = Path(target)
    git = _git(target)
    files: list[list] = []
    truncated = False
    if git["tracked_ok"]:
        names = git["tracked"]
    else:
        names = []
        for base, dirs, fs in os.walk(target):
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
            for name in fs:
                rel = os.path.relpath(os.path.join(base, name), target).replace(os.sep, "/")
                names.append(rel)
                if len(names) > MAX_FILES:
                    truncated = True
                    break
            if truncated:
                break
    for rel in sorted(names)[:MAX_FILES]:
        if rel.startswith("openspec/runtime-bundles/"):
            continue
        path = target / rel
        try:
            st = path.stat()
        except OSError:
            continue
        if not path.is_file() or path.is_symlink():
            continue
        files.append([rel, st.st_size, st.st_mtime_ns // 1_000_000])
    payload = {
        "pin": pin_version(root),
        "head": git["head"],
        "dirty_sha256": git["dirty_sha256"],
        "dirty_count": git["dirty_count"],
        "files": files,
        "truncated": truncated,
    }
    return {"sha256": sha256_text(json.dumps(payload, sort_keys=True, ensure_ascii=False)),
            "payload": payload}


def state_path(target: Path | str) -> Path:
    return Path(target) / STATE_REL


def read_state(target: Path | str) -> dict:
    path = state_path(target)
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def _write_state(target: Path | str, payload: dict) -> None:
    path = state_path(target)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                   encoding="utf-8")
    os.replace(tmp, path)


def ensure(target: Path | str, root: Path | str, *, auto_init: bool = True,
           auto_sync: bool = True, timeout: int = 300,
           granted_by: str | None = None) -> dict:
    """Bring the index to a usable state or return an explicit non-OK result.

    Status values: ``OK`` / ``STALE`` / ``DEGRADED`` / ``BLOCKED``. Only ``OK``
    means a query may be trusted; everything else carries a reason + evidence.
    """
    target = Path(target).resolve()
    actions: list[dict] = []
    probe_info = probe(root)
    if not probe_info["ok"]:
        return {"status": "DEGRADED", "reason": probe_info["reason"],
                "probe": probe_info, "actions": actions}

    status = index_status(target, timeout=min(timeout, 120))
    actions.append({"action": "status", **status.get("evidence", {})})
    if not status["initialized"]:
        consent = has_consent(target, root) or bool(granted_by)
        if granted_by and not has_consent(target, root):
            grant_consent(target, root, granted_by=granted_by)
        if not auto_init or not consent:
            return {"status": "BLOCKED",
                    "reason": "index not initialized and no explicit consent "
                              "(grant via codegraph_lifecycle.grant_consent)",
                    "probe": probe_info, "actions": actions}
        init = _run([probe_info["exe"], "init", "-y", str(target)], timeout=timeout)
        actions.append({"action": "init", **init})
        if init.get("exit") != 0:
            return {"status": "DEGRADED", "reason": "codegraph init failed",
                    "probe": probe_info, "actions": actions}
        status = index_status(target, timeout=min(timeout, 120))
        actions.append({"action": "status-after-init", **status.get("evidence", {})})
        if not status["initialized"]:
            return {"status": "DEGRADED", "reason": "index still not initialized after init",
                    "probe": probe_info, "actions": actions}

    if status.get("reindex") and auto_init:
        rebuild = _run([probe_info["exe"], "init", "-y", str(target)], timeout=timeout)
        actions.append({"action": "rebuild", **rebuild})
        if rebuild.get("exit") != 0:
            return {"status": "DEGRADED", "reason": "index rebuild failed",
                    "probe": probe_info, "actions": actions}
        status = index_status(target, timeout=min(timeout, 120))
        actions.append({"action": "status-after-rebuild", **status.get("evidence", {})})
        if not status["initialized"]:
            return {"status": "DEGRADED", "reason": "index invalid after rebuild",
                    "probe": probe_info, "actions": actions}

    fp = fingerprint(target, root)
    prior = read_state(target)
    stale = bool(prior.get("fingerprint")) and prior["fingerprint"] != fp["sha256"]
    if stale and auto_sync:
        sync = _run([probe_info["exe"], "sync", "-q", str(target)], timeout=timeout)
        actions.append({"action": "sync", **sync})
        status = index_status(target, timeout=min(timeout, 120))
        actions.append({"action": "status-after-sync", **status.get("evidence", {})})
        if not status["initialized"]:
            return {"status": "DEGRADED", "reason": "index invalid after sync",
                    "probe": probe_info, "actions": actions}
        fp = fingerprint(target, root)
        stale = False

    _write_state(target, {
        "version": 1, "kind": "codegraph-lifecycle",
        "pin": pin_version(root), "fingerprint": fp["sha256"],
        "head": fp["payload"]["head"], "dirty_count": fp["payload"]["dirty_count"],
        "checked_at": _now(),
    })
    return {
        "status": "STALE" if stale else "OK",
        "reason": "index fingerprint changed and auto_sync disabled" if stale else "",
        "probe": probe_info,
        "fingerprint": fp["sha256"],
        "state": read_state(target),
        "actions": actions,
    }
