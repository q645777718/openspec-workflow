"""Layered context assembly and real CodeGraph impact queries.

Layers: core constraints (rule pack) → phase rules → role/skill → task contract →
upstream artifacts → CodeGraph impact. The controller selects layers; the model
never browses arbitrary paths. Queries are recorded with command, version, and
output hash so the impact claim is reproducible.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from .audit import sha256_text
from .errors import NotEvaluated, Rejected
from .policy import MAX_FILE, read_file

SENSITIVE = re.compile(
    r"(^|/)(\.env(\..*)?|id_rsa|id_ed25519|credentials(\..*)?|secrets?(\..*)?|"
    r"\.npmrc|\.netrc|\.pem|\.key|\.p12)$", re.I)


def is_sensitive(path: str) -> bool:
    return bool(SENSITIVE.search(path))


def pin_versions(root: Path) -> dict:
    pin = root / "scripts" / "codegraph.pin"
    data = {}
    if pin.exists():
        for line in pin.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.startswith("#"):
                key, value = line.split("=", 1)
                data[key.strip()] = value.strip()
    return data


def codegraph_impact(target: Path, query: str, root: Path, timeout: int = 90) -> dict:
    """Run a real CodeGraph query and return reproducible evidence.

    Returns status OK / NE with a reason. Never fabricates hits.
    """
    exe = shutil.which("codegraph")
    if not exe:
        return {"status": "NE", "reason": "codegraph not on PATH"}
    pin = pin_versions(root)
    try:
        version = subprocess.run([exe, "version"], capture_output=True, text=True, timeout=30).stdout.strip()
        status = subprocess.run([exe, "status", "-p", str(target)], capture_output=True, text=True, timeout=60)
        initialized = "Not initialized" not in status.stdout
        if not initialized:
            return {"status": "NE", "reason": "codegraph index not initialized for target",
                    "command": f"codegraph status -p {target}", "version": version}
        proc = None
        attempts = 0
        while attempts < 2:
            attempts += 1
            proc = subprocess.run(
                [exe, "query", query, "--json", "-p", str(target), "--limit", "20"],
                capture_output=True, text=True, timeout=timeout)
            if proc.returncode == 0:
                break
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"status": "NE", "reason": f"codegraph query failed: {type(exc).__name__}"}
    if proc.returncode != 0:
        return {"status": "NE", "reason": f"codegraph query exit {proc.returncode}",
                "version": version, "stderr_sha256": sha256_text(proc.stderr)}
    try:
        hits = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"status": "NE", "reason": "codegraph returned non-JSON output", "version": version}
    if isinstance(hits, dict):
        hits = hits.get("results") or hits.get("symbols") or []
    filtered = []
    skipped = []
    for hit in hits if isinstance(hits, list) else []:
        path = hit.get("file") or hit.get("path") or ""
        if path and is_sensitive(str(path)):
            skipped.append(path)
            continue
        filtered.append(hit)
    return {
        "status": "OK",
        "version": version,
        "pinned": pin.get("version"),
        "version_matches_pin": version == pin.get("version"),
        "command": f"codegraph query {query!r} --json -p {target}",
        "hits": filtered[:20],
        "hit_count": len(filtered),
        "skipped_sensitive": skipped,
        "output_sha256": sha256_text(proc.stdout),
        "index_status_sha256": sha256_text(status.stdout),
        "query_attempts": attempts,
    }


def _role_text(root: Path, owner: str) -> str:
    if not re.fullmatch(r"[a-z0-9-]+", owner or ""):
        raise Rejected("invalid role owner")
    for base in (root, root / ".opencode", root / ".opencode" / "agents" / "archive"):
        path = base / "agents" / f"{owner}.md" if base.name != "archive" else base / f"{owner}.md"
        if path.is_file():
            raw = path.read_bytes()
            if len(raw) > MAX_FILE:
                raise Rejected("role document too large")
            return raw.decode("utf-8")
    raise NotEvaluated(f"role document not found for {owner!r}")


def assemble(change: Path, root: Path, *, phase: int | str, task: dict, target: Path | None = None,
             codegraph_query: str | None = None, max_chars: int = 120_000) -> dict:
    layers: dict[str, dict] = {}

    def add(name: str, text: str) -> None:
        layers[name] = {"text": text, "sha256": sha256_text(text), "bytes": len(text.encode())}

    rules_path = change / ".flow" / f"rules-phase-{phase}.md"
    if not rules_path.is_file():
        raise NotEvaluated(f"rule pack for phase {phase} not loaded; run flow_gate start/phase first")
    add("core_and_phase_rules", rules_path.read_text(encoding="utf-8"))
    add("role", _role_text(root, task.get("owner", "")))

    inputs = {}
    skipped = []
    for item in task.get("inputs", []):
        name = item.get("artifact") if isinstance(item, dict) else None
        if not name:
            continue
        if is_sensitive(name):
            skipped.append(name)
            continue
        inputs[name] = read_file(change, name)
    add("task_artifacts", json.dumps(inputs, ensure_ascii=False, sort_keys=True))
    add("task_contract", json.dumps(task, ensure_ascii=False, sort_keys=True, indent=2))

    graph = None
    if codegraph_query and target is not None:
        graph = codegraph_impact(target, codegraph_query, root)
        add("codegraph_impact", json.dumps(graph, ensure_ascii=False, sort_keys=True))

    body = "\n\n".join(
        f"### {name}\n{info['text']}" for name, info in layers.items()
    )
    instruction = (
        "### instruction\n"
        "Use only the provided virtual tools. The task contract and input artifacts are already "
        "embedded above; do not try to read them with tools. Propose candidate edits; never mark "
        "any gate, task, or test as complete."
    )
    text = body + "\n\n" + instruction
    truncated = False
    if len(text) > max_chars:
        text = text[:max_chars] + "\n\n### truncated\ntrue\n"
        truncated = True
    return {
        "text": text,
        "layers": {name: {"sha256": info["sha256"], "bytes": info["bytes"]} for name, info in layers.items()},
        "bytes": len(text.encode()),
        "truncated": truncated,
        "sensitive_skipped": skipped,
        "codegraph": graph,
    }
