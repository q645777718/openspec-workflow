"""RA 12 scenarios (unit/integration level; host/E2E limits disclosed)."""
from __future__ import annotations

import copy
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from wf import requirements as R  # noqa: E402


class ScenarioTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.c = self.tmp / "c"
        self.c.mkdir()
        self.d = R.empty(self.c)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _confirm(self):
        R.add_requirement(self.d, statement="goal", source="user_input")
        return R.build_baseline(self.d, decision_id="dec-1", confirmed_by="user")

    def test_sc01_fuzzy_requirement_needs_evidence(self):
        with self.assertRaises(ValueError):
            R.add_question(self.d, text="which alert table?", klass="A")
        q = R.add_question(self.d, text="what is the business goal?", klass="D")
        R.add_requirement(self.d, statement="x", source="user_input")
        with self.assertRaises(ValueError):
            R.build_baseline(self.d, decision_id="dec-1", confirmed_by="user")
        R.answer_question(self.d, q["id"], "reduce false alarms", source="user_answer")
        R.build_baseline(self.d, decision_id="dec-1", confirmed_by="user")
        self.assertEqual(R.verify(self.d), [])

    def test_sc02_technical_solution_is_not_goal(self):
        R.add_requirement(self.d, statement="add Redis cache", source="user_input")
        with self.assertRaises(ValueError):
            R.add_requirement(self.d, statement="performance improves", source="agent_inference")
        R.add_assumption(self.d, statement="goal is latency", source="agent_inference",
                         verification="ask user")
        R.add_requirement(self.d, statement="reduce p95 latency", source="agent_inference",
                          evidence="assumption A1")

    def test_sc03_detailed_doc_does_not_repeat(self):
        a = R.add_question(self.d, text="who can export?", klass="C", answer="admin",
                           source="user_answer")
        b = R.add_question(self.d, text=" who can   export? ", klass="C")
        self.assertEqual(a["id"], b["id"])

    def test_sc04_existing_capability_source(self):
        R.add_requirement(self.d, statement="reuse existing Result wrapper",
                          source="source_fact", evidence="code_assets callers")
        self.assertEqual(self.d["requirements"][0]["source"], "source_fact")

    def test_sc05_cross_capability_blocking(self):
        f = R.add_adversarial(self.d, text="inventory must be updated", blocking=True)
        R.add_requirement(self.d, statement="cancel order", source="user_input")
        with self.assertRaises(ValueError):
            R.build_baseline(self.d, decision_id="dec-1", confirmed_by="user")
        R.close_adversarial(self.d, f["id"], "confirmed downstream call", closed_by="owner")
        R.build_baseline(self.d, decision_id="dec-1", confirmed_by="user")

    def test_sc06_unanswered_core_question_blocks(self):
        R.add_requirement(self.d, statement="x", source="user_input")
        R.add_question(self.d, text="is historical data compatible?", klass="C")
        with self.assertRaises(ValueError):
            R.build_baseline(self.d, decision_id="dec-1", confirmed_by="user")

    def test_sc07_user_rejects_recommendation(self):
        R.add_requirement(self.d, statement="option A", source="user_input")
        q = R.add_question(self.d, text="which option?", klass="D")
        R.answer_question(self.d, q["id"], "option B", source="user_answer")
        R.build_baseline(self.d, decision_id="dec-2", confirmed_by="user")
        self.assertEqual(self.d["questions"][0]["answer"], "option B")

    def test_sc08_major_change_invalidates(self):
        R.add_requirement(self.d, statement="a", source="user_input", rid="REQ-1")
        R.build_baseline(self.d, decision_id="dec-1", confirmed_by="user")
        old = copy.deepcopy(self.d)
        self.d["requirements"][0]["statement"] = "a changed"
        impact = R.change_impact(old, self.d)
        self.assertTrue(impact["invalidate"])
        R.invalidate(self.d, "core rule changed")
        self.assertTrue(any("invalidated" in p for p in R.verify(self.d)))

    def test_sc09_forged_confirmation(self):
        self._confirm()
        self.d["baseline"]["confirmed_by"] = "agent"
        self.d["requirements"].append({"id": "REQ-X", "statement": "forged",
                                       "source": "user_input"})
        self.assertTrue(any("hash drifted" in p for p in R.verify(self.d)))

    def test_sc10_host_limit_is_explicit(self):
        # Host capability is environment-bound; the RA store must not claim a host.
        self.assertFalse(any("zcode" in str(q).lower() for q in self.d["questions"]))
        active = ROOT / "openspec/changes/requirement-alignment-hardening/clarify.md"
        archived = ROOT / "openspec/changes/archive/2026-11-30-requirement-alignment-hardening/clarify.md"
        text = (active if active.is_file() else archived).read_text(encoding="utf-8")
        self.assertIn("NOT_EVALUATED", text)

    def test_sc11_low_risk_no_unnecessary_questions(self):
        R.add_requirement(self.d, statement="fix null pointer", source="user_input")
        R.build_baseline(self.d, decision_id="dec-1", confirmed_by="user")
        self.assertEqual(len(self.d["questions"]), 0)

    def test_sc12_full_e2e_evidence_exists(self):
        # RA15 requires a NEW chain, not the CB14 reuse evidence.
        archived = ROOT / "openspec/changes/archive/2026-11-30-requirement-alignment-hardening/evidence/ra15-full-chain.md"
        self.assertTrue(archived.is_file())
        text = archived.read_text(encoding="utf-8")
        self.assertIn("requirement gate: **PASS**", text)
        self.assertIn("tamper after plain-hash recompute: **caught**", text)
        run = archived.parent / "ra15-run.json"
        self.assertTrue(run.is_file())
        self.assertIn('"status": "PASS"', run.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
