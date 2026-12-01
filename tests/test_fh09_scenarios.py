"""FH09 A–I behavior scenarios (official 9 scenarios supplied by the user).

These are deterministic behavior tests. Real user evidence is the existing
ZCode AskUserQuestion rounds; this file does not claim new user interviews.
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from wf import requirements as R  # noqa: E402
from wf.decision import (  # noqa: E402
    DecisionBroker, default_registry, open_policy, open_store, write_config,
)


def make_change(tmp: str, name: str = "fh09-demo") -> Path:
    change = Path(tmp) / "openspec" / "changes" / name
    change.mkdir(parents=True)
    return change


def add_goal(data: dict) -> dict:
    return R.add_requirement(data, statement="让已有能力在 /sdd 生效",
                             source="user_input", evidence="evidence/goal.md",
                             acceptance="代码层全绿；NE 不冒充 PASS", kind="goal")


def baseline_ready(data: dict) -> dict:
    add_goal(data)
    R.add_review(data, role="testing-acceptance-adversary", independent=True,
                 scope="FH09", method="independent-subagent")
    finding = R.add_adversarial(
        data, text="known limitation", blocking=True,
        role="testing-acceptance-adversary", independent=True,
        review_id="RV1", closed_by="user")
    R.close_adversarial(data, finding["id"], "accepted", closed_by="user")
    return R.build_baseline(data, decision_id="dec-test-fh09",
                            confirmed_by="user", require_independent_review=True)


class FH09ScenarioTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.change = make_change(self.tmp.name)
        self.data = R.empty(self.change)

    def test_A_vague_requirement_blocks_baseline(self):
        q = R.add_question(self.data, text="做个更好的系统", klass="C")
        self.assertEqual(q["status"], "open")
        self.assertTrue(R.blocking_questions(self.data))
        with self.assertRaises(ValueError):
            R.build_baseline(self.data, decision_id="dec-a", confirmed_by="user")

    def test_B_technical_solution_is_not_user_goal(self):
        with self.assertRaises(ValueError):
            R.add_assumption(self.data, statement="加 Redis 缓存",
                             source="agent_inference")
        assumption = R.add_assumption(
            self.data, statement="加 Redis 缓存", source="agent_inference",
            verification="load test + cache hit ratio")
        self.assertEqual(assumption["source"], "agent_inference")
        with self.assertRaises(ValueError):
            R.add_requirement(self.data, statement="加 Redis 缓存",
                              source="agent_inference", kind="goal")

    def test_C_duplicate_question_reuses_existing(self):
        first = R.add_question(self.data, text="目标用户是谁？", klass="C")
        second = R.add_question(self.data, text="目标用户是谁？", klass="C")
        self.assertEqual(first["id"], second["id"])
        self.assertEqual(len(self.data["questions"]), 1)

    def test_D_existing_capability_needs_evidence(self):
        with self.assertRaises(ValueError):
            R.add_question(self.data, text="现有能力是什么？", klass="A")
        q = R.add_question(self.data, text="现有能力是什么？", klass="A",
                           evidence="codegraph: existing capability hits")
        self.assertEqual(q["class"], "A")

    def test_E_open_cross_capability_finding_blocks_baseline(self):
        add_goal(self.data)
        R.add_review(self.data, role="testing-acceptance-adversary", independent=True,
                     scope="cross-capability")
        R.add_adversarial(
            self.data, text="决策门禁 ↔ 需求基线联动未关闭", blocking=True,
            role="testing-acceptance-adversary", independent=True, review_id="RV1")
        with self.assertRaises(ValueError):
            R.build_baseline(self.data, decision_id="dec-e", confirmed_by="user")

    def test_F_unanswered_core_question_blocks_baseline(self):
        add_goal(self.data)
        R.add_question(self.data, text="核心验收标准是什么？", klass="C")
        with self.assertRaises(ValueError):
            R.build_baseline(self.data, decision_id="dec-f", confirmed_by="user")

    def test_G_user_rejection_is_recorded_not_treated_as_acceptance(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = make_change(tmp, "decision-demo")
            config = write_config(change, host="terminal")
            store = open_store(change, config)
            policy = open_policy(config)
            broker = DecisionBroker(store, policy, default_registry().route("terminal"),
                                    run_id="run-g", change_id=change.name,
                                    host="terminal")
            result = broker.submit({
                "decision_type": "acceptance_criteria_change", "phase": "0",
                "title": "验收标准", "question": "接受推荐吗？",
                "options": [{"option_id": "yes", "label": "接受"},
                            {"option_id": "no", "label": "拒绝"}],
                "recommended_option": "yes", "input_hash": "i", "gate_hash": "g",
            }, context={"risk": "high"})
            challenge = result["record"]["presentation"]["challenge"]
            rejected = broker.respond(
                result["decision_id"], action="reject", responder="human",
                source="native-tool", challenge=challenge, reason="不接受推荐",
                attestation={"adapter": "terminal", "trust": "terminal"})
            self.assertEqual(rejected["status"], "REJECTED")
            record = store.load(result["decision_id"])
            self.assertEqual(record.status, "REJECTED")
            self.assertEqual(record.latest_response()["reason"], "不接受推荐")

    def test_H_major_change_invalidates_confirmed_baseline(self):
        baseline_ready(self.data)
        self.assertEqual(self.data["baseline"]["status"], "confirmed")
        R.add_requirement(self.data, statement="新增范围", source="user_decision",
                          evidence="evidence/change.md", acceptance="new acceptance")
        R.save(self.change, self.data)
        self.assertEqual(self.data["baseline"]["status"], "invalidated")
        self.assertEqual(self.data["state"], "invalidated")

    def test_I_tampered_baseline_is_rejected(self):
        key = b"fh09-test-key"
        baseline_ready(self.data)
        R.sign_baseline(self.data, key)
        data = __import__("copy").deepcopy(self.data)
        data["requirements"][0]["statement"] = "篡改后的目标"
        problems = R.verify(data, hmac_key=key, require_signature=True)
        self.assertTrue(any("drifted" in p or "tampered" in p for p in problems), problems)
        tampered = __import__("copy").deepcopy(self.data)
        tampered["baseline"]["signature"]["value"] = "0" * 64
        problems = R.verify(tampered, hmac_key=key, require_signature=True)
        self.assertTrue(any("tampered" in p for p in problems), problems)


if __name__ == "__main__":
    unittest.main()
