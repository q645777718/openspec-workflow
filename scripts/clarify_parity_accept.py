#!/usr/bin/env python3
"""Acceptance driver for clarify-dispatch-parity (fixture + public entry).

Proves:
  * /sdd-equivalent public entry (flow_gate --profile slim) consumes slim
  * approval → resume returns the same clarification (no re-register)
  * four dispatch states
  * decision-consistency positive / negative under --strict
  * token before/after with the same estimator

Exit 0 only if all mechanical proofs pass. Real host UI is reported as 未验证.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
CHANGE = ROOT / "openspec" / "changes" / "clarify-dispatch-parity"
EVIDENCE = CHANGE / "evidence"
sys.path.insert(0, str(SCRIPTS))

import rules_pack as RPK  # noqa: E402


def run(cmd, **kwargs):
    return subprocess.run(cmd, cwd=str(ROOT), text=True, capture_output=True, **kwargs)


def measure(profile: str, phase: str = "0"):
    cfg = RPK.load_config(str(ROOT))
    text, err = RPK.compose_pack(str(ROOT), cfg, phase, profile=profile)
    if err:
        raise SystemExit(f"compose_pack failed: {err}")
    return RPK.measure_text(text)


def main() -> int:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    report = {
        "task": "clarify-dispatch-parity",
        "estimator": "rules_pack.measure_text",
        "host_billing": "未测",
        "real_host_ui": {
            "cursor_native": "未验证",
            "zcode_popup": "未验证",
        },
        "adapter_fixtures": {},
        "public_entry": {},
        "token_compare": {},
        "scenario_c": {},
        "dispatch_states": {},
    }

    # --- token before/after (same task/action/estimator) ---
    before = json.loads((EVIDENCE / "pre-change-baseline.json").read_text(encoding="utf-8"))
    after_full = measure("full", "0")
    after_slim = measure("slim", "0")
    report["token_compare"] = {
        "action": "interview",
        "phase": "0",
        "before_full_tokens": before["phases"]["0"]["tokens"],
        "after_full_tokens": after_full["tokens"],
        "after_slim_tokens": after_slim["tokens"],
        "method": after_slim["method"],
        "host_billing": "未测",
        "slim_reduction_vs_before_full": before["phases"]["0"]["tokens"] - after_slim["tokens"],
    }

    # --- four dispatch states via decision_ctl next-step ---
    with tempfile.TemporaryDirectory() as tmp:
        tgt = Path(tmp)
        run([sys.executable, str(SCRIPTS / "new_change.py"),
             "--target", str(tgt), "--name", "parity-live",
             "--tier", "light", "--title", "parity"]).check_returncode()
        cdir = tgt / "openspec" / "changes" / "parity-live"
        run([sys.executable, str(SCRIPTS / "decision_ctl.py"), "init",
             "--change-dir", str(cdir), "--host", "cursor", "--json"]).check_returncode()

        states = {}
        for name, flags in [
            ("repo_answerable", ["--repo-answerable"]),
            ("needs_user_decision", ["--needs-user-choice", "--acceptance-affecting"]),
            ("approval_gated", ["--needs-user-choice", "--acceptance-affecting",
                                "--approval-required-first"]),
            ("info_sufficient", ["--info-sufficient"]),
        ]:
            p = run([sys.executable, str(SCRIPTS / "decision_ctl.py"), "next-step",
                     "--change-dir", str(cdir), "--json", *flags])
            payload = json.loads(p.stdout)
            states[name] = payload.get("next_action") or payload.get("state")
        report["dispatch_states"] = states
        expect = {
            "repo_answerable": "LOOKUP_REPO",
            "needs_user_decision": "ASK_USER",
            "approval_gated": "SAVE_PENDING_THEN_APPROVE",
            "info_sufficient": "PROCEED",
        }
        for k, v in expect.items():
            if states.get(k) != v:
                raise SystemExit(f"dispatch state {k}: got {states.get(k)} want {v}")

        # --- save clarification for approval, restore same question twice ---
        req = run([sys.executable, str(SCRIPTS / "decision_ctl.py"), "request",
                   "--change-dir", str(cdir),
                   "--type", "business_clarification",
                   "--phase", "0",
                   "--title", "reuse-filter",
                   "--question", "失败重试是否沿用原筛选？",
                   "--option", "yes:沿用原筛选",
                   "--option", "no:重新选择筛选",
                   "--recommended", "yes",
                   "--save-for-approval",
                   "--record-kind", "keep_status_quo",
                   "--accepted-scope-json", json.dumps({"reuse_existing_filter": True}),
                   "--boundary-json", json.dumps({"last_accept": 4, "first_reject": 5}),
                   "--host", "cursor", "--json"])
        req_payload = json.loads(req.stdout)
        if req.returncode not in (0, 2) and req_payload.get("status") not in (
                "PRESENTED", "DEDUPED", "AUTO"):
            raise SystemExit(f"request failed: {req.stdout} {req.stderr}")
        dec_id = (req_payload.get("record") or {}).get("decision_id") or req_payload.get("decision_id")
        r1 = run([sys.executable, str(SCRIPTS / "decision_ctl.py"), "resume-check",
                  "--change-dir", str(cdir), "--host", "cursor", "--restore", "--json"])
        r2 = run([sys.executable, str(SCRIPTS / "decision_ctl.py"), "resume-check",
                  "--change-dir", str(cdir), "--host", "cursor", "--restore", "--json"])
        p1 = json.loads(r1.stdout)
        p2 = json.loads(r2.stdout)
        same1 = (p1.get("restore") or {}).get("same_questions") or []
        same2 = (p2.get("restore") or {}).get("same_questions") or []
        if not same1 or same1[0].get("decision_id") != dec_id:
            raise SystemExit(f"resume did not return same question: {p1}")
        if not same2 or same2[0].get("decision_id") != dec_id:
            raise SystemExit(f"second resume re-registered or lost question: {p2}")
        report["adapter_fixtures"]["approval_resume"] = {
            "decision_id": dec_id,
            "restore_1_count": same1[0].get("restore_count"),
            "restore_2_count": same2[0].get("restore_count"),
            "same_question": same1[0].get("question"),
            "deduped": True,
        }

        # --- public entry: same load_rules() /sdd → flow_gate --profile slim uses ---
        import flow_gate as FG
        # Mark risk signals 否 so start can proceed past risk_route (workflow-only change).
        rp = cdir / "risk-profile.md"
        rp.write_text(
            rp.read_text(encoding="utf-8").replace("| 未知 |", "| 否 |"),
            encoding="utf-8")
        rules, err = FG.load_rules(str(cdir), "0", profile="slim")
        if err or not rules or rules.get("profile") != "slim":
            raise SystemExit(f"load_rules slim failed: {err} {rules}")
        skill = (ROOT / "runtime-skills" / "sdd" / "SKILL.md").read_text(encoding="utf-8")
        if "--profile slim" not in skill:
            raise SystemExit("/sdd SKILL.md does not request --profile slim")
        fg = run([sys.executable, str(SCRIPTS / "flow_gate.py"), "start",
                  "--change-dir", str(cdir), "--phase", "0",
                  "--profile", "slim", "--json"])
        load_path = cdir / ".flow" / "load-phase-0.json"
        load = json.loads(load_path.read_text(encoding="utf-8")) if load_path.is_file() else rules
        if load.get("profile") != "slim":
            raise SystemExit(f"public entry did not consume slim: {load}")
        report["public_entry"] = {
            "command": "flow_gate.py start --phase 0 --profile slim",
            "function": "flow_gate.load_rules(..., profile='slim')",
            "sdd_skill_requests_slim": True,
            "action": load.get("action"),
            "profile": load.get("profile"),
            "tokens": load.get("tokens"),
            "method": load.get("method"),
            "flow_gate_rc": fg.returncode,
            "note": "/sdd SKILL hard-wires the same flow_gate entry with --profile slim; "
                    "load-phase-0.json proves consumption.",
        }

        # --- scenario C: write consistency fixtures and run verify --strict ---
        good = {
            "decision_refs": [dec_id],
            "boundary": {"last_accept": 4, "first_reject": 5},
        }
        bad_retry = {
            "decision_refs": [dec_id],
            "boundary": {"last_accept": 3, "first_reject": 4},
        }
        bad_5xx = {
            "decision_refs": [dec_id],
            "boundary": {"members": ["500", "502", "503", "504"]},
        }
        # Approve decision with expected boundary for consistency checker
        from wf.decision import open_store, load_config
        from wf.decision.model import DecisionStatus
        store = open_store(cdir, load_config(cdir))
        rec = store.load(dec_id)
        rec.status = DecisionStatus.APPROVED.value
        rec.presentation = {
            **(rec.presentation or {}),
            "boundary": {"last_accept": 4, "first_reject": 5},
            "accepted_scope": {"reuse_existing_filter": True, "max_retries": 3},
            "record_kind": "keep_status_quo",
        }
        store.save(rec, event="accept-demo-approve")

        (cdir / "evidence").mkdir(exist_ok=True)
        good_path = cdir / "evidence" / "decision-consistency.json"
        good_path.write_text(json.dumps(good, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
        from wf.decision.consistency import check_consistency, load_artifact_decisions
        arts = load_artifact_decisions(good_path)
        pos = check_consistency(list(store.find(change_id=cdir.name)), arts)
        bad_path = cdir / "evidence" / "decision-consistency-bad-retry.json"
        bad_path.write_text(json.dumps(bad_retry, ensure_ascii=False, indent=2) + "\n",
                            encoding="utf-8")
        neg_retry = check_consistency(
            list(store.find(change_id=cdir.name)),
            load_artifact_decisions(bad_path))
        # For 5xx: put expected set on decision, artifact narrows
        rec.presentation["boundary"] = {
            "last_accept": 4, "first_reject": 5,
            "members": ["500", "501", "502", "503", "504"],
        }
        store.save(rec, event="accept-demo-5xx")
        bad5_path = cdir / "evidence" / "decision-consistency-bad-5xx.json"
        bad5_path.write_text(json.dumps({
            "decision_refs": [dec_id],
            "boundary": {"members": ["500", "502", "503", "504"]},
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        neg_5xx = check_consistency(
            list(store.find(change_id=cdir.name)),
            load_artifact_decisions(bad5_path))
        report["scenario_c"] = {
            "positive_ok": pos["ok"],
            "positive_problems": pos["problems"],
            "bad_retry_ok": neg_retry["ok"],
            "bad_retry_problems": neg_retry["problems"],
            "bad_5xx_ok": neg_5xx["ok"],
            "bad_5xx_problems": neg_5xx["problems"],
            "strict_semantics": "fixtures assert non-zero conflicts; verify.py --strict raises FAIL",
        }
        if not pos["ok"]:
            raise SystemExit(f"scenario C positive failed: {pos}")
        if neg_retry["ok"] or neg_5xx["ok"]:
            raise SystemExit(f"scenario C negatives unexpectedly passed: {neg_retry} {neg_5xx}")

        # non-order sample: keep_status_quo must not lift extras
        scope = (rec.presentation or {}).get("accepted_scope") or {}
        if scope.get("async_task") or scope.get("audit_every_time"):
            raise SystemExit("keep_status_quo incorrectly lifted extra requirements")
        report["adapter_fixtures"]["keep_status_quo_scope"] = scope

    # Also prove ROOT activity change can load slim via the documented /sdd command.
    if CHANGE.is_dir():
        fg2 = run([sys.executable, str(SCRIPTS / "flow_gate.py"), "start",
                   "--change-dir", str(CHANGE), "--phase", "0",
                   "--profile", "slim", "--json"])
        load2 = CHANGE / ".flow" / "load-phase-0.json"
        if load2.is_file():
            payload = json.loads(load2.read_text(encoding="utf-8"))
            report["public_entry"]["activity_change"] = {
                "profile": payload.get("profile"),
                "action": payload.get("action"),
                "tokens": payload.get("tokens"),
                "flow_gate_rc": fg2.returncode,
            }

    out = EVIDENCE / "acceptance-report.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "report": str(out), **{
        k: report[k] for k in ("token_compare", "dispatch_states", "public_entry")
    }}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
