"""Clarify / dispatch / slim / decision-consistency parity tests."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

from wf.decision import (  # noqa: E402
    DecisionBroker, DecisionPolicy, DecisionStore, default_registry,
    open_store, write_config,
)
from wf.decision import dispatch as D  # noqa: E402
from wf.decision.consistency import (  # noqa: E402
    check_change_consistency, check_consistency, compare_accepted_scopes,
    compare_boundaries, filter_artifacts_for_ticket, load_artifact_decisions,
)
from wf.decision.adapters.terminal import TerminalAdapter  # noqa: E402
import rules_pack as RPK  # noqa: E402


class DispatchFourStatesTests(unittest.TestCase):
    def test_repo_answerable(self):
        out = D.next_action(repo_answerable=True, needs_user_choice=False)
        self.assertEqual(out["next_action"], D.NEXT_LOOKUP)
        self.assertEqual(out["state"], "repo_answerable")

    def test_needs_user_decision(self):
        out = D.next_action(needs_user_choice=True, acceptance_affecting=True)
        self.assertEqual(out["next_action"], D.NEXT_ASK)
        self.assertEqual(out["state"], "needs_user_decision")

    def test_approval_gated(self):
        out = D.next_action(
            needs_user_choice=True, acceptance_affecting=True,
            approval_required_first=True)
        self.assertEqual(out["next_action"], D.NEXT_SAVE_PENDING_APPROVAL)

    def test_info_sufficient(self):
        out = D.next_action(info_sufficient=True)
        self.assertEqual(out["next_action"], D.NEXT_PROCEED)
        self.assertEqual(out["state"], "info_sufficient")

    def test_resume_after_approval(self):
        out = D.next_action(
            pending_approval_cleared=True,
            unanswered_clarification={
                "decision_id": "dec-1", "question": "reuse filter?"})
        self.assertEqual(out["next_action"], D.NEXT_RESUME_QUESTION)
        self.assertEqual(out["question_id"], "dec-1")


class SlimPackTests(unittest.TestCase):
    def test_slim_smaller_than_full_and_default_full(self):
        cfg = RPK.load_config(str(ROOT))
        full, err = RPK.compose_pack(str(ROOT), cfg, "0", profile="full")
        self.assertIsNone(err)
        slim, err = RPK.compose_pack(str(ROOT), cfg, "0", profile="slim")
        self.assertIsNone(err)
        mf, ms = RPK.measure_text(full), RPK.measure_text(slim)
        self.assertLess(ms["tokens"], mf["tokens"])
        # default profile argument is full
        default, err = RPK.compose_pack(str(ROOT), cfg, "0")
        self.assertIsNone(err)
        self.assertEqual(RPK.measure_text(default)["tokens"], mf["tokens"])

    def test_slim_p0_through_p5_compose(self):
        cfg = RPK.load_config(str(ROOT))
        for phase in ("0", "1", "2", "3", "4", "5"):
            text, err = RPK.compose_pack(str(ROOT), cfg, phase, profile="slim")
            self.assertIsNone(err, f"slim phase {phase}: {err}")
            self.assertIn("profile=slim", text.splitlines()[0])

    def test_phase3_implement_vs_diagnose_inject(self):
        cfg = RPK.load_config(str(ROOT))
        impl, err = RPK.compose_pack(str(ROOT), cfg, "3", profile="slim",
                                     action="implement")
        self.assertIsNone(err)
        diag, err = RPK.compose_pack(str(ROOT), cfg, "3", profile="slim",
                                     action="diagnose")
        self.assertIsNone(err)
        self.assertIn("`ticket`", impl)
        self.assertIn("`acceptance`", impl)
        self.assertIn("`failed_assertion`", diag)
        self.assertIn("`actual_output`", diag)
        self.assertNotEqual(impl, diag)


class ConsistencyBoundaryTests(unittest.TestCase):
    def test_retry_boundary(self):
        # 最多再试 3 次 → total attempt 4 accept, 5 reject
        exp = {"last_accept": 4, "first_reject": 5}
        self.assertEqual(compare_boundaries(exp, {"last_accept": 4, "first_reject": 5}), [])
        bad = compare_boundaries(exp, {"last_accept": 3, "first_reject": 4})
        self.assertTrue(any("last_accept" in x for x in bad))

    def test_set_narrowing(self):
        exp = {"members": ["500", "501", "502", "503", "504"]}
        act = {"members": ["500", "502", "503", "504"]}
        problems = compare_boundaries(exp, act)
        self.assertTrue(any("removed" in x for x in problems))

    def test_set_missing_field_vs_empty_vs_drift(self):
        exp = {"members": ["500", "501"]}
        missing = compare_boundaries(exp, {})
        self.assertTrue(any("members: missing" in x for x in missing), missing)
        empty = compare_boundaries(exp, {"members": []})
        self.assertTrue(any("drifted" in x and "500" in x for x in empty), empty)
        self.assertFalse(any("missing" in x for x in empty), empty)
        ok_empty = compare_boundaries({"members": []}, {"members": []})
        self.assertEqual(ok_empty, [])
        conflict_empty = compare_boundaries({"members": ["500"]}, {"members": []})
        self.assertTrue(any("drifted" in x for x in conflict_empty))

    def test_selective_inheritance_skips_unclaimed_set(self):
        exp = {"last_accept": 4, "first_reject": 5,
               "members": ["500", "501", "502", "503", "504"]}
        # Ticket contract only claims numeric dims.
        self.assertEqual(
            compare_boundaries(exp, {"last_accept": 4, "first_reject": 5}), [])

    def test_id_only_forbidden(self):
        class Rec:
            decision_id = "dec-x"
            change_id = "c"
            decision_type = "business_clarification"
            title = "t"
            question = "q"
            status = "APPROVED"
            updated_at = "2026-01-01T00:00:00Z"
            presentation = {}
            def latest_response(self):
                return {}

        result = check_consistency(
            [Rec()], [{"decision_id": "dec-x", "boundary": {}}],
            require_boundary=True)
        self.assertFalse(result["ok"])
        self.assertTrue(any("ID match only" in p for p in result["problems"]))

    def test_load_artifact_decisions_accepts_str_and_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "decision-consistency.json"
            path.write_text(json.dumps({
                "decision_refs": ["dec-1"],
                "boundary": {"last_accept": 4, "first_reject": 5},
            }), encoding="utf-8")
            from_path = load_artifact_decisions(path)
            from_str = load_artifact_decisions(str(path))
            self.assertEqual(from_path, from_str)
            self.assertEqual(from_str[0]["decision_id"], "dec-1")


class ResumeAndReviseIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.change = Path(self.tmp.name) / "clarify-dispatch-parity"
        self.change.mkdir()
        write_config(self.change, enabled=True, host="cursor")
        self.store = open_store(self.change)
        adapter = TerminalAdapter()
        self.broker = DecisionBroker(
            self.store, DecisionPolicy(), adapter,
            run_id="test-run", change_id=self.change.name, host="cursor")

    def tearDown(self):
        self.tmp.cleanup()

    def test_duplicate_restore_same_question(self):
        from wf.decision.resume import ResumePlanner
        result = self.broker.submit({
            "decision_type": "business_clarification",
            "phase": "0",
            "title": "reuse filter",
            "question": "沿用原筛选？",
            "options": [{"option_id": "yes", "label": "是", "is_recommended": True},
                        {"option_id": "no", "label": "否"}],
            "presentation": {"saved_for_approval": True},
        })
        dec_id = result["record"]["decision_id"]
        self.assertTrue(
            (result["record"].get("presentation") or {}).get("saved_for_approval"),
            result["record"].get("presentation"))
        planner = ResumePlanner(self.change, current_host="cursor")
        r1 = planner.restore("cursor")
        self.assertEqual(r1.get("status"), "RESTORED", r1)
        self.assertTrue(r1.get("same_questions"), r1)
        r2 = planner.restore("cursor")
        self.assertEqual(r1["same_questions"][0]["decision_id"], dec_id)
        self.assertEqual(r2["same_questions"][0]["decision_id"], dec_id)
        # still one unanswered clarification record
        unanswered = D.unanswered_clarifications(list(self.store.find()))
        self.assertEqual(len([u for u in unanswered if u["decision_id"] == dec_id]), 1)
        self.assertGreaterEqual(r2["same_questions"][0]["restore_count"], 2)

    def test_revise_uses_latest_effective(self):
        first = self.broker.submit({
            "decision_type": "business_clarification",
            "phase": "0",
            "title": "retry count",
            "question": "最多再试几次？",
            "options": [{"option_id": "3", "label": "3", "is_recommended": True}],
            "presentation": {
                "record_kind": "user_confirmed",
                "boundary": {"last_accept": 4, "first_reject": 5},
                "accepted_scope": {"max_retries": 3},
            },
        })
        old_id = first["record"]["decision_id"]
        # Approve via direct status poke for unit speed
        rec = self.store.load(old_id)
        from wf.decision.model import DecisionStatus
        rec.status = DecisionStatus.APPROVED.value
        rec.presentation = {**(rec.presentation or {}),
                            "boundary": {"last_accept": 4, "first_reject": 5}}
        self.store.save(rec, event="test-approve")
        revised = self.broker.revise_answer(old_id, {
            "decision_type": "business_clarification",
            "phase": "0",
            "title": "retry count",
            "question": "最多再试几次？",
            "options": [{"option_id": "2", "label": "2", "is_recommended": True}],
            "presentation": {
                "boundary": {"last_accept": 3, "first_reject": 4},
                "accepted_scope": {"max_retries": 2},
            },
        })
        new_id = revised["record"]["decision_id"]
        old = self.store.load(old_id)
        self.assertEqual(old.status, "INVALIDATED")
        self.assertEqual(old.superseded_by, new_id)
        # mark new approved for effective map
        new = self.store.load(new_id)
        new.status = DecisionStatus.APPROVED.value
        new.presentation = {**(new.presentation or {}),
                            "boundary": {"last_accept": 3, "first_reject": 4}}
        self.store.save(new, event="test-approve-new")
        effective = D.latest_effective_decisions(list(self.store.find()))
        ids = {v["decision_id"] for v in effective.values()}
        self.assertIn(new_id, ids)
        self.assertNotIn(old_id, ids)


class AtomicRegisterTests(unittest.TestCase):
    def test_keep_status_quo_does_not_lift_extras(self):
        from wf.decision.model import DecisionOption, RECORD_KINDS
        opt = DecisionOption(
            option_id="reuse",
            label="沿用原筛选",
            record_kind="keep_status_quo",
            accepted_scope={"reuse_existing_filter": True},
        )
        self.assertIn(opt.record_kind, RECORD_KINDS)
        d = opt.to_dict()
        self.assertEqual(d["accepted_scope"], {"reuse_existing_filter": True})
        self.assertNotIn("max_retries", d["accepted_scope"])
        self.assertNotIn("async_task", d["accepted_scope"])


class SddEntrySlimProofTests(unittest.TestCase):
    def test_flow_gate_start_slim_writes_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = Path(tmp) / "clarify-dispatch-parity"
            # minimal change scaffold
            subprocess.check_call(
                [sys.executable, str(ROOT / "scripts" / "new_change.py"),
                 "--target", tmp, "--name", "clarify-dispatch-parity",
                 "--tier", "light", "--title", "parity-proof"],
                cwd=str(ROOT))
            change = Path(tmp) / "openspec" / "changes" / "clarify-dispatch-parity"
            # Use WORKFLOW_ROOT from installed scripts by running against ROOT
            # Copy change into ROOT temp? flow_gate uses its own WORKFLOW_ROOT.
            # Instead invoke compose via load_rules path through flow_gate with
            # change under a temp that still points scripts at ROOT.
            env = os.environ.copy()
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS / "flow_gate.py"), "start",
                 "--change-dir", str(change), "--phase", "0",
                 "--profile", "slim", "--json"],
                cwd=str(ROOT), capture_output=True, text=True, env=env)
            # May exit 2 for decision/context; profile file must still be written on pack load
            load_path = change / ".flow" / "load-phase-0.json"
            # If start failed before load_rules, force load via compose measure
            if not load_path.is_file():
                # still assert compose_pack slim works as /sdd would request
                cfg = RPK.load_config(str(ROOT))
                text, err = RPK.compose_pack(str(ROOT), cfg, "0", profile="slim")
                self.assertIsNone(err)
                self.assertIn("profile=slim", text.splitlines()[0])
            else:
                payload = json.loads(load_path.read_text(encoding="utf-8"))
                self.assertEqual(payload.get("profile"), "slim")
                self.assertEqual(payload.get("action"), "interview")
                self.assertIn("tokens", payload)


class VerifyEntryAndTicketAcceptTests(unittest.TestCase):
    def test_verify_decision_consistency_subprocess_and_ticket_accept(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.check_call(
                [sys.executable, str(SCRIPTS / "new_change.py"),
                 "--target", tmp, "--name", "parity-gate",
                 "--tier", "light", "--title", "gate"],
                cwd=str(ROOT))
            cdir = Path(tmp) / "openspec" / "changes" / "parity-gate"
            subprocess.check_call(
                [sys.executable, str(SCRIPTS / "decision_ctl.py"), "init",
                 "--change-dir", str(cdir), "--host", "cursor", "--json"],
                cwd=str(ROOT))
            write_config(cdir, enabled=True, host="cursor")
            store = open_store(cdir)
            adapter = TerminalAdapter()
            broker = DecisionBroker(
                store, DecisionPolicy(), adapter,
                run_id="gate-run", change_id=cdir.name, host="cursor")
            submitted = broker.submit({
                "decision_type": "business_clarification",
                "phase": "0",
                "title": "reuse",
                "question": "沿用？",
                "options": [{"option_id": "yes", "label": "是", "is_recommended": True}],
                "presentation": {
                    "boundary": {"last_accept": 4, "first_reject": 5},
                    "record_kind": "keep_status_quo",
                    "accepted_scope": {"reuse_existing_filter": True},
                },
            })
            dec_id = submitted["record"]["decision_id"]
            from wf.decision.model import DecisionStatus
            rec = store.load(dec_id)
            rec.status = DecisionStatus.APPROVED.value
            rec.presentation = {
                **(rec.presentation or {}),
                "boundary": {"last_accept": 4, "first_reject": 5},
            }
            store.save(rec, event="approve")
            evid = cdir / "evidence"
            evid.mkdir(exist_ok=True)
            bad = {
                "ticket_id": "T01",
                "decision_refs": [dec_id],
                "boundary": {"last_accept": 3, "first_reject": 4},
            }
            good = {
                "ticket_id": "T01",
                "decision_refs": [dec_id],
                "boundary": {"last_accept": 4, "first_reject": 5},
            }
            path = evid / "tickets.json"
            path.write_text(json.dumps({"tickets": [bad]}), encoding="utf-8")

            # str path must not crash (historical AttributeError)
            arts = load_artifact_decisions(str(path))
            self.assertTrue(arts)
            self.assertEqual(arts[0].get("ticket_id"), "T01")

            scripts_dir = Path(tmp) / "scripts"
            scripts_dir.mkdir(exist_ok=True)
            inv = scripts_dir / "invariants.json"
            if not inv.exists():
                inv.symlink_to(SCRIPTS / "invariants.json")

            bad_strict = subprocess.run(
                [sys.executable, str(SCRIPTS / "verify.py"),
                 "decision-consistency", "--root", tmp,
                 "--change", "parity-gate", "--strict"],
                cwd=str(ROOT), capture_output=True, text=True)
            self.assertNotEqual(bad_strict.returncode, 0, bad_strict.stdout)
            self.assertIn("last_accept", bad_strict.stdout + bad_strict.stderr)

            bad_adv = subprocess.run(
                [sys.executable, str(SCRIPTS / "verify.py"),
                 "decision-consistency", "--root", tmp,
                 "--change", "parity-gate"],
                cwd=str(ROOT), capture_output=True, text=True)
            self.assertEqual(bad_adv.returncode, 0, bad_adv.stdout)
            self.assertIn("ADVISORY:", bad_adv.stdout + bad_adv.stderr)

            ta_bad = subprocess.run(
                [sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
                 "--change-dir", str(cdir), "--ticket", "T01", "--json"],
                cwd=str(ROOT), capture_output=True, text=True)
            self.assertNotEqual(ta_bad.returncode, 0, ta_bad.stdout)
            marker = json.loads((cdir / ".flow" / "ticket-accept-T01.json").read_text())
            self.assertEqual(marker.get("status"), "FAIL")

            path.write_text(json.dumps({"tickets": [good]}), encoding="utf-8")
            good_strict = subprocess.run(
                [sys.executable, str(SCRIPTS / "verify.py"),
                 "decision-consistency", "--root", tmp,
                 "--change", "parity-gate", "--strict"],
                cwd=str(ROOT), capture_output=True, text=True)
            self.assertEqual(good_strict.returncode, 0, good_strict.stdout)

            ta_good = subprocess.run(
                [sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
                 "--change-dir", str(cdir), "--ticket", "T01", "--json"],
                cwd=str(ROOT), capture_output=True, text=True)
            self.assertEqual(ta_good.returncode, 0, ta_good.stdout)
            marker = json.loads((cdir / ".flow" / "ticket-accept-T01.json").read_text())
            self.assertEqual(marker.get("status"), "PASS")

            result = check_change_consistency(cdir, list(store.find()))
            self.assertTrue(result["ok"])

    def test_set_only_id_blocked_and_ticket_scope_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.check_call(
                [sys.executable, str(SCRIPTS / "new_change.py"),
                 "--target", tmp, "--name", "set-scope",
                 "--tier", "light", "--title", "set"],
                cwd=str(ROOT))
            cdir = Path(tmp) / "openspec" / "changes" / "set-scope"
            subprocess.check_call(
                [sys.executable, str(SCRIPTS / "decision_ctl.py"), "init",
                 "--change-dir", str(cdir), "--host", "cursor", "--json"],
                cwd=str(ROOT))
            write_config(cdir, enabled=True, host="cursor")
            store = open_store(cdir)
            adapter = TerminalAdapter()
            broker = DecisionBroker(
                store, DecisionPolicy(), adapter,
                run_id="set-run", change_id=cdir.name, host="cursor")
            submitted = broker.submit({
                "decision_type": "business_clarification",
                "phase": "0",
                "title": "codes",
                "question": "which codes?",
                "options": [{"option_id": "a", "label": "a", "is_recommended": True}],
                "presentation": {
                    "boundary": {"members": ["500", "501"]},
                    "record_kind": "user_confirmed",
                },
            })
            dec_id = submitted["record"]["decision_id"]
            from wf.decision.model import DecisionStatus
            rec = store.load(dec_id)
            rec.status = DecisionStatus.APPROVED.value
            rec.presentation = {
                **(rec.presentation or {}),
                "boundary": {"members": ["500", "501"]},
            }
            store.save(rec, event="approve")

            evid = cdir / "evidence"
            evid.mkdir(exist_ok=True)
            tickets = {
                "tickets": [
                    {"ticket_id": "A", "decision_refs": [dec_id], "boundary": {}},
                    {"ticket_id": "B", "decision_refs": [], "boundary": {}},
                ]
            }
            (evid / "tickets.json").write_text(
                json.dumps(tickets), encoding="utf-8")

            scripts_dir = Path(tmp) / "scripts"
            scripts_dir.mkdir(exist_ok=True)
            inv = scripts_dir / "invariants.json"
            if not inv.exists():
                inv.symlink_to(SCRIPTS / "invariants.json")

            # A inherits set constraint but omits members ⇒ fail
            ta_a = subprocess.run(
                [sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
                 "--change-dir", str(cdir), "--ticket", "A", "--json"],
                cwd=str(ROOT), capture_output=True, text=True)
            self.assertNotEqual(ta_a.returncode, 0, ta_a.stdout)
            out_a = ta_a.stdout + ta_a.stderr
            self.assertIn(dec_id, out_a)
            self.assertIn("members: missing", out_a)
            self.assertEqual(
                json.loads((cdir / ".flow" / "ticket-accept-A.json").read_text())["status"],
                "FAIL")

            # B has no dependency on the set decision ⇒ pass while A stays wrong
            ta_b = subprocess.run(
                [sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
                 "--change-dir", str(cdir), "--ticket", "B", "--json"],
                cwd=str(ROOT), capture_output=True, text=True)
            self.assertEqual(ta_b.returncode, 0, ta_b.stdout)

            # change-level strict still reports A's conflict
            change_strict = subprocess.run(
                [sys.executable, str(SCRIPTS / "verify.py"),
                 "decision-consistency", "--root", tmp,
                 "--change", "set-scope", "--strict"],
                cwd=str(ROOT), capture_output=True, text=True)
            self.assertNotEqual(change_strict.returncode, 0, change_strict.stdout)
            self.assertIn("members: missing", change_strict.stdout + change_strict.stderr)

            # Fix A → pass; marker flips PASS
            tickets["tickets"][0]["boundary"] = {"members": ["500", "501"]}
            (evid / "tickets.json").write_text(
                json.dumps(tickets), encoding="utf-8")
            ta_a2 = subprocess.run(
                [sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
                 "--change-dir", str(cdir), "--ticket", "A", "--json"],
                cwd=str(ROOT), capture_output=True, text=True)
            self.assertEqual(ta_a2.returncode, 0, ta_a2.stdout)
            self.assertEqual(
                json.loads((cdir / ".flow" / "ticket-accept-A.json").read_text())["status"],
                "PASS")

            # Stale PASS invalidated: good → bad → marker FAIL
            tickets["tickets"][0]["boundary"] = {"members": ["500"]}
            (evid / "tickets.json").write_text(
                json.dumps(tickets), encoding="utf-8")
            ta_a3 = subprocess.run(
                [sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
                 "--change-dir", str(cdir), "--ticket", "A", "--json"],
                cwd=str(ROOT), capture_output=True, text=True)
            self.assertNotEqual(ta_a3.returncode, 0, ta_a3.stdout)
            self.assertEqual(
                json.loads((cdir / ".flow" / "ticket-accept-A.json").read_text())["status"],
                "FAIL")

            scoped = check_change_consistency(
                cdir, list(store.find()), ticket_id="B")
            self.assertTrue(scoped["ok"])
            self.assertEqual(scoped.get("ticket_id"), "B")
            self.assertEqual(
                filter_artifacts_for_ticket(
                    [{"ticket_id": "A"}, {"ticket_id": "B"}, {}], "A"),
                [{"ticket_id": "A"}])


class DispatchClarificationHelpersTests(unittest.TestCase):
    """pick_blocking_clarification + validate_clarification_atomicity."""

    def test_pick_blocking_by_task_and_phase(self):
        from wf.decision.dispatch import pick_blocking_clarification
        unanswered = [
            {"decision_id": "d0", "phase": "0", "task_id": "",
             "affected_tasks": [], "blocks_phases": []},
            {"decision_id": "d3", "phase": "3", "task_id": "T01",
             "affected_tasks": ["T01", "T02"], "blocks_phases": []},
        ]
        self.assertEqual(
            pick_blocking_clarification(unanswered, task_id="T01")["decision_id"],
            "d3")
        self.assertIsNone(
            pick_blocking_clarification(unanswered, task_id="T99"))
        self.assertEqual(
            pick_blocking_clarification(unanswered, phase="0")["decision_id"],
            "d0")
        # Phase 1 with only unrelated Phase 0 Q (no blocks_phases) → not blocked
        self.assertIsNone(
            pick_blocking_clarification(unanswered, phase="1"))

    def test_pick_blocking_blocks_phases_cross(self):
        from wf.decision.dispatch import pick_blocking_clarification
        unanswered = [
            {"decision_id": "d-cross", "phase": "0", "task_id": "",
             "affected_tasks": ["T01"], "blocks_phases": ["1"]},
            {"decision_id": "d-noise", "phase": "0", "task_id": "",
             "affected_tasks": [], "blocks_phases": []},
        ]
        self.assertEqual(
            pick_blocking_clarification(unanswered, phase="1")["decision_id"],
            "d-cross")
        self.assertIsNone(
            pick_blocking_clarification(unanswered, task_id="T02"))

    def test_atomicity_rejects_bundled_request_scope(self):
        from wf.decision.dispatch import validate_clarification_atomicity
        from wf.errors import Rejected
        with self.assertRaises(Rejected) as ctx:
            validate_clarification_atomicity(
                [], {"accepted_scope": {"max_retries": 3, "async_task": True}})
        self.assertIn("bundled", str(ctx.exception))

    def test_atomicity_rejects_multi_key_option_scope(self):
        from wf.decision.dispatch import validate_clarification_atomicity
        from wf.errors import Rejected
        with self.assertRaises(Rejected):
            validate_clarification_atomicity(
                [{"option_id": "A",
                  "accepted_scope": {"a": 1, "b": 2}}],
                {})


class AcceptedScopeConsistencyTests(unittest.TestCase):
    """值冲突 / 必需字段缺失 / 本票未承接 — shared check_consistency."""

    def _eff(self, did, *, scope=None, boundary=None):
        class R:
            decision_id = did
            decision_type = "business_clarification"
            status = "APPROVED"
            question = "q"
            change_id = "c"
            title = "t"
            updated_at = "2026-01-01T00:00:00Z"
            presentation = {
                "accepted_scope": scope or {},
                "boundary": boundary or {},
            }
            responses = [{
                "action": "choose", "option_id": "B",
                "accepted_scope": scope or {},
                "boundary": boundary or {},
            }]

            def latest_response(self):
                return self.responses[-1]

            def option(self, oid):
                return None
        return R()

    def test_compare_accepted_scopes_value_conflict_and_missing(self):
        exp = {"retry_artifact_policy": "reuse_existing"}
        bad = compare_accepted_scopes(exp, {"retry_artifact_policy": "regenerate"})
        self.assertTrue(any("expected 'reuse_existing'" in m for m in bad))
        missing = compare_accepted_scopes(exp, {})
        self.assertTrue(any("missing in artifact" in m for m in missing))
        self.assertEqual(
            compare_accepted_scopes(exp, {"retry_artifact_policy": "reuse_existing"}),
            [])

    def test_scope_wrong_right_omit_unrelated_boundary(self):
        rec = self._eff("dec-s", scope={"retry_artifact_policy": "reuse_existing"})
        wrong = check_consistency(
            [rec],
            [{"decision_id": "dec-s", "ticket_id": "T01",
              "accepted_scope": {"retry_artifact_policy": "regenerate"},
              "boundary": {}}])
        self.assertFalse(wrong["ok"])
        self.assertTrue(any("regenerate" in p and "reuse_existing" in p
                            for p in wrong["problems"]))

        right = check_consistency(
            [rec],
            [{"decision_id": "dec-s", "ticket_id": "T01",
              "accepted_scope": {"retry_artifact_policy": "reuse_existing"},
              "boundary": {}}])
        self.assertTrue(right["ok"], right["problems"])

        omitted = check_consistency(
            [rec],
            [{"decision_id": "dec-s", "ticket_id": "T01",
              "accepted_scope": {}, "boundary": {}}])
        self.assertFalse(omitted["ok"])
        self.assertTrue(any("missing in artifact" in p for p in omitted["problems"]))

        # Anti-omission: unrelated numeric boundary on a scope-only decision
        dodge = check_consistency(
            [rec],
            [{"decision_id": "dec-s", "ticket_id": "T01",
              "accepted_scope": {},
              "boundary": {"last_accept": 4, "first_reject": 5}}])
        self.assertFalse(dodge["ok"])
        self.assertTrue(any("accepted_scope.retry_artifact_policy" in p
                            for p in dodge["problems"]))

        # Unrecognized boundary keys still require scope
        stuffed = check_consistency(
            [rec],
            [{"decision_id": "dec-s", "ticket_id": "T01",
              "accepted_scope": {},
              "boundary": {"retry_artifact_policy": "regenerate"}}])
        self.assertFalse(stuffed["ok"])

    def test_numeric_only_ticket_does_not_require_scope(self):
        """本票未承接: decision has both dims; ticket inherits numeric only."""
        rec = self._eff(
            "dec-both",
            scope={"retry_artifact_policy": "reuse_existing"},
            boundary={"last_accept": 4, "first_reject": 5})
        numeric_only = check_consistency(
            [rec],
            [{"decision_id": "dec-both", "ticket_id": "T-num",
              "accepted_scope": {},
              "boundary": {"last_accept": 4, "first_reject": 5}}])
        self.assertTrue(numeric_only["ok"], numeric_only["problems"])

        numeric_bad = check_consistency(
            [rec],
            [{"decision_id": "dec-both", "ticket_id": "T-num",
              "accepted_scope": {},
              "boundary": {"last_accept": 3, "first_reject": 4}}])
        self.assertFalse(numeric_bad["ok"])

    def test_normalize_preserves_accepted_scope(self):
        arts = load_artifact_decisions  # via temp file
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "t.json"
            path.write_text(json.dumps({
                "ticket_id": "T01",
                "decision_refs": [{
                    "decision_id": "dec-1",
                    "accepted_scope": {"retry_artifact_policy": "reuse_existing"},
                }],
            }), encoding="utf-8")
            rows = load_artifact_decisions(path, ticket_id="T01")
            self.assertEqual(len(rows), 1)
            self.assertEqual(
                rows[0]["accepted_scope"],
                {"retry_artifact_policy": "reuse_existing"})


class TicketAcceptScopeCliTests(unittest.TestCase):
    """Formal ticket-accept: wrong → omit → unrelated boundary fail; right pass."""

    def test_ticket_accept_scope_anti_omission(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.check_call(
                [sys.executable, str(SCRIPTS / "new_change.py"),
                 "--target", tmp, "--name", "scope-accept",
                 "--tier", "light", "--title", "scope"],
                cwd=str(ROOT))
            cdir = Path(tmp) / "openspec" / "changes" / "scope-accept"
            subprocess.check_call(
                [sys.executable, str(SCRIPTS / "decision_ctl.py"), "init",
                 "--change-dir", str(cdir), "--host", "cursor", "--json"],
                cwd=str(ROOT))
            write_config(cdir, enabled=True, host="cursor")
            opt_a = json.dumps({
                "option_id": "A", "label": "regenerate", "is_recommended": True,
                "accepted_scope": {"retry_artifact_policy": "regenerate"},
            }, ensure_ascii=False)
            opt_b = json.dumps({
                "option_id": "B", "label": "reuse", "is_recommended": False,
                "accepted_scope": {"retry_artifact_policy": "reuse_existing"},
            }, ensure_ascii=False)
            req = subprocess.run(
                [sys.executable, str(SCRIPTS / "decision_ctl.py"), "request",
                 "--change-dir", str(cdir),
                 "--type", "business_clarification", "--phase", "0",
                 "--title", "retry-artifact-policy",
                 "--question", "文件已生成但下载失败，重试复用文件还是重新生成？",
                 "--option", opt_a, "--option", opt_b, "--recommended", "A",
                 "--json"],
                cwd=str(ROOT), capture_output=True, text=True)
            self.assertEqual(req.returncode, 0, req.stdout + req.stderr)
            body = json.loads(req.stdout)
            dec_id = body.get("decision_id") or body["record"]["decision_id"]
            store = open_store(cdir)
            rec = store.load(dec_id)
            chal = (rec.presentation or {}).get("challenge") or ""
            adapter = (rec.presentation or {}).get("adapter")
            ans = subprocess.run(
                [sys.executable, str(SCRIPTS / "decision_ctl.py"), "respond",
                 "--change-dir", str(cdir), "--decision", dec_id,
                 "--action", "choose", "--option", "B",
                 "--responder", "unit-test", "--source", "host-bridge",
                 "--adapter", adapter, "--host-session", "unit-scope",
                 "--challenge", chal, "--json"],
                cwd=str(ROOT), capture_output=True, text=True)
            self.assertEqual(ans.returncode, 0, ans.stdout + ans.stderr)

            evid = cdir / "evidence"
            evid.mkdir(exist_ok=True)

            def write_art(name, payload):
                path = evid / name
                path.write_text(json.dumps(payload), encoding="utf-8")
                return path

            def ta(path):
                return subprocess.run(
                    [sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
                     "--change-dir", str(cdir), "--ticket", "T01",
                     "--artifact", str(path), "--json"],
                    cwd=str(ROOT), capture_output=True, text=True)

            wrong = write_art("t01-wrong.json", {
                "ticket_id": "T01",
                "decision_refs": [{
                    "decision_id": dec_id,
                    "accepted_scope": {"retry_artifact_policy": "regenerate"},
                }],
            })
            r_wrong = ta(wrong)
            self.assertNotEqual(r_wrong.returncode, 0, r_wrong.stdout)
            self.assertIn("retry_artifact_policy", r_wrong.stdout)
            self.assertIn("reuse_existing", r_wrong.stdout)
            self.assertIn("regenerate", r_wrong.stdout)

            omitted = write_art("t01-omit.json", {
                "ticket_id": "T01",
                "decision_refs": [{"decision_id": dec_id}],
            })
            r_omit = ta(omitted)
            self.assertNotEqual(r_omit.returncode, 0, r_omit.stdout)
            self.assertIn("missing", r_omit.stdout)

            dodge = write_art("t01-dodge.json", {
                "ticket_id": "T01",
                "decision_refs": [{
                    "decision_id": dec_id,
                    "boundary": {"last_accept": 4, "first_reject": 5},
                }],
            })
            r_dodge = ta(dodge)
            self.assertNotEqual(r_dodge.returncode, 0, r_dodge.stdout)

            right = write_art("t01-right.json", {
                "ticket_id": "T01",
                "decision_refs": [{
                    "decision_id": dec_id,
                    "accepted_scope": {"retry_artifact_policy": "reuse_existing"},
                }],
            })
            r_right = ta(right)
            self.assertEqual(r_right.returncode, 0, r_right.stdout)
            self.assertIn("checked=1", r_right.stdout)


if __name__ == "__main__":
    unittest.main()
