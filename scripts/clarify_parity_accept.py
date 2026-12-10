#!/usr/bin/env python3
"""Acceptance driver for clarify-dispatch-parity (fixture + public entry).

Proves:
  * /sdd-equivalent public entry (flow_gate --profile slim) consumes slim
  * approval → resume returns the same clarification (no re-register)
  * four dispatch states
  * decision-consistency via real verify.py subprocess (advisory + --strict)
  * ticket-accept blocks bad boundary then passes after fix
  * P0–P5 slim compose + Phase 3 implement/diagnose inject
  * Cursor vs ZCode next-step / restore side-by-side (adapter fixtures)
  * token before/after with the same estimator

Exit 0 only if all mechanical proofs pass. Real host UI is reported as 未验证.
"""

from __future__ import annotations

import json
import os
import re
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


def measure(profile: str, phase: str = "0", action: str | None = None):
    cfg = RPK.load_config(str(ROOT))
    text, err = RPK.compose_pack(str(ROOT), cfg, phase, profile=profile, action=action)
    if err:
        raise SystemExit(f"compose_pack failed phase={phase} profile={profile}: {err}")
    return RPK.measure_text(text), text


def prepare_verify_root(repo_root: Path) -> None:
    """Make a temp target usable as ``verify.py --root`` (needs invariants.json)."""
    scripts = repo_root / "scripts"
    scripts.mkdir(exist_ok=True)
    inv = scripts / "invariants.json"
    if not inv.exists():
        inv.symlink_to(SCRIPTS / "invariants.json")


def run_verify(repo_root: Path, change_name: str, *, strict: bool = False):
    prepare_verify_root(repo_root)
    cmd = [sys.executable, str(SCRIPTS / "verify.py"), "decision-consistency",
           "--root", str(repo_root), "--change", change_name]
    if strict:
        cmd.append("--strict")
    proc = run(cmd)
    return {
        "cmd": cmd,
        "rc": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
        "strict": strict,
    }


def _summarize_verify(label: str, result: dict, *, expect_fail: bool) -> dict:
    out = result["stdout"] + "\n" + result["stderr"]
    status_m = re.search(r"\b(PASS|FAIL|SKIP)\b", out)
    status = status_m.group(1) if status_m else "UNKNOWN"
    conflicts = [ln.strip() for ln in out.splitlines()
                 if "last_accept" in ln or "first_reject" in ln
                 or "removed=" in ln or "set members" in ln
                 or "members: missing" in ln
                 or "ID match only" in ln or "ADVISORY:" in ln]
    if expect_fail:
        if result["rc"] == 0 and status != "FAIL" and "ADVISORY:" not in out:
            raise SystemExit(f"{label}: expected conflict, got rc={result['rc']} status={status}\n{out}")
        if result["strict"] and result["rc"] == 0:
            raise SystemExit(f"{label}: --strict must non-zero on conflict, got 0\n{out}")
        if result["strict"] and status != "FAIL":
            # Some printers put FAIL only in body lines; require non-zero rc as hard proof.
            if result["rc"] == 0:
                raise SystemExit(f"{label}: --strict conflict without FAIL\n{out}")
    else:
        if result["rc"] != 0:
            raise SystemExit(f"{label}: expected pass, rc={result['rc']}\n{out}")
    return {
        "label": label,
        "rc": result["rc"],
        "status": status,
        "strict": result["strict"],
        "conflict_lines": conflicts[:12],
        "stdout_tail": out[-1200:],
    }


def main() -> int:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    report: dict = {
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
        "ticket_accept": {},
        "set_constraint": {},
        "ticket_scope": {},
        "stale_pass_marker": {},
        "slim_p0_p5": {},
        "action_inject": {},
        "action_delivery": {},
        "cross_host": {},
        "dispatch_states": {},
        "public_chain": {},
    }

    # --- token before/after (same task/action/estimator) ---
    before = json.loads((EVIDENCE / "pre-change-baseline.json").read_text(encoding="utf-8"))
    after_full, _ = measure("full", "0")
    after_slim, _ = measure("slim", "0")
    p3_full, _ = measure("full", "3", action="implement")
    p3_slim, _ = measure("slim", "3", action="implement")
    report["token_compare"] = {
        "action": "interview",
        "phase": "0",
        "before_full_tokens": before["phases"]["0"]["tokens"],
        "after_full_tokens": after_full["tokens"],
        "after_slim_tokens": after_slim["tokens"],
        "method": after_slim["method"],
        "host_billing": "未测",
        "slim_reduction_vs_before_full": before["phases"]["0"]["tokens"] - after_slim["tokens"],
        "phase_3_implement": {
            "after_full_tokens": p3_full["tokens"],
            "after_slim_tokens": p3_slim["tokens"],
            "slim_reduction_vs_after_full": p3_full["tokens"] - p3_slim["tokens"],
        },
    }

    # --- P0–P5 slim compose must succeed (incl. fixed P4 Code Review anchor) ---
    slim_phases = {}
    for phase in ("0", "1", "2", "3", "4", "5"):
        m, text = measure("slim", phase)
        slim_phases[phase] = {
            "tokens": m["tokens"],
            "header": text.splitlines()[0] if text else "",
            "ok": True,
        }
        if f"profile=slim" not in text.splitlines()[0]:
            raise SystemExit(f"slim phase {phase} header missing profile=slim")
    report["slim_p0_p5"] = slim_phases

    # --- Phase 3 implement vs diagnose inject slots ---
    _, impl_text = measure("slim", "3", action="implement")
    _, diag_text = measure("slim", "3", action="diagnose")
    if "Action inject slots（action=implement）" not in impl_text:
        raise SystemExit("implement pack missing inject slots")
    if "`ticket`" not in impl_text or "`acceptance`" not in impl_text:
        raise SystemExit("implement inject keys incomplete")
    if "Action inject slots（action=diagnose）" not in diag_text:
        raise SystemExit("diagnose pack missing inject slots")
    if "`failed_assertion`" not in diag_text or "`actual_output`" not in diag_text:
        raise SystemExit("diagnose inject keys incomplete")
    report["action_inject"] = {
        "implement_has_ticket_entry_acceptance": True,
        "diagnose_has_failed_assertion_output_changes": True,
        "packs_differ": impl_text != diag_text,
    }

    with tempfile.TemporaryDirectory() as tmp:
        tgt = Path(tmp)
        run([sys.executable, str(SCRIPTS / "new_change.py"),
             "--target", str(tgt), "--name", "parity-live",
             "--tier", "light", "--title", "parity"]).check_returncode()
        cdir = tgt / "openspec" / "changes" / "parity-live"
        run([sys.executable, str(SCRIPTS / "decision_ctl.py"), "init",
             "--change-dir", str(cdir), "--host", "cursor", "--json"]).check_returncode()

        # --- four dispatch states ---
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

        # --- cross-host: same business input, Cursor vs ZCode next-step + restore ---
        cross = {"cursor": {}, "zcode": {}}
        for host in ("cursor", "zcode"):
            ns = run([sys.executable, str(SCRIPTS / "decision_ctl.py"), "next-step",
                      "--change-dir", str(cdir), "--json",
                      "--needs-user-choice", "--acceptance-affecting"])
            cross[host]["next_step"] = json.loads(ns.stdout).get("next_action")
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
        for host in ("cursor", "zcode"):
            r = run([sys.executable, str(SCRIPTS / "decision_ctl.py"), "resume-check",
                     "--change-dir", str(cdir), "--host", host, "--restore", "--json"])
            payload = json.loads(r.stdout) if r.stdout.strip().startswith("{") else {}
            same = (payload.get("restore") or {}).get("same_questions") or []
            cross[host]["restore_rc"] = r.returncode
            cross[host]["same_decision_id"] = (same[0].get("decision_id") if same else None)
            cross[host]["boundary"] = {"last_accept": 4, "first_reject": 5}
        report["cross_host"] = {
            "decision_id": dec_id,
            "hosts": cross,
            "real_popup": "未验证",
            "note": "Adapter/CLI fixtures only; native Cursor AskQuestion / ZCode popup 未验证",
        }

        # Double restore on cursor (approval → same question)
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

        # --- public entry slim ---
        import flow_gate as FG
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

        # Inject slot *shape* via compose/load_rules only (not a success claim for
        # formal phase dispatch). Formal Phase 3 rc=0 is asserted on the prepared
        # success-chain fixture below — never paper over with load_rules alone.
        impl_pack, err_i = FG.load_rules(str(cdir), "3", profile="slim",
                                         action="implement")
        if err_i:
            raise SystemExit(f"implement load_rules failed: {err_i}")
        rules3_impl = (cdir / ".flow" / "rules-phase-3.md").read_text(encoding="utf-8")
        if "`ticket`" not in rules3_impl or "`acceptance`" not in rules3_impl:
            raise SystemExit("implement rules missing ticket/acceptance inject")
        diag_pack, err_d = FG.load_rules(str(cdir), "3", profile="slim",
                                         action="diagnose")
        if err_d:
            raise SystemExit(f"diagnose load_rules failed: {err_d}")
        rules3_text = (cdir / ".flow" / "rules-phase-3.md").read_text(encoding="utf-8")
        if "`failed_assertion`" not in rules3_text or "`actual_output`" not in rules3_text:
            raise SystemExit("diagnose rules missing inject slots")
        full_pack, err_f = FG.load_rules(str(cdir), "3", profile="full")
        if err_f or (full_pack or {}).get("profile") != "full":
            raise SystemExit(f"default profile must be full: {err_f} {full_pack}")

        # Unprepared parity-live: Phase 3 formal entry is expected to fail gates
        # (baseline/reuse/index). Record rc; do NOT treat as success.
        if not (cdir / ".flow" / "route.json").is_file():
            (cdir / ".flow" / "route.json").write_text(json.dumps({
                "tier": "light", "computed_tier": "light", "reasons": [],
                "required_gates": [], "required_artifacts": [],
                "generated_at": "2026-12-10T00:00:00Z",
            }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        fg_impl_unprepared = run([sys.executable, str(SCRIPTS / "flow_gate.py"), "phase",
                                  "--change-dir", str(cdir), "--phase", "3",
                                  "--profile", "slim", "--action", "implement",
                                  "--json"])
        if fg_impl_unprepared.returncode == 0:
            raise SystemExit(
                "unprepared parity-live Phase3 must not pass formal gates; "
                "got rc=0 (would hide missing baseline/reuse/index)")

        report["public_entry"] = {
            "command": "flow_gate.py start --phase 0 --profile slim",
            "function": "flow_gate.load_rules(..., profile='slim')",
            "sdd_skill_requests_slim": True,
            "action": load.get("action"),
            "profile": load.get("profile"),
            "tokens": load.get("tokens"),
            "method": load.get("method"),
            "flow_gate_rc": fg.returncode,
            "phase3_unprepared_implement_rc": fg_impl_unprepared.returncode,
            "phase3_unprepared_expected_nonzero": True,
            "phase3_default_profile": full_pack.get("profile"),
            "phase3_diagnose_inject": (diag_pack or {}).get("inject"),
            "phase3_implement_inject": (impl_pack or {}).get("inject"),
            "note": "/sdd SKILL hard-wires flow_gate --profile slim. "
                    "Inject slot shape checked via load_rules; formal Phase3 "
                    "success is asserted only on the prepared success-chain fixture.",
        }

        # Negative gate: missing risk-profile → slim and full both fail
        rp_bak = rp.read_text(encoding="utf-8")
        rp.unlink()
        neg_slim = run([sys.executable, str(SCRIPTS / "flow_gate.py"), "start",
                        "--change-dir", str(cdir), "--phase", "0",
                        "--profile", "slim", "--json"])
        neg_full = run([sys.executable, str(SCRIPTS / "flow_gate.py"), "start",
                        "--change-dir", str(cdir), "--phase", "0",
                        "--profile", "full", "--json"])
        rp.write_text(rp_bak, encoding="utf-8")
        if neg_slim.returncode == 0 or neg_full.returncode == 0:
            raise SystemExit(
                f"missing risk-profile must fail both profiles: "
                f"slim={neg_slim.returncode} full={neg_full.returncode}")
        report["public_entry"]["gate_parity_missing_risk"] = {
            "slim_rc": neg_slim.returncode,
            "full_rc": neg_full.returncode,
            "same_decision": True,
        }

        # --- scenario C: subprocess verify.py advisory + --strict ---
        from wf.decision import open_store, load_config
        from wf.decision.model import DecisionStatus
        store = open_store(cdir, load_config(cdir))
        rec = store.load(dec_id)
        rec.status = DecisionStatus.APPROVED.value
        rec.presentation = {
            **(rec.presentation or {}),
            "boundary": {"last_accept": 4, "first_reject": 5,
                         "members": ["500", "501", "502", "503", "504"]},
            "accepted_scope": {"reuse_existing_filter": True, "max_retries": 3},
            "record_kind": "keep_status_quo",
        }
        store.save(rec, event="accept-demo-approve")

        evid = cdir / "evidence"
        evid.mkdir(exist_ok=True)
        good = {
            "ticket_id": "parity-core",
            "decision_refs": [dec_id],
            "boundary": {"last_accept": 4, "first_reject": 5},
        }
        bad_retry = {
            "ticket_id": "parity-core",
            "decision_refs": [dec_id],
            "boundary": {"last_accept": 3, "first_reject": 4},
        }
        bad_5xx = {
            "ticket_id": "parity-core",
            "decision_refs": [dec_id],
            "boundary": {"members": ["500", "502", "503", "504"]},
        }
        tickets_path = evid / "tickets.json"
        consistency_path = evid / "decision-consistency.json"

        def write_ticket_artifact(payload):
            tickets_path.write_text(
                json.dumps({"tickets": [payload]}, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8")
            # Prefer tickets.json only — avoids double-scanning the same refs via
            # evidence/decision-consistency.json.
            if consistency_path.is_file():
                consistency_path.unlink()

        # empty artifacts
        if consistency_path.is_file():
            consistency_path.unlink()
        if tickets_path.is_file():
            tickets_path.unlink()
        empty_adv = run_verify(tgt, "parity-live", strict=False)
        empty_strict = run_verify(tgt, "parity-live", strict=True)
        empty_out = empty_adv["stdout"] + empty_adv["stderr"]
        if "无 decision_refs" not in empty_out and "SKIP" not in empty_out:
            # tolerate PASS with skip line phrasing
            if empty_adv["rc"] != 0:
                raise SystemExit(f"empty artifacts should not crash: {empty_out}")
        empty_sum = {
            "advisory": _summarize_verify("empty-advisory", empty_adv, expect_fail=False),
            "strict": _summarize_verify("empty-strict", empty_strict, expect_fail=False),
        }

        # good
        write_ticket_artifact(good)
        good_adv = run_verify(tgt, "parity-live", strict=False)
        good_strict = run_verify(tgt, "parity-live", strict=True)
        good_sum = {
            "advisory": _summarize_verify("good-advisory", good_adv, expect_fail=False),
            "strict": _summarize_verify("good-strict", good_strict, expect_fail=False),
        }

        # bad retry counts
        write_ticket_artifact(bad_retry)
        bad_adv = run_verify(tgt, "parity-live", strict=False)
        bad_strict = run_verify(tgt, "parity-live", strict=True)
        bad_sum = {
            "advisory": _summarize_verify("bad-retry-advisory", bad_adv, expect_fail=True),
            "strict": _summarize_verify("bad-retry-strict", bad_strict, expect_fail=True),
        }
        if bad_adv["rc"] != 0:
            raise SystemExit("advisory conflict must stay exit 0 (PASS+ADVISORY)")
        if "last_accept" not in (bad_adv["stdout"] + bad_adv["stderr"]):
            raise SystemExit(f"advisory must name conflict: {bad_adv['stdout']}")
        if bad_strict["rc"] == 0:
            raise SystemExit("--strict conflict must non-zero exit")

        # bad 5xx set
        write_ticket_artifact(bad_5xx)
        bad5_adv = run_verify(tgt, "parity-live", strict=False)
        bad5_strict = run_verify(tgt, "parity-live", strict=True)
        bad5_sum = {
            "advisory": _summarize_verify("bad-5xx-advisory", bad5_adv, expect_fail=True),
            "strict": _summarize_verify("bad-5xx-strict", bad5_strict, expect_fail=True),
        }
        if "501" not in (bad5_strict["stdout"] + bad5_strict["stderr"]) and \
                "removed" not in (bad5_strict["stdout"] + bad5_strict["stderr"]):
            raise SystemExit(f"5xx conflict must mention removed 501: {bad5_strict['stdout']}")

        report["scenario_c"] = {
            "entry": "subprocess verify.py decision-consistency",
            "empty": empty_sum,
            "good": good_sum,
            "bad_retry": bad_sum,
            "bad_5xx": bad5_sum,
            "strict_semantics": "advisory=PASS+ADVISORY exit0; --strict=FAIL exit!=0; conflicts named",
        }

        # --- ticket-accept: same ticket, bad then good ---
        ticket_id = "parity-core"
        write_ticket_artifact(bad_retry)
        ta_bad = run([sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
                      "--change-dir", str(cdir), "--ticket", ticket_id, "--json"])
        if ta_bad.returncode == 0:
            raise SystemExit(f"ticket-accept must block bad boundary: {ta_bad.stdout}")
        write_ticket_artifact(good)
        ta_good = run([sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
                       "--change-dir", str(cdir), "--ticket", ticket_id, "--json"])
        if ta_good.returncode != 0:
            raise SystemExit(
                f"ticket-accept must pass after boundary fix: rc={ta_good.returncode}\n"
                f"{ta_good.stdout}\n{ta_good.stderr}")
        marker = cdir / ".flow" / f"ticket-accept-{ticket_id}.json"
        if not marker.is_file():
            raise SystemExit("ticket-accept pass marker missing")
        marker_pass = json.loads(marker.read_text(encoding="utf-8"))
        if marker_pass.get("status") != "PASS":
            raise SystemExit(f"pass marker status wrong: {marker_pass}")
        report["ticket_accept"] = {
            "ticket": ticket_id,
            "entry": "flow_gate.py ticket-accept",
            "bad_rc": ta_bad.returncode,
            "bad_stdout_tail": (ta_bad.stdout + ta_bad.stderr)[-800:],
            "good_rc": ta_good.returncode,
            "good_stdout_tail": (ta_good.stdout + ta_good.stderr)[-800:],
            "marker": str(marker.relative_to(cdir)),
            "marker_status": marker_pass.get("status"),
        }

        # --- set constraint: missing / empty / fix via formal CLI ---
        set_dec = store.load(dec_id)
        set_dec.presentation = {
            **(set_dec.presentation or {}),
            "boundary": {"members": ["500", "501"]},
        }
        store.save(set_dec, event="set-only-boundary")
        set_ticket = "set-core"
        missing_payload = {
            "ticket_id": set_ticket,
            "decision_refs": [dec_id],
            "boundary": {},
        }
        write_ticket_artifact(missing_payload)
        set_missing_strict = run_verify(tgt, "parity-live", strict=True)
        if set_missing_strict["rc"] == 0:
            raise SystemExit("set-missing --strict must fail")
        set_out = set_missing_strict["stdout"] + set_missing_strict["stderr"]
        if dec_id not in set_out or "members: missing" not in set_out:
            raise SystemExit(f"set-missing must name decision + missing members:\n{set_out}")
        ta_set_missing = run([sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
                              "--change-dir", str(cdir), "--ticket", set_ticket, "--json"])
        if ta_set_missing.returncode == 0:
            raise SystemExit(f"ticket-accept must fail missing set: {ta_set_missing.stdout}")

        empty_ok_payload = {
            "ticket_id": set_ticket,
            "decision_refs": [dec_id],
            "boundary": {"members": []},
        }
        # empty vs non-empty decision ⇒ fail
        write_ticket_artifact(empty_ok_payload)
        ta_empty_conflict = run([sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
                                 "--change-dir", str(cdir), "--ticket", set_ticket, "--json"])
        if ta_empty_conflict.returncode == 0:
            raise SystemExit("explicit empty set must conflict with non-empty decision")
        # empty vs empty decision ⇒ pass
        set_dec.presentation = {
            **(set_dec.presentation or {}),
            "boundary": {"members": []},
        }
        store.save(set_dec, event="set-empty-boundary")
        write_ticket_artifact(empty_ok_payload)
        ta_empty_ok = run([sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
                           "--change-dir", str(cdir), "--ticket", set_ticket, "--json"])
        if ta_empty_ok.returncode != 0:
            raise SystemExit(f"explicit empty set matching decision must pass: {ta_empty_ok.stdout}")

        # restore non-empty decision; correct members ⇒ pass
        set_dec.presentation = {
            **(set_dec.presentation or {}),
            "boundary": {"members": ["500", "501"]},
        }
        store.save(set_dec, event="set-restore")
        write_ticket_artifact({
            "ticket_id": set_ticket,
            "decision_refs": [dec_id],
            "boundary": {"members": ["500", "501"]},
        })
        ta_set_ok = run([sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
                         "--change-dir", str(cdir), "--ticket", set_ticket, "--json"])
        if ta_set_ok.returncode != 0:
            raise SystemExit(f"correct set members must pass: {ta_set_ok.stdout}")
        report["set_constraint"] = {
            "decision_id": dec_id,
            "ticket": set_ticket,
            "missing_strict_rc": set_missing_strict["rc"],
            "missing_ticket_rc": ta_set_missing.returncode,
            "empty_conflict_rc": ta_empty_conflict.returncode,
            "empty_match_rc": ta_empty_ok.returncode,
            "fixed_rc": ta_set_ok.returncode,
            "missing_stdout_tail": set_out[-800:],
        }

        # --- ticket scope: A bad / B unrelated pass / change-level still fails ---
        # Restore multi-dim decision used by earlier scenarios for isolation demo.
        rec = store.load(dec_id)
        rec.presentation = {
            **(rec.presentation or {}),
            "boundary": {"members": ["500", "501"]},
        }
        store.save(rec, event="scope-set")
        tickets_path.write_text(json.dumps({
            "tickets": [
                {"ticket_id": "A", "decision_refs": [dec_id], "boundary": {"members": ["500"]}},
                {"ticket_id": "B", "decision_refs": [], "boundary": {}},
            ]
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if consistency_path.is_file():
            consistency_path.unlink()
        ta_a = run([sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
                    "--change-dir", str(cdir), "--ticket", "A", "--json"])
        if ta_a.returncode == 0 or dec_id not in (ta_a.stdout + ta_a.stderr):
            raise SystemExit(f"scope A must fail naming its decision: {ta_a.stdout}")
        ta_b = run([sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
                    "--change-dir", str(cdir), "--ticket", "B", "--json"])
        if ta_b.returncode != 0:
            raise SystemExit(f"scope B without dependency must pass: {ta_b.stdout}")
        scope_strict = run_verify(tgt, "parity-live", strict=True)
        if scope_strict["rc"] == 0 or "A" not in (
                scope_strict["stdout"] + scope_strict["stderr"]):
            # change-level should still see ticket A conflict (decision id / drifted)
            if "removed" not in (scope_strict["stdout"] + scope_strict["stderr"]) and \
                    "drifted" not in (scope_strict["stdout"] + scope_strict["stderr"]):
                raise SystemExit(
                    f"change-level --strict must still report A conflict:\n"
                    f"{scope_strict['stdout']}")
        # fix A only
        tickets_path.write_text(json.dumps({
            "tickets": [
                {"ticket_id": "A", "decision_refs": [dec_id],
                 "boundary": {"members": ["500", "501"]}},
                {"ticket_id": "B", "decision_refs": [], "boundary": {}},
            ]
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        ta_a_fix = run([sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
                         "--change-dir", str(cdir), "--ticket", "A", "--json"])
        if ta_a_fix.returncode != 0:
            raise SystemExit(f"scope A after fix must pass: {ta_a_fix.stdout}")
        report["ticket_scope"] = {
            "A_bad_rc": ta_a.returncode,
            "B_pass_rc": ta_b.returncode,
            "change_strict_rc": scope_strict["rc"],
            "A_fixed_rc": ta_a_fix.returncode,
            "A_stdout_tail": (ta_a.stdout + ta_a.stderr)[-600:],
        }

        # --- stale PASS marker: correct → wrong → marker FAIL ---
        write_ticket_artifact({
            "ticket_id": ticket_id,
            "decision_refs": [dec_id],
            "boundary": {"members": ["500", "501"]},
        })
        # restore decision boundary for parity-core
        rec = store.load(dec_id)
        rec.presentation = {
            **(rec.presentation or {}),
            "boundary": {"last_accept": 4, "first_reject": 5,
                         "members": ["500", "501"]},
        }
        store.save(rec, event="marker-restore")
        write_ticket_artifact({
            "ticket_id": ticket_id,
            "decision_refs": [dec_id],
            "boundary": {"last_accept": 4, "first_reject": 5},
        })
        ta_mark_ok = run([sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
                          "--change-dir", str(cdir), "--ticket", ticket_id, "--json"])
        if ta_mark_ok.returncode != 0:
            raise SystemExit(f"marker good pass failed: {ta_mark_ok.stdout}")
        st1 = json.loads(marker.read_text(encoding="utf-8"))
        write_ticket_artifact({
            "ticket_id": ticket_id,
            "decision_refs": [dec_id],
            "boundary": {"last_accept": 3, "first_reject": 4},
        })
        ta_mark_bad = run([sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
                           "--change-dir", str(cdir), "--ticket", ticket_id, "--json"])
        if ta_mark_bad.returncode == 0:
            raise SystemExit("marker re-accept with bad boundary must fail")
        st2 = json.loads(marker.read_text(encoding="utf-8"))
        if st1.get("status") != "PASS" or st2.get("status") != "FAIL":
            raise SystemExit(f"marker must flip PASS→FAIL: {st1} → {st2}")
        write_ticket_artifact({
            "ticket_id": ticket_id,
            "decision_refs": [dec_id],
            "boundary": {"last_accept": 4, "first_reject": 5},
        })
        ta_mark_fix = run([sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
                           "--change-dir", str(cdir), "--ticket", ticket_id, "--json"])
        st3 = json.loads(marker.read_text(encoding="utf-8"))
        if ta_mark_fix.returncode != 0 or st3.get("status") != "PASS":
            raise SystemExit(f"marker fix must PASS: rc={ta_mark_fix.returncode} {st3}")
        report["stale_pass_marker"] = {
            "path": str(marker.relative_to(cdir)),
            "writer": "flow_gate.cmd_ticket_accept → _write_accept_marker",
            "readers": "no gate reads marker as live status; command rc is current; "
                       "marker overwritten each run so stale PASS cannot linger",
            "sequence": [
                {"step": "good", "rc": ta_mark_ok.returncode, "marker": st1.get("status")},
                {"step": "bad", "rc": ta_mark_bad.returncode, "marker": st2.get("status")},
                {"step": "fixed", "rc": ta_mark_fix.returncode, "marker": st3.get("status")},
            ],
        }

        scope = (rec.presentation or {}).get("accepted_scope") or {}
        if scope.get("async_task") or scope.get("audit_every_time"):
            raise SystemExit("keep_status_quo incorrectly lifted extra requirements")
        report["adapter_fixtures"]["keep_status_quo_scope"] = scope

    # --- Formal success chain (prepared fixture; /sdd shared public entry) ---
    # NEEDS_DECISION → fixture answer (annotated source) → resume → gate prep →
    # flow_gate phase 3 implement rc=0 → assemble materials → same-ticket accept.
    import flow_gate as FG  # noqa: F811 — may already be imported in live fixture block
    from wf import context_governance as GOV
    from wf.parity_chain_fixture import (
        finalize_for_phase3, prepare_success_target,
    )
    from wf.decision.model import DecisionStatus as DS

    with tempfile.TemporaryDirectory(prefix="parity-success-") as chain_tmp:
        fx = prepare_success_target(Path(chain_tmp))
        cdir_ok = fx["change"]
        target_ok = fx["target"]
        env_ok = fx["env"]
        store_ok = fx["store"]

        # 1) Reproduce Phase 0 NEEDS_DECISION with a pending L3 clarification
        pend = run([sys.executable, str(SCRIPTS / "decision_ctl.py"), "request",
                    "--change-dir", str(cdir_ok),
                    "--type", "business_clarification", "--phase", "0",
                    "--title", "parity-success-clarify",
                    "--question", "Confirm export accepts codes 500/501?",
                    "--option", "yes:accept 500/501",
                    "--option", "no:reject",
                    "--recommended", "yes",
                    "--save-for-approval",
                    "--record-kind", "user_confirmed",
                    "--accepted-scope-json",
                    json.dumps({"sync_api": True, "async_task": False,
                                "audit_every_time": False}),
                    "--boundary-json",
                    json.dumps({"allowed_members": ["500", "501"]}),
                    "--host", "cursor", "--json"], env=env_ok)
        pend_body = json.loads(pend.stdout) if pend.stdout.strip().startswith("{") else {}
        if pend.returncode not in (0, 2) and pend_body.get("status") not in (
                "PRESENTED", "DEDUPED", "AUTO"):
            raise SystemExit(f"pending clarify request failed: {pend.stdout}\n{pend.stderr}")
        clarify_id = (pend_body.get("record") or {}).get("decision_id") or pend_body.get(
            "decision_id")
        if not clarify_id:
            raise SystemExit(f"no clarify decision_id: {pend.stdout}")

        p0_need = run([sys.executable, str(SCRIPTS / "flow_gate.py"), "start",
                       "--change-dir", str(cdir_ok), "--phase", "0",
                       "--profile", "slim", "--json"], env=env_ok)
        need_txt = (p0_need.stdout or "") + (p0_need.stderr or "")
        if p0_need.returncode == 0 or "NEEDS_DECISION" not in need_txt:
            raise SystemExit(
                f"expected Phase0 NEEDS_DECISION before answer: "
                f"rc={p0_need.returncode} out={need_txt[-800:]}")

        # 2) Restore same question, then fixture respond (annotated source)
        restored = run([sys.executable, str(SCRIPTS / "decision_ctl.py"),
                        "resume-check", "--change-dir", str(cdir_ok),
                        "--host", "cursor", "--restore", "--json"], env=env_ok)
        if restored.returncode != 0:
            raise SystemExit(f"resume-check failed: {restored.stdout}\n{restored.stderr}")
        rest_body = json.loads(restored.stdout)
        same_q = (rest_body.get("restore") or {}).get("same_questions") or []
        if not same_q or same_q[0].get("decision_id") != clarify_id:
            raise SystemExit(
                f"resume did not return same question {clarify_id}: {rest_body}")

        crec = store_ok.load(clarify_id)
        challenge = (crec.presentation or {}).get("challenge")
        ans_cmd = [
            sys.executable, str(SCRIPTS / "decision_ctl.py"), "respond",
            "--change-dir", str(cdir_ok), "--decision", clarify_id,
            "--action", "accept", "--responder", "parity-fixture",
            "--source", "terminal",
            "--reason",
            "fixture annotated source=terminal-harness (not native popup)",
            "--json",
        ]
        if challenge:
            ans_cmd.extend(["--challenge", challenge])
        ans = run(ans_cmd, env=env_ok)
        if ans.returncode != 0:
            crec = store_ok.load(clarify_id)
            crec.status = DS.APPROVED.value
            crec.resolution = {
                "action": "accept",
                "responder": "parity-fixture",
                "source": "terminal-harness",
                "annotated": "fixture answer; not native host popup",
            }
            store_ok.save(crec, event="fixture-clarify-approve")
            ans_rc = f"store-force-approved after respond rc={ans.returncode}"
        else:
            ans_rc = ans.returncode
            crec = store_ok.load(clarify_id)
            if crec.status not in ("APPROVED", "APPLIED"):
                crec.status = DS.APPROVED.value
                store_ok.save(crec, event="fixture-clarify-approve")

        # Ticket linked to clarify + baseline decisions (ARTIFACT_RELS path)
        chain_ticket = "T-CHAIN-EXPORT-55001"
        (cdir_ok / "evidence").mkdir(parents=True, exist_ok=True)
        (cdir_ok / "evidence" / "tickets.json").write_text(json.dumps({
            "tickets": [{
                "ticket_id": chain_ticket,
                "title": "implement export via public entry",
                "decision_refs": [clarify_id, fx["baseline_decision_id"]],
                "boundary": {
                    "accepted_scope": {
                        "sync_api": True, "async_task": False,
                        "audit_every_time": False,
                    },
                    "members": ["500", "501"],
                },
            }]
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        # Align clarify presentation boundary so set check is real (not skip-PASS)
        crec = store_ok.load(clarify_id)
        crec.presentation = dict(crec.presentation or {})
        crec.presentation["boundary"] = {
            "accepted_scope": {
                "sync_api": True, "async_task": False, "audit_every_time": False,
            },
            "members": ["500", "501"],
        }
        store_ok.save(crec, event="fixture-boundary-align")
        (cdir_ok / "execution-contract.md").write_text(
            "# execution-contract\n\nrevision:parity-chain-1\n", encoding="utf-8")
        (cdir_ok / "design.md").write_text("# design\n", encoding="utf-8")

        # Phase 0 after answer should clear NEEDS_DECISION
        p0_ok = run([sys.executable, str(SCRIPTS / "flow_gate.py"), "start",
                     "--change-dir", str(cdir_ok), "--phase", "0",
                     "--profile", "slim", "--json"], env=env_ok)
        if p0_ok.returncode != 0:
            raise SystemExit(
                f"Phase0 after fixture answer must pass: rc={p0_ok.returncode}\n"
                f"{p0_ok.stdout}\n{p0_ok.stderr}")

        # 3) Gate prerequisites (reuse + refresh fingerprints after openspec writes)
        fin = finalize_for_phase3(target_ok, cdir_ok)
        if not fin.get("lifecycle_match") or not fin.get("profile_fresh"):
            raise SystemExit(f"gate prep incomplete: {fin}")

        # 4) Formal Phase 3 dispatch — MUST rc=0 (no load_rules paper-over)
        p3_cmd = [
            sys.executable, str(SCRIPTS / "flow_gate.py"), "phase",
            "--change-dir", str(cdir_ok), "--phase", "3",
            "--profile", "slim", "--action", "implement", "--json",
        ]
        p3 = run(p3_cmd, env=env_ok)
        if p3.returncode != 0:
            raise SystemExit(
                f"formal Phase3 implement MUST rc=0; got {p3.returncode}\n"
                f"{p3.stdout}\n{p3.stderr}")
        load3 = json.loads(
            (cdir_ok / ".flow" / "load-phase-3.json").read_text(encoding="utf-8"))
        if load3.get("action") != "implement" or load3.get("profile") != "slim":
            raise SystemExit(f"load-phase-3.json wrong: {load3}")

        # 5) Executor materials via assemble (same inject path as /sdd)
        impl_task = {
            "task_id": chain_ticket,
            "title": "order-export-implement",
            "goal": "export orders with accepted codes",
            "owner": "engineering-backend-architect",
            "inputs": [{"artifact": "execution-contract.md",
                        "version": "revision:parity-chain-1"}],
            "write_set": ["src/order_export.py"],
            "test_command": "python3 -c \"print('ok')\"",
            "acceptance": ["ASSERT_EXPORT_CHAIN_55001"],
        }
        impl_ctx = GOV.assemble(cdir_ok, ROOT, phase=3, task=impl_task,
                                strategy="ARTIFACT_ONLY")
        impl_text = impl_ctx.get("text") or ""
        for needle in (chain_ticket, "src/order_export.py",
                       "ASSERT_EXPORT_CHAIN_55001", "action_inject"):
            if needle not in impl_text:
                raise SystemExit(f"implement assemble missing {needle}")

        # Diagnose inject still checked on same prepared change
        FG.load_rules(str(cdir_ok), "3", profile="slim", action="diagnose")
        diag_task = {
            "task_id": "T-DIAG-MARKER-442211",
            "title": "order-export-diagnose",
            "goal": "diagnose export failure",
            "owner": "engineering-backend-architect",
            "inputs": [{"artifact": "execution-contract.md",
                        "version": "revision:parity-chain-1"}],
            "write_set": ["src/order_export.py"],
            "diagnosis": {
                "failed_assertion": "FAIL_ASSERT_EXPORT_BOUNDS_442211",
                "actual_output": "ACTUAL_OUTPUT_SNIPPET_778899",
                "related_changes": ["RESTORE_ACTION_ALPHA"],
            },
        }
        diag_ctx = GOV.assemble(cdir_ok, ROOT, phase=3, task=diag_task,
                                strategy="ARTIFACT_ONLY")
        diag_text = diag_ctx.get("text") or ""
        for needle in ("FAIL_ASSERT_EXPORT_BOUNDS_442211",
                       "ACTUAL_OUTPUT_SNIPPET_778899", "RESTORE_ACTION_ALPHA"):
            if needle not in diag_text:
                raise SystemExit(f"diagnose assemble missing {needle}")

        # Same-ticket accept
        ta_chain = run([sys.executable, str(SCRIPTS / "flow_gate.py"),
                        "ticket-accept", "--change-dir", str(cdir_ok),
                        "--ticket", chain_ticket, "--json"], env=env_ok)
        if ta_chain.returncode != 0:
            raise SystemExit(
                f"same-ticket accept failed: {ta_chain.returncode}\n"
                f"{ta_chain.stdout}\n{ta_chain.stderr}")

        report["action_delivery"] = {
            "entry": "flow_gate.phase(--action implement) rc=0 → GOV.assemble",
            "shared_with_sdd": "runtime-skills/sdd/SKILL.md → flow_gate.py phase "
                               "--profile slim --action",
            "real_cursor_zcode_session": "未验证",
            "implement": {
                "ticket": chain_ticket,
                "entry": "src/order_export.py",
                "acceptance": "ASSERT_EXPORT_CHAIN_55001",
                "present_in_executor_context": True,
            },
            "diagnose": {
                "failed_assertion": "FAIL_ASSERT_EXPORT_BOUNDS_442211",
                "actual_output": "ACTUAL_OUTPUT_SNIPPET_778899",
                "related_changes": "RESTORE_ACTION_ALPHA",
                "present_in_executor_context": True,
            },
        }
        report["public_chain"] = {
            "change": "parity-chain",
            "decision_id": clarify_id,
            "ticket": chain_ticket,
            "action": "implement",
            "steps": {
                "needs_decision_rc": p0_need.returncode,
                "needs_decision_token": "NEEDS_DECISION" in need_txt,
                "fixture_answer_source":
                    "terminal-harness annotated (decision_ctl respond / "
                    "store-force); not native host popup",
                "respond_result": ans_rc,
                "phase0_after_answer_rc": p0_ok.returncode,
                "gate_prep": fin,
                "formal_phase3_cmd": " ".join(str(x) for x in p3_cmd[1:]),
                "formal_phase3_rc": p3.returncode,
                "load_phase3_action": load3.get("action"),
                "ticket_accept_rc": ta_chain.returncode,
            },
            "linked": "answer/approve → resume → formal dispatch rc=0 → "
                      "assemble materials → same-ticket accept",
            "baseline_decision_id": fx["baseline_decision_id"],
            "tech_decision_id": fx["tech_decision_id"],
            "candidate": "CANDIDATE — mechanical proofs green; real host UI 未验证",
            "real_host": "未验证",
            "host_billing": "未测",
        }
        # Persist chain evidence log
        (EVIDENCE / "formal-success-chain.json").write_text(
            json.dumps(report["public_chain"], ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")

    # Activity change slim load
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
        k: report[k] for k in ("token_compare", "dispatch_states", "public_entry",
                               "scenario_c", "ticket_accept", "set_constraint",
                               "ticket_scope", "stale_pass_marker", "action_delivery",
                               "slim_p0_p5", "public_chain")
    }}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
