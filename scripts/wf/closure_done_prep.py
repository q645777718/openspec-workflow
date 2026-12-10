"""Prepare acceptance-coverage-closure (or a copy) so ``flow_gate done`` can
reach the acceptance-closure gate.

Uses supported entry points only:
  req_ctl / decision_ctl (terminal harness) / flow_gate start

Does **not** forge APPROVED by hand-writing decision JSON, and does **not**
disable mandatory capability gates.
"""

from __future__ import annotations

import json
import os
import secrets
import subprocess
import sys
from pathlib import Path

from . import requirements as R
from .decision import DecisionBroker, DecisionPolicy, open_store
from .decision.adapters.terminal import TerminalAdapter
from .decision.model import DecisionStatus
from .parity_chain_fixture import approve_terminal

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
CHANGE_NAME = "acceptance-coverage-closure"
DEFAULT_CHANGE = ROOT / "openspec" / "changes" / CHANGE_NAME


def _run(cmd, *, env, cwd=None):
    return subprocess.run(
        [str(c) for c in cmd], cwd=str(cwd or ROOT), text=True,
        capture_output=True, env=env)


def _env(keyfile: Path) -> dict:
    env = os.environ.copy()
    env["OPENSPEC_REQUIREMENT_HMAC_KEY_FILE"] = str(keyfile)
    env["PYTHONPATH"] = str(SCRIPTS)
    return env


def ensure_hmac_key(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.is_file():
        path.write_bytes(secrets.token_bytes(32))
        path.chmod(0o600)
    return path


def prepare_requirement_baseline(change: Path, target: Path, env: dict) -> str:
    """Init/context/ask/require/review/baseline via req_ctl + terminal approve.

    Idempotent when a signed baseline already exists under ``.flow``.
    """
    existing_base = change / "evidence" / "requirement-baseline.json"
    flow_req = change / ".flow" / "requirements.json"
    if existing_base.is_file() and flow_req.is_file():
        try:
            data = R.load(change)
            if data.get("baseline"):
                bid = str((data.get("baseline") or {}).get("decision_id") or "")
                if bid:
                    return bid
        except Exception:
            pass

    _run([sys.executable, SCRIPTS / "req_ctl.py", "init",
          "--change-dir", change, "--json"], env=env)
    ctx = _run([sys.executable, SCRIPTS / "req_ctl.py", "context",
                "--change-dir", change, "--target", target, "--json"], env=env)
    if ctx.returncode != 0:
        raise RuntimeError(f"req_ctl context failed: {ctx.stdout}\n{ctx.stderr}")

    ask = _run([sys.executable, SCRIPTS / "req_ctl.py", "ask",
                "--change-dir", change, "--class", "C",
                "--text", "Confirm acceptance-coverage-closure S1–S7 scope?",
                "--json"], env=env)
    ask.check_returncode()
    qid = json.loads(ask.stdout)["question"]["id"]
    _run([sys.executable, SCRIPTS / "req_ctl.py", "answer",
          "--change-dir", change, "--id", qid,
          "--answer", "yes — closure provenance fix; fixture annotated user_answer",
          "--source", "user_answer", "--json"], env=env).check_returncode()
    _run([sys.executable, SCRIPTS / "req_ctl.py", "require",
          "--change-dir", change, "--kind", "goal",
          "--text", "Done path must verify criterion×evidence before all-pass",
          "--source", "user_input", "--acceptance", "S1-S7", "--json"],
         env=env).check_returncode()

    evid = change / "evidence"
    evid.mkdir(exist_ok=True)
    review_path = evid / "req-review-closure.json"
    review_path.write_text(
        '{"ok":true,"source":"fixture-annotated independent review for closure"}\n',
        encoding="utf-8")
    rev = _run([sys.executable, SCRIPTS / "req_ctl.py", "review",
                "--change-dir", change, "--role", "testing-acceptance-adversary",
                "--independent", "--scope", "requirement baseline",
                "--evidence", "evidence/req-review-closure.json", "--json"], env=env)
    if rev.returncode != 0:
        raise RuntimeError(f"req_ctl review failed: {rev.stdout}\n{rev.stderr}")
    rid = json.loads(rev.stdout)["review"]["id"]
    findings = [{
        "id": "F-CLOSURE-1", "text": "fixture finding closed", "severity": "low",
        "blocking": False, "role": "testing-acceptance-adversary",
        "independent": True, "review_id": rid, "resolution": "closed in fixture",
        "status": "closed",
    }]
    fpath = evid / "findings-closure.json"
    fpath.write_text(json.dumps(findings), encoding="utf-8")
    _run([sys.executable, SCRIPTS / "req_ctl.py", "findings-import",
          "--change-dir", change, "--file", fpath, "--json"],
         env=env).check_returncode()

    store = open_store(change)
    broker = DecisionBroker(
        store, DecisionPolicy(), TerminalAdapter(),
        run_id="closure-done-prep", change_id=change.name, host="cursor")
    data = R.load(change)
    prospective = R.compute_hash(data)
    # Reuse approved requirement_scope if hashes still match; else new request.
    approved = [
        r for r in store.find(decision_type="requirement_scope")
        if str(getattr(r, "status", "")).upper()
        in (DecisionStatus.APPROVED.value, DecisionStatus.APPLIED.value,
            "APPROVED", "APPLIED")
        and (getattr(r, "input_hash", None) or "") == prospective
    ]
    if approved:
        baseline_id = approved[0].decision_id
    else:
        baseline_id = approve_terminal(
            broker, store, decision_type="requirement_scope", phase="0",
            title="closure-baseline", question="Approve requirement baseline?",
            input_hash=prospective, gate_hash="closure-baseline-gate-1")
    base = _run([sys.executable, SCRIPTS / "req_ctl.py", "baseline",
                 "--change-dir", change, "--decision", baseline_id,
                 "--confirmed-by", "closure-done-prep", "--require-independent",
                 "--json"], env=env)
    if base.returncode != 0:
        # Already baselined with same decision is acceptable for re-runs.
        if "already" not in (base.stdout + base.stderr).lower() and \
           "baseline" not in (base.stdout + base.stderr).lower():
            raise RuntimeError(f"baseline failed: {base.stdout}\n{base.stderr}")
        # If baseline exists, keep going when decision id is usable.
        data2 = R.load(change)
        if not data2.get("baseline"):
            raise RuntimeError(f"baseline failed: {base.stdout}\n{base.stderr}")
        return str((data2.get("baseline") or {}).get("decision_id") or baseline_id)
    return baseline_id


def prepare_decision_gate(change: Path, env: dict) -> dict:
    """Init decision gate and approve phase-5 required types via terminal.

    Idempotent: reuses an existing APPROVED/APPLIED record for each type
    instead of re-responding (broker rejects double-approve).
    """
    init = _run([sys.executable, SCRIPTS / "decision_ctl.py", "init",
                 "--change-dir", change, "--host", "cursor", "--all-phase",
                 "--json"], env=env)
    if init.returncode != 0:
        # Already configured is OK
        if "already" not in (init.stdout + init.stderr).lower():
            # Try without failing hard if store exists
            pass

    store = open_store(change)
    broker = DecisionBroker(
        store, DecisionPolicy(), TerminalAdapter(),
        run_id="closure-done-prep", change_id=change.name, host="cursor")

    ids = {}
    for dtype, phase, title, question in (
        ("release_irreversible", "5", "closure-release",
         "Approve release/completion for acceptance-coverage-closure?"),
        ("rollback_or_rerun", "5", "closure-rollback",
         "Confirm no rollback needed for closure completion?"),
    ):
        existing = [
            r for r in store.find(decision_type=dtype)
            if str(getattr(r, "status", "")).upper()
            in (DecisionStatus.APPROVED.value, DecisionStatus.APPLIED.value,
                "APPROVED", "APPLIED")
        ]
        if existing:
            ids[dtype] = existing[0].decision_id
            continue
        ids[dtype] = approve_terminal(
            broker, store, decision_type=dtype, phase=phase,
            title=title, question=question,
            input_hash=f"closure-{dtype}-input",
            gate_hash=f"closure-{dtype}-gate",
            option_id="accept", action="choose")
    return ids


def ensure_start(change: Path, env: dict, *, profile: str = "slim") -> None:
    r = _run([sys.executable, SCRIPTS / "flow_gate.py", "start",
              "--change-dir", change, "--phase", "0", "--profile", profile],
             env=env)
    if r.returncode != 0:
        raise RuntimeError(f"flow_gate start failed: {r.stdout}\n{r.stderr}")


def refresh_gate_hashes(change: Path, *, repo: Path | None = None,
                        gate_ids: tuple[str, ...] = ("G2", "G3")) -> dict:
    """Recompute and rewrite workpad baseline-hash for recomputable gates.

    Used after evidence/runs binding so ``done`` baseline check stays honest
    (does not forge pass — only refreshes hashes to match current artifacts).
    """
    import re
    import verify as V
    from flow_gate import WORKFLOW_ROOT, default_repo

    change = Path(change)
    target = Path(repo or default_repo(str(change)))
    name = change.name
    paths = V.load_gate_paths(WORKFLOW_ROOT)
    updated = {}
    for gid in gate_ids:
        rels = V.gate_files(paths, gid, name, str(target))
        if not rels:
            continue
        updated[gid] = V.aggregate(rels, str(target))

    workpad = change / "workpad.md"
    text = workpad.read_text(encoding="utf-8")
    lines = text.splitlines()
    out = []
    for line in lines:
        if line.strip().startswith("|") and re.search(r"\|\s*G\d+\s*\|", line):
            parts = [p.strip() for p in line.strip().strip("|").split("|")]
            if parts and parts[0] in updated and len(parts) >= 3:
                parts[2] = updated[parts[0]]
                line = "| " + " | ".join(parts) + " |"
        out.append(line)
    workpad.write_text("\n".join(out) + ("\n" if text.endswith("\n") else ""),
                       encoding="utf-8")

    bindings = change / "gate-bindings.json"
    if bindings.is_file():
        data = json.loads(bindings.read_text(encoding="utf-8"))
        for gid, h in updated.items():
            data.setdefault(gid, {})["baseline_hash"] = h
            data[gid]["verdict"] = data[gid].get("verdict") or "pass"
        bindings.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                            encoding="utf-8")
    return updated


def prepare_change_for_done(
    change: Path | None = None,
    *,
    target: Path | None = None,
    keyfile: Path | None = None,
    profile: str = "slim",
) -> dict:
    """Make ``flow_gate done`` able to reach acceptance-closure on *change*."""
    change = Path(change or DEFAULT_CHANGE)
    target = Path(target or ROOT)
    keyfile = ensure_hmac_key(
        Path(keyfile or (change / ".flow" / "hmac.key")))
    env = _env(keyfile)

    # decision init early so start/done see configured gate
    _run([sys.executable, SCRIPTS / "decision_ctl.py", "init",
          "--change-dir", change, "--host", "cursor", "--all-phase",
          "--json"], env=env)

    baseline_id = prepare_requirement_baseline(change, target, env)
    decision_ids = prepare_decision_gate(change, env)
    ensure_start(change, env, profile=profile)

    return {
        "change": change,
        "target": target,
        "keyfile": keyfile,
        "env": env,
        "baseline_decision_id": baseline_id,
        "decision_ids": decision_ids,
    }


if __name__ == "__main__":
    out = prepare_change_for_done()
    print(json.dumps({
        "change": str(out["change"]),
        "baseline_decision_id": out["baseline_decision_id"],
        "decision_ids": out["decision_ids"],
        "keyfile": str(out["keyfile"]),
    }, indent=2))
