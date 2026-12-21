"""Unified human-decision subsystem tests.

Covers policy, state machine, evidence store, broker, gate, capability probing,
adapter registry, resume/host-switch, handoff and the CLI.  These are
deterministic: no real host UI and no model call is involved.  Real host UI
acceptance is recorded separately and marked NOT_EVALUATED where unavailable.
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import decision_ctl as DC  # noqa: E402
import flow_gate as FG  # noqa: E402

from wf import errors as ERR  # noqa: E402
from wf.decision import (  # noqa: E402
    DecisionBroker, DecisionGate, DecisionPolicy, DecisionStore, ResumePlanner,
    default_registry, open_policy, open_store, probe, write_config,
)
from wf.decision import handoff as HANDOFF  # noqa: E402
from wf.decision import state as STATE  # noqa: E402
from wf.decision.model import (  # noqa: E402
    DecisionRequest, DecisionStatus, ResponseAction, TrustLevel, new_id,
)
from wf.decision.policy import PolicyError  # noqa: E402
from wf.decision.probe import detect_host  # noqa: E402
from wf.decision.store import StoreCorrupt  # noqa: E402


def make_change(tmp: str, name: str = "demo") -> Path:
    change = Path(tmp) / "openspec" / "changes" / name
    change.mkdir(parents=True)
    return change


def make_broker(change: Path, host: str = "terminal", run_id: str = "run-1"):
    config = write_config(change, host=host)
    store = open_store(change, config)
    policy = open_policy(config)
    adapter = default_registry().route(host)
    broker = DecisionBroker(store, policy, adapter, run_id=run_id,
                            change_id=change.name, host=host)
    gate = DecisionGate(change, config=config, store=store, policy=policy)
    return broker, gate, store, policy, config


def spec(**over):
    base = {
        "decision_type": "budget_increase",
        "phase": "3",
        "task_id": "T01",
        "expert_role": "product-manager",
        "title": "预算提升",
        "question": "是否把模型调用预算提高到 2 倍？",
        "options": [
            {"option_id": "yes", "label": "同意提高", "risks": ["成本上升"]},
            {"option_id": "no", "label": "维持原预算"},
        ],
        "recommended_option": "yes",
        "recommendation_reason": "当前预算不足以完成剩余任务",
        "input_hash": "input-hash-1",
        "gate_hash": "gate-hash-1",
    }
    base.update(over)
    return base


def challenge_of(result: dict) -> str:
    return result["record"]["presentation"]["challenge"]


class PolicyTests(unittest.TestCase):
    def test_matrix_loads_and_declares_19_types(self):
        policy = DecisionPolicy()
        self.assertGreaterEqual(len(policy.types), 20)
        for name in ("requirement_scope", "acceptance_criteria_change",
                     "release_irreversible", "budget_increase", "privilege_escalation"):
            self.assertIn(name, policy.types)
        self.assertEqual(policy.validate(), [])

    def test_unknown_type_is_rejected(self):
        with self.assertRaises(PolicyError):
            DecisionPolicy().resolve("no_such_decision")

    def test_escalation_and_stricter_override(self):
        policy = DecisionPolicy()
        base = policy.resolve("requirement_ambiguity", {})
        self.assertEqual(base.level, "L2")
        escalated = policy.resolve("requirement_ambiguity", {"conflict": True})
        self.assertEqual(escalated.level, "L3")
        self.assertIn("conflict", escalated.escalated_by)
        # An override may make it stricter, never laxer.
        stricter = policy.resolve("design_tradeoff", {"decision_level": "L3"})
        self.assertEqual(stricter.level, "L3")
        laxer = policy.resolve("budget_increase", {"decision_level": "L1"})
        self.assertEqual(laxer.level, "L3")

    def test_phase_requirements_cover_all_phases(self):
        policy = DecisionPolicy()
        for phase in ("0", "1", "2", "3", "5"):
            self.assertTrue(policy.phase_requirements_for(phase), phase)


class StateTests(unittest.TestCase):
    def _req(self) -> DecisionRequest:
        return DecisionRequest(
            decision_id=new_id(), run_id="r", change_id="c", phase="3", task_id="T01",
            expert_role="e", decision_type="budget_increase", decision_level="L3",
            title="t", question="q?", why_human="w",
            options=[],
        )

    def test_illegal_transition_rejected(self):
        req = self._req()
        with self.assertRaises(STATE.IllegalTransition):
            STATE.transition(req, "APPLIED", reason="skip")

    def test_terminal_transition_rejected(self):
        req = self._req()
        STATE.transition(req, "CANCELLED", reason="x")
        with self.assertRaises(STATE.IllegalTransition):
            STATE.transition(req, "APPROVED", reason="y")

    def test_action_mapping(self):
        req = self._req()
        req.options = []
        from wf.decision.model import DecisionOption
        req.options = [DecisionOption("yes", "y", is_recommended=True)]
        req.recommended_option = "yes"
        from wf.decision.model import DecisionResponse
        resp = DecisionResponse(decision_id=req.decision_id, action="accept",
                                responder="a", source="terminal")
        STATE.apply_response(req, resp)
        self.assertEqual(req.status, DecisionStatus.APPROVED.value)
        self.assertEqual(req.responses[0]["option_id"], "yes")

    def test_reject_requires_reason(self):
        req = self._req()
        from wf.decision.model import DecisionResponse
        resp = DecisionResponse(decision_id=req.decision_id, action="reject",
                                responder="a", source="terminal")
        with self.assertRaises(ValueError):
            STATE.apply_response(req, resp)


class StoreTests(unittest.TestCase):
    def test_roundtrip_and_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, store, _, _ = make_broker(change)
            result = broker.submit(spec(), context={"cost_over_budget": True})
            record = store.load(result["decision_id"])
            self.assertIsNotNone(record)
            self.assertTrue(store.verify()[0])
            path = store.records_dir / f"{record.decision_id}.json"
            raw = json.loads(path.read_text())
            raw["status"] = "APPROVED"
            path.write_text(json.dumps(raw))
            with self.assertRaises(StoreCorrupt):
                store.load(record.decision_id)

    def test_resign_signs_existing_store_and_keeps_chain_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, store, _, _ = make_broker(change)
            result = broker.submit(spec())
            broker.respond(result["decision_id"], action="accept", responder="u",
                           source="terminal", option_id="yes",
                           challenge=challenge_of(result))
            key_file = Path(tmp) / "decision.key"
            key_file.write_bytes(b"k" * 32)
            args = argparse.Namespace(change_dir=str(change), key_file=str(key_file),
                                      dry_run=False, json=False)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(DC.cmd_resign(args), 0)
            signed = DecisionStore(store.root, hmac_key=b"k" * 32,
                                   require_signature=True)
            ok, problems = signed.verify()
            self.assertTrue(ok, problems)
            record = signed.load(result["decision_id"])
            self.assertTrue(record.signature)
            self.assertEqual(len(record.responses[0]["challenge"]), 32)

    def test_cancelled_unbound_l3_does_not_corrupt_store(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, store, _, _ = make_broker(change)
            result = broker.submit(spec(input_hash="", gate_hash=""))
            broker.cancel(result["decision_id"], "recreate with hashes")
            ok, problems = store.verify()
            self.assertTrue(ok, problems)

    def test_event_chain_detects_deletion(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, store, _, _ = make_broker(change)
            broker.submit(spec(), context={"cost_over_budget": True})
            lines = store.event_path.read_text().splitlines()
            store.event_path.write_text("\n".join(lines[:-1]) + "\n")
            ok, problems = store.verify()
            self.assertFalse(ok)

    def test_hmac_signature_and_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            config = write_config(change, host="terminal")
            store = DecisionStore(change / ".decisions", hmac_key=b"k" * 32)
            policy = open_policy(config)
            broker = DecisionBroker(store, policy, default_registry().route("terminal"),
                                    run_id="r", change_id=change.name, host="terminal")
            result = broker.submit(spec(), context={"cost_over_budget": True})
            self.assertTrue(store.load(result["decision_id"]).signature)
            raw = json.loads((store.records_dir / f"{result['decision_id']}.json").read_text())
            raw["question"] = "tampered"
            (store.records_dir / f"{result['decision_id']}.json").write_text(json.dumps(raw))
            with self.assertRaises(StoreCorrupt):
                store.load(result["decision_id"])


class BrokerTests(unittest.TestCase):
    def test_l1_never_creates_popup(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, gate, store, _, _ = make_broker(change)
            result = broker.submit(spec(decision_type="implementation_detail"), context={})
            self.assertEqual(result["status"], "AUTO")
            self.assertEqual(result["level"], "L1")
            self.assertEqual(store.summary()["by_status"].get("APPLIED"), 1)

    def test_l3_presents_and_pending_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, gate, _, _, _ = make_broker(change)
            result = broker.submit(spec(), context={"cost_over_budget": True})
            self.assertEqual(result["status"], "PRESENTED")
            verdict = gate.evaluate(phase="3", task_id="T01",
                                    decision_types=["budget_increase"],
                                    input_hash="input-hash-1", gate_hash="gate-hash-1")
            self.assertFalse(verdict.ok)
            self.assertEqual(len(verdict.pending), 1)

    def test_approve_clears_gate_after_response(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, gate, _, _, _ = make_broker(change)
            result = broker.submit(spec(), context={"cost_over_budget": True})
            out = broker.respond(result["decision_id"], action="accept", responder="alice",
                                 source="terminal", challenge=challenge_of(result),
                                 attestation={"adapter": "terminal", "trust": "terminal"})
            self.assertEqual(out["status"], "APPROVED")
            verdict = gate.evaluate(phase="3", task_id="T01",
                                    decision_types=["budget_increase"],
                                    input_hash="input-hash-1", gate_hash="gate-hash-1")
            self.assertTrue(verdict.ok, verdict.to_dict())

    def test_reject_and_research_branches(self):
        for action, status in (("reject", "REJECTED"), ("research", "RESEARCH_REQUESTED")):
            with tempfile.TemporaryDirectory() as tmp:
                change = make_change(tmp)
                broker, gate, _, _, _ = make_broker(change)
                result = broker.submit(spec(), context={"cost_over_budget": True})
                out = broker.respond(result["decision_id"], action=action, responder="alice",
                                     source="terminal", reason="not acceptable",
                                     challenge=challenge_of(result),
                                     attestation={"adapter": "terminal", "trust": "terminal"})
                self.assertEqual(out["status"], status)
                verdict = gate.evaluate(phase="3", task_id="T01",
                                        decision_types=["budget_increase"])
                self.assertFalse(verdict.ok)

    def test_dedupe_same_request(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, _, _, _ = make_broker(change)
            first = broker.submit(spec(), context={"cost_over_budget": True})
            second = broker.submit(spec(), context={"cost_over_budget": True})
            self.assertEqual(second["status"], "DEDUPED")
            self.assertEqual(first["decision_id"], second["decision_id"])
            # A different question is a different decision.
            third = broker.submit(spec(question="另一个问题？"), context={"cost_over_budget": True})
            self.assertNotEqual(third["decision_id"], first["decision_id"])

    def test_idempotent_duplicate_response(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, _, _, _ = make_broker(change)
            result = broker.submit(spec(), context={"cost_over_budget": True})
            args = dict(action="accept", responder="alice", source="terminal",
                        challenge=challenge_of(result), nonce="same-event",
                        attestation={"adapter": "terminal", "trust": "terminal"})
            first = broker.respond(result["decision_id"], **args)
            self.assertEqual(first["status"], "APPROVED")
            again = broker.respond(result["decision_id"], **args)
            self.assertEqual(again["status"], "IDEMPOTENT")
            self.assertEqual(len(broker.store.load(result["decision_id"]).responses), 1)

    def test_l3_without_challenge_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, _, _, _ = make_broker(change)
            result = broker.submit(spec(), context={"cost_over_budget": True})
            with self.assertRaises(ERR.Rejected):
                broker.respond(result["decision_id"], action="accept", responder="a",
                               source="terminal",
                               attestation={"adapter": "terminal", "trust": "terminal"})

    def test_l2_terminal_missing_challenge_backfills_and_store_verifies(self):
        # 回归：L2 + terminal + 缺 challenge 的应答不得让审计库变得不可验（A1/SP1）
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, store, _, _ = make_broker(change)
            result = broker.submit(
                spec(decision_type="requirement_ambiguity", phase="1"), context={})
            self.assertEqual(result["status"], "PRESENTED")
            expected = challenge_of(result)
            out = broker.respond(result["decision_id"], action="accept", responder="alice",
                                 source="terminal",
                                 attestation={"adapter": "terminal", "trust": "terminal"})
            self.assertEqual(out["status"], "APPROVED")
            record = store.load(result["decision_id"])
            self.assertEqual(record.responses[0]["challenge"], expected)
            ok, problems = store.verify()
            self.assertTrue(ok, problems)

    def test_wrong_challenge_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, _, _, _ = make_broker(change)
            result = broker.submit(spec(), context={"cost_over_budget": True})
            with self.assertRaises(ERR.Rejected):
                broker.respond(result["decision_id"], action="accept", responder="a",
                               source="terminal", challenge="wrong",
                               attestation={"adapter": "terminal", "trust": "terminal"})

    def test_adapter_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, _, _, _ = make_broker(change)
            result = broker.submit(spec(), context={"cost_over_budget": True})
            with self.assertRaises(ERR.Rejected):
                broker.respond(result["decision_id"], action="accept", responder="a",
                               source="terminal", challenge=challenge_of(result),
                               attestation={"adapter": "cursor", "trust": "terminal"})

    def test_l3_agent_mediated_trust_denied(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, _, _, _ = make_broker(change)
            result = broker.submit(spec(), context={"cost_over_budget": True})
            with self.assertRaises(ERR.Rejected):
                broker.respond(result["decision_id"], action="accept", responder="agent",
                               source="agent-mediated", challenge=challenge_of(result),
                               attestation={"adapter": "terminal", "trust": "agent-mediated"})

    def test_l3_requires_hash_binding(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, _, _, _ = make_broker(change)
            result = broker.submit(spec(input_hash="", gate_hash=""),
                                   context={"cost_over_budget": True})
            with self.assertRaises(ERR.Rejected):
                broker.respond(result["decision_id"], action="accept", responder="a",
                               source="terminal", challenge=challenge_of(result),
                               attestation={"adapter": "terminal", "trust": "terminal"})

    def test_approval_does_not_cross_tasks(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, gate, _, _, _ = make_broker(change)
            result = broker.submit(spec(), context={"cost_over_budget": True})
            broker.respond(result["decision_id"], action="accept", responder="a",
                           source="terminal", challenge=challenge_of(result),
                           attestation={"adapter": "terminal", "trust": "terminal"})
            same = gate.evaluate(phase="3", task_id="T01",
                                 decision_types=["budget_increase"],
                                 input_hash="input-hash-1", gate_hash="gate-hash-1")
            self.assertTrue(same.ok, same.to_dict())
            other = gate.evaluate(phase="3", task_id="T02",
                                  decision_types=["budget_increase"],
                                  input_hash="input-hash-1", gate_hash="gate-hash-1")
            self.assertFalse(other.ok)
            self.assertIn("budget_increase", other.missing)

    def test_choose_alternative_option(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, _, _, _ = make_broker(change)
            result = broker.submit(spec(), context={"cost_over_budget": True})
            out = broker.respond(result["decision_id"], action="choose", responder="a",
                                 source="terminal", option_id="no", reason="too expensive",
                                 challenge=challenge_of(result),
                                 attestation={"adapter": "terminal", "trust": "terminal"})
            self.assertEqual(out["status"], "APPROVED")
            self.assertEqual(out["response"]["option_id"], "no")

    def test_hash_drift_invalidates_and_expiry(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, gate, _, _, _ = make_broker(change)
            result = broker.submit(spec(), context={"cost_over_budget": True})
            broker.respond(result["decision_id"], action="accept", responder="a",
                           source="terminal", challenge=challenge_of(result),
                           attestation={"adapter": "terminal", "trust": "terminal"})
            changed = broker.invalidate_stale(input_hash="other", gate_hash="gate-hash-1",
                                              phase="3", task_id="T01")
            self.assertIn(result["decision_id"], changed)
            verdict = gate.evaluate(phase="3", task_id="T01",
                                    decision_types=["budget_increase"],
                                    input_hash="other", gate_hash="gate-hash-1")
            self.assertFalse(verdict.ok)
            self.assertTrue(verdict.invalid)

    def test_expired_decision_cannot_be_answered(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, _, _, _ = make_broker(change)
            result = broker.submit(spec(expires_in_seconds=-5), context={"cost_over_budget": True})
            with self.assertRaises(ERR.Rejected):
                broker.respond(result["decision_id"], action="accept", responder="a",
                               source="terminal", challenge=challenge_of(result),
                               attestation={"adapter": "terminal", "trust": "terminal"})


class GateTests(unittest.TestCase):
    def test_unconfigured_mode_does_not_require_types(self):
        """evaluate 是纯查询：unconfigured 时不在查询层造出缺失（fail-closed 在执法点）。"""
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            gate = DecisionGate(change)  # no config
            verdict = gate.evaluate(phase="3", task_id="T01")
            self.assertEqual(verdict.mode, "unconfigured")
            self.assertTrue(verdict.ok)
            self.assertTrue(any("unconfigured" in n for n in verdict.notes))

    def test_unconfigured_blocks_at_enforcement_point(self):
        """执法点必须 fail closed：未初始化 = 拒绝推进。"""
        import osw_state as S
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            with self.assertRaises(S.StateError) as ctx:
                S.require_decisions_ok(change, "3")
            self.assertIn("decision_ctl.py init", str(ctx.exception))

    def test_declared_applicable_type_missing_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            write_config(change, host="terminal",
                         applicable_types={"3": ["budget_increase"]})
            gate = DecisionGate(change)
            verdict = gate.evaluate(phase="3", task_id="T01")
            self.assertFalse(verdict.ok)
            self.assertIn("budget_increase", verdict.missing)

    def test_flow_gate_unconfigured_is_needs_decision_not_silent(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            ok, payload = FG._decision_check(str(change), "0")
            self.assertFalse(ok)
            self.assertEqual(payload.get("status"), "NEEDS_DECISION")
            self.assertIn("decision_ctl.py init", payload.get("next_action", ""))
            self.assertIn("decision_ctl.py present", payload.get("next_action", ""))

    def test_present_without_config_requires_init(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = DC.cmd_present(argparse.Namespace(
                    change_dir=str(change), decision=None, json=True))
            out = json.loads(buf.getvalue())
            self.assertEqual(rc, 2)
            self.assertEqual(out["status"], "NEEDS_INIT")
            self.assertIn("decision_ctl.py init", out["init_command"])

    def test_present_lists_pending_with_challenge_and_respond_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, _, _, _ = make_broker(change)
            result = broker.submit(spec(), context={"cost_over_budget": True})
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = DC.cmd_present(argparse.Namespace(
                    change_dir=str(change), decision=result["decision_id"], json=True))
            out = json.loads(buf.getvalue())
            self.assertEqual(rc, 2)
            self.assertEqual(out["status"], "NEEDS_DECISION")
            row = out["pending"][0]
            self.assertEqual(row["decision_id"], result["decision_id"])
            self.assertTrue(row["question"])
            self.assertTrue(row["options"])
            self.assertEqual(row["challenge"], challenge_of(result))
            self.assertIn("--challenge", row["respond_command"])
            self.assertIn("--host-session", row["respond_command"])

    def test_present_zcode_emits_exact_askuserquestion_args(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, _, _, _ = make_broker(change, host="zcode")
            result = broker.submit(spec(), context={"cost_over_budget": True})
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = DC.cmd_present(argparse.Namespace(
                    change_dir=str(change), decision=result["decision_id"],
                    format="zcode", json=True))
            out = json.loads(buf.getvalue())
            self.assertEqual(rc, 2)
            self.assertEqual(out["status"], "NEEDS_DECISION")
            self.assertEqual(out["tool"], "AskUserQuestion")
            self.assertEqual(out["decision_ids"], [result["decision_id"]])
            self.assertEqual(out["challenges"], [challenge_of(result)])
            q = out["tool_args"]["questions"][0]
            self.assertEqual(q["question"], spec()["question"])
            self.assertLessEqual(len(q["header"]), 12)
            self.assertEqual(len(q["options"]), 2)
            self.assertEqual(out["respond_commands"][0], out["pending"][0]["respond_command"])
            self.assertIn("--source native-tool", out["respond_commands"][0])

    def test_present_zcode_rejects_options_outside_host_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, _, _, _ = make_broker(change, host="zcode")
            options = [{"option_id": f"o{i}", "label": f"option {i}"} for i in range(5)]
            broker.submit(spec(options=options, recommended_option="o1"),
                          context={"cost_over_budget": True})
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = DC.cmd_present(argparse.Namespace(
                    change_dir=str(change), decision=None, format="zcode", json=True))
            out = json.loads(buf.getvalue())
            self.assertEqual(rc, 2)
            self.assertEqual(out["status"], "UNSUPPORTED")
            self.assertIn("2-4 options", out["reason"])

    def test_flow_gate_pending_is_needs_decision_with_present_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, _, _, _ = make_broker(change)
            result = broker.submit(spec(), context={"cost_over_budget": True})
            ok, payload = FG._decision_check(str(change), "3", "T01",
                                             ["budget_increase"])
            self.assertFalse(ok)
            self.assertEqual(payload.get("status"), "NEEDS_DECISION")
            pending = payload.get("pending") or []
            self.assertEqual(pending[0]["decision_id"], result["decision_id"])
            self.assertIn("decision_ctl.py present", payload.get("next_action", ""))

    def test_all_mode_requires_every_matrix_type_for_phase(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            write_config(change, host="terminal", phase_requirements_mode="all")
            gate = DecisionGate(change)
            verdict = gate.evaluate(phase="5", task_id="T01")
            self.assertFalse(verdict.ok)
            self.assertIn("release_irreversible", verdict.missing)

    def test_decision_types_cannot_be_dropped(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            write_config(change, host="terminal", applicable_types={})
            gate = DecisionGate(change)
            first = gate.evaluate(phase="3", task_id="T01",
                                  decision_types=["budget_increase"])
            self.assertFalse(first.ok)
            self.assertIn("budget_increase", first.missing)
            # Deleting the declared type must not bypass the remembered requirement.
            second = gate.evaluate(phase="3", task_id="T01", decision_types=[])
            self.assertFalse(second.ok)
            self.assertIn("budget_increase", second.missing)
            # A different task is not forced by T01's requirement.
            other = gate.evaluate(phase="3", task_id="T02", decision_types=[])
            self.assertTrue(other.ok)

    def test_require_clear_raises_three_part_brief(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            write_config(change, host="terminal",
                         applicable_types={"3": ["budget_increase"]})
            gate = DecisionGate(change)
            with self.assertRaises(ERR.ApprovalRequired) as ctx:
                gate.require_clear(phase="3", task_id="T01")
            brief = json.loads(str(ctx.exception))
            for key in ("what_is_missing", "why_it_blocks_acceptance", "what_human_must_do"):
                self.assertTrue(brief[key], key)


class ProbeTests(unittest.TestCase):
    def test_zcode_is_h3(self):
        cap = probe("zcode", environ={"ZCODE_HOST": "1"}, parents=[], home="/tmp",
                    interactive=False)
        self.assertEqual(cap.level, "H3")
        self.assertEqual(cap.native_tool, "AskUserQuestion")

    def test_cursor_claude_codex_never_h2_h3(self):
        for host in ("cursor", "claude-code", "codex"):
            cap = probe(host, environ={f"{host.upper()}_X": "1"}, parents=[],
                        home="/tmp", interactive=True)
            self.assertEqual(cap.level, "H1", host)
            self.assertIsNone(cap.native_tool, host)

    def test_ci_is_h0(self):
        self.assertEqual(probe("ci", environ={"CI": "1"}, parents=[], home="/tmp",
                               interactive=False).level, "H0")

    def test_unknown_without_tty_is_h0(self):
        cap = probe("unknown", environ={}, parents=[], home="/tmp", interactive=False)
        self.assertEqual(cap.level, "H0")

    def test_detect_ci_and_cline(self):
        self.assertEqual(detect_host({"CI": "1"}, [], "/tmp", False)["host"], "ci")
        self.assertEqual(detect_host({"CLINE_TASK": "1"}, [], "/tmp", False)["host"], "cline")


class RegistryTests(unittest.TestCase):
    def test_builtins_and_custom(self):
        registry = default_registry()
        for host in ("zcode", "cursor", "claude-code", "codex", "cline", "terminal", "ci"):
            self.assertIsNotNone(registry.get(host), host)
        from wf.decision.adapters import StructuredChatAdapter
        custom = StructuredChatAdapter("my-host", "My Host")
        registry.register(custom)
        self.assertIs(registry.get("my-host"), custom)
        self.assertEqual(registry.route("does-not-exist").host_id, "generic")


class ResumeTests(unittest.TestCase):
    def test_pending_is_preserved_and_rehosted(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, store, _, _ = make_broker(change, host="terminal")
            result = broker.submit(spec(), context={"cost_over_budget": True})
            planner = ResumePlanner(change, current_host="cursor")
            plan = planner.plan()
            self.assertTrue(plan["can_resume"])
            self.assertEqual(plan["pending"][0]["action"], "REPRESENT")
            self.assertIn(result["decision_id"], planner.restore("cursor")["restored"])
            record = store.load(result["decision_id"])
            self.assertEqual(record.status, "PRESENTED")
            self.assertEqual(record.host, "cursor")
            self.assertEqual(record.responses, [])  # never auto-approved

    def test_h0_blocks_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, _, _, _ = make_broker(change, host="terminal")
            broker.submit(spec(), context={"cost_over_budget": True})
            plan = ResumePlanner(change, current_host="ci").plan()
            self.assertFalse(plan["can_resume"])
            self.assertEqual(plan["blocked"][0]["action"], "BLOCK")


class HandoffTests(unittest.TestCase):
    def test_only_approved_cross_boundary(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            broker, _, _, _, _ = make_broker(change)
            pending = broker.submit(spec(), context={"cost_over_budget": True})
            approved = broker.submit(spec(decision_type="data_consistency_risk",
                                          question="是否接受数据迁移风险？"),
                                     context={"data_loss": True})
            broker.respond(approved["decision_id"], action="accept", responder="alice",
                           source="terminal", challenge=challenge_of(approved),
                           attestation={"adapter": "terminal", "trust": "terminal"})
            rows = HANDOFF.collect(change)
            ids = {r["decision_id"] for r in rows}
            self.assertIn(approved["decision_id"], ids)
            self.assertNotIn(pending["decision_id"], ids)
            text = HANDOFF.as_text(rows)
            self.assertIn("已批准的人工决策", text)


class CliTests(unittest.TestCase):
    def run_cli(self, *argv, cwd):
        return subprocess.run([sys.executable, str(ROOT / "scripts" / "decision_ctl.py"), *argv],
                              cwd=cwd, capture_output=True, text=True)

    def test_cli_blocked_until_approved(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp)
            init = self.run_cli("init", "--change-dir", str(change), "--host", "terminal",
                                "--applicable", "3:budget_increase", "--json", cwd=str(ROOT))
            self.assertEqual(init.returncode, 0, init.stderr)
            req = self.run_cli("request", "--change-dir", str(change), "--type", "budget_increase",
                               "--question", "是否提高预算？", "--phase", "3", "--task", "T01",
                               "--option", "yes:同意", "--option", "no:拒绝",
                               "--recommended", "yes", "--reason", "需要更多调用",
                               "--input-hash", "ih", "--gate-hash", "gh",
                               "--context", "cost_over_budget=true", "--host", "terminal",
                               "--json", cwd=str(ROOT))
            self.assertEqual(req.returncode, 0, req.stderr)
            payload = json.loads(req.stdout)
            did = payload["decision_id"]
            challenge = payload["record"]["presentation"]["challenge"]

            status = self.run_cli("status", "--change-dir", str(change), "--phase", "3",
                                  "--json", cwd=str(ROOT))
            self.assertEqual(status.returncode, 2, status.stdout)

            bad = self.run_cli("respond", "--change-dir", str(change), "--decision", did,
                               "--action", "accept", "--responder", "alice", "--source",
                               "native-tool", "--adapter", "terminal", "--challenge", challenge,
                               "--json", cwd=str(ROOT))
            self.assertEqual(bad.returncode, 1)  # host source needs a host session

            ok = self.run_cli("respond", "--change-dir", str(change), "--decision", did,
                              "--action", "accept", "--responder", "alice", "--source",
                              "host-mediated", "--adapter", "terminal",
                              "--host-session", "test-session",
                              "--challenge", challenge,
                              "--json", cwd=str(ROOT))
            self.assertEqual(ok.returncode, 0, ok.stderr)

            # non-TTY terminal source must not be accepted as a human channel
            non_tty = self.run_cli("respond", "--change-dir", str(change), "--decision", did,
                                   "--action", "accept", "--responder", "alice", "--source",
                                   "terminal", "--adapter", "terminal",
                                   "--challenge", challenge, "--json", cwd=str(ROOT))
            self.assertEqual(non_tty.returncode, 1)

            # self-asserted identity is not identity verification
            fake_identity = self.run_cli("respond", "--change-dir", str(change), "--decision", did,
                                         "--action", "accept", "--responder", "alice", "--source",
                                         "host-mediated", "--adapter", "terminal",
                                         "--host-session", "s", "--identity-verified",
                                         "--challenge", challenge, "--json", cwd=str(ROOT))
            self.assertEqual(fake_identity.returncode, 1)

            status = self.run_cli("status", "--change-dir", str(change), "--phase", "3",
                                  "--json", cwd=str(ROOT))
            self.assertEqual(status.returncode, 0, status.stdout)
            verify = self.run_cli("verify", "--change-dir", str(change), "--json", cwd=str(ROOT))
            self.assertEqual(verify.returncode, 0, verify.stdout)


if __name__ == "__main__":
    unittest.main()
