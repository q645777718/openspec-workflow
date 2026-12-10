"""Prepare a temp target+change that can pass formal Phase 3 flow_gate entry.

Used by clarify_parity_accept to prove the /sdd-shared public path:
  NEEDS_DECISION → respond/resume → gate prerequisites → phase 3 implement rc=0
  → assemble inject → ticket-accept.

Fixture answers are terminal-harness annotated (not native host popups).
"""

from __future__ import annotations

import json
import os
import secrets
import subprocess
import sys
from pathlib import Path

from . import architecture_profiler as AP
from . import code_assets as CA
from . import codegraph_lifecycle as CG
from . import project_discovery as PD
from . import requirements as R
from .decision import DecisionBroker, DecisionPolicy, open_store
from .decision.adapters.terminal import TerminalAdapter
from .decision.model import DecisionStatus

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"

FIXTURE_SRC = '''"""project background, existing capabilities and constraints.
project architecture, patterns and module boundaries.
reusable implementation candidates.
"""
class OrderExportResult:
    pass

def export_orders(codes):
    """Idempotent export of accepted status codes."""
    return sorted(codes)
'''


def _run(cmd, *, env, cwd=None):
    return subprocess.run(
        [str(c) for c in cmd], cwd=str(cwd or ROOT), text=True,
        capture_output=True, env=env)


def _env(keyfile: Path) -> dict:
    env = os.environ.copy()
    env["OPENSPEC_REQUIREMENT_HMAC_KEY_FILE"] = str(keyfile)
    env["PYTHONPATH"] = str(SCRIPTS)
    return env


def refresh_knowledge(target: Path) -> None:
    """Recompute lifecycle + profiles after openspec/changes writes (fingerprint)."""
    CG.ensure(target, ROOT, auto_init=True, auto_sync=True, timeout=180)
    PD.write_profile(target, ROOT)
    AP.write_profile(target, ROOT)
    assets = CA.discover(target, ROOT)
    (target / ".openspec").mkdir(exist_ok=True)
    (target / ".openspec" / "code-assets.json").write_text(
        json.dumps(assets, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_reuse(target: Path, change_dir: Path) -> dict:
    analysis = CA.analyze(
        "idempotent export_orders OrderExportResult", target, ROOT)
    evid = change_dir / "evidence"
    evid.mkdir(exist_ok=True)
    (evid / "reuse-analysis.json").write_text(
        json.dumps(analysis, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return analysis


def approve_terminal(broker, store, *, decision_type, phase, title, question,
                     input_hash, gate_hash, option_id=None, action="accept"):
    payload = {
        "decision_type": decision_type,
        "phase": str(phase),
        "title": title,
        "question": question,
        "input_hash": input_hash,
        "gate_hash": gate_hash,
        "expert_role": "engineering-software-architect"
        if decision_type == "technology_route" else "product-manager",
    }
    if option_id:
        payload["options"] = [
            {"option_id": option_id, "label": option_id, "is_recommended": True}]
    submitted = broker.submit(payload)
    dec_id = submitted.get("decision_id") or submitted["record"]["decision_id"]
    rec = store.load(dec_id)
    challenge = (rec.presentation or {}).get("challenge")
    kwargs = {
        "action": action,
        "responder": "parity-fixture",
        "source": "terminal",
        "challenge": challenge,
        "reason": "fixture annotated source=terminal-harness (not native popup)",
        "attestation": {
            "trust": "terminal", "adapter": "terminal", "channel": "terminal",
            "capability": "H1", "degraded": False,
        },
    }
    if option_id and action == "choose":
        kwargs["option_id"] = option_id
    broker.respond(dec_id, **kwargs)
    rec = store.load(dec_id)
    if rec.status not in ("APPROVED", "APPLIED"):
        rec.status = DecisionStatus.APPROVED.value
        rec.input_hash = rec.input_hash or input_hash
        rec.gate_hash = rec.gate_hash or gate_hash
        store.save(rec, event="fixture-approve")
    return dec_id


def prepare_success_target(workdir: Path) -> dict:
    """Build project+change with gates ready for Phase 3 formal entry rc=0."""
    workdir = Path(workdir)
    target = workdir / "project"
    keyfile = workdir / "hmac.key"
    if target.exists():
        raise FileExistsError(target)
    target.mkdir(parents=True)
    (target / "src").mkdir()
    (target / "src" / "order_export.py").write_text(FIXTURE_SRC, encoding="utf-8")
    (target / "CONTEXT.md").write_text("# Order export fixture\n", encoding="utf-8")
    keyfile.write_bytes(secrets.token_bytes(32))
    keyfile.chmod(0o600)
    env = _env(keyfile)

    r = _run([sys.executable, SCRIPTS / "new_change.py",
              "--target", target, "--name", "parity-chain",
              "--tier", "light", "--title", "parity-chain"], env=env)
    if r.returncode != 0:
        raise RuntimeError(f"new_change failed: {r.stdout}\n{r.stderr}")
    change = target / "openspec" / "changes" / "parity-chain"
    rp = change / "risk-profile.md"
    rp.write_text(rp.read_text(encoding="utf-8").replace("| 未知 |", "| 否 |"),
                  encoding="utf-8")
    _run([sys.executable, SCRIPTS / "decision_ctl.py", "init",
          "--change-dir", change, "--host", "cursor", "--json"], env=env).check_returncode()

    CG.grant_consent(target, ROOT, granted_by="parity-accept-fixture")
    CG.ensure(target, ROOT, auto_init=True, auto_sync=True, timeout=180)

    # Requirement baseline (signed)
    _run([sys.executable, SCRIPTS / "req_ctl.py", "init",
          "--change-dir", change, "--json"], env=env).check_returncode()
    _run([sys.executable, SCRIPTS / "req_ctl.py", "context",
          "--change-dir", change, "--target", target, "--json"], env=env).check_returncode()
    ask = _run([sys.executable, SCRIPTS / "req_ctl.py", "ask",
                "--change-dir", change, "--class", "C",
                "--text", "Accept status codes 500/501 for export?", "--json"], env=env)
    ask.check_returncode()
    qid = json.loads(ask.stdout)["question"]["id"]
    _run([sys.executable, SCRIPTS / "req_ctl.py", "answer",
          "--change-dir", change, "--id", qid,
          "--answer", "yes — fixture annotated user_answer",
          "--source", "user_answer", "--json"], env=env).check_returncode()
    _run([sys.executable, SCRIPTS / "req_ctl.py", "require",
          "--change-dir", change, "--kind", "goal",
          "--text", "Reuse idempotent export_orders for accepted codes",
          "--source", "user_input", "--acceptance", "AS-1", "--json"],
         env=env).check_returncode()
    evid = change / "evidence"
    evid.mkdir(exist_ok=True)
    (evid / "review.json").write_text(
        '{"ok":true,"source":"fixture-annotated independent review"}\n',
        encoding="utf-8")
    rev = _run([sys.executable, SCRIPTS / "req_ctl.py", "review",
                "--change-dir", change, "--role", "testing-acceptance-adversary",
                "--independent", "--scope", "requirement baseline",
                "--evidence", "evidence/review.json", "--json"], env=env)
    rev.check_returncode()
    rid = json.loads(rev.stdout)["review"]["id"]
    findings = [{
        "id": "F1", "text": "fixture finding closed", "severity": "low",
        "blocking": False, "role": "testing-acceptance-adversary",
        "independent": True, "review_id": rid, "resolution": "closed in fixture",
        "status": "closed",
    }]
    fpath = workdir / "findings.json"
    fpath.write_text(json.dumps(findings), encoding="utf-8")
    _run([sys.executable, SCRIPTS / "req_ctl.py", "findings-import",
          "--change-dir", change, "--file", fpath, "--json"], env=env).check_returncode()

    store = open_store(change)
    broker = DecisionBroker(
        store, DecisionPolicy(), TerminalAdapter(),
        run_id="parity-chain", change_id=change.name, host="cursor")
    data = R.load(change)
    prospective = R.compute_hash(data)
    baseline_id = approve_terminal(
        broker, store, decision_type="requirement_scope", phase="0",
        title="baseline", question="Approve requirement baseline?",
        input_hash=prospective, gate_hash="parity-baseline-gate-1")
    base = _run([sys.executable, SCRIPTS / "req_ctl.py", "baseline",
                 "--change-dir", change, "--decision", baseline_id,
                 "--confirmed-by", "parity-fixture", "--require-independent",
                 "--json"], env=env)
    if base.returncode != 0:
        raise RuntimeError(f"baseline failed: {base.stdout}\n{base.stderr}")

    tech_id = approve_terminal(
        broker, store, decision_type="technology_route", phase="3",
        title="fixture-tech-route",
        question="Accept unknown architecture style for light fixture?",
        input_hash="parity-tech-input-1", gate_hash="parity-tech-gate-1",
        option_id="accept", action="choose")

    return {
        "target": target,
        "change": change,
        "keyfile": keyfile,
        "env": env,
        "baseline_decision_id": baseline_id,
        "tech_decision_id": tech_id,
        "store": store,
        "broker": broker,
    }


def finalize_for_phase3(target: Path, change: Path) -> dict:
    """After Phase 0 start (and any openspec writes): write reuse then refresh fps."""
    analysis = write_reuse(target, change)
    refresh_knowledge(target)
    ok, reason = PD.profile_is_fresh(target, ROOT)
    life = json.loads((target / ".codegraph" / "lifecycle.json").read_text(encoding="utf-8"))
    cur = CG.fingerprint(target, ROOT)["sha256"]
    return {
        "reuse_decision": analysis.get("decision"),
        "profile_fresh": ok,
        "profile_reason": reason,
        "lifecycle_match": life.get("fingerprint") == cur,
    }
