"""Requirement interview store: classification, dedupe, baseline and invalidation."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from wf import requirements as R  # noqa: E402


class RequirementTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.change = self.tmp / "c"
        self.change.mkdir()
        self.data = R.empty(self.change)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _baseline(self):
        R.add_requirement(self.data, statement="must do X", source="user_input")
        return R.build_baseline(self.data, decision_id="dec-1", confirmed_by="user")

    def test_a_class_requires_evidence(self):
        with self.assertRaises(ValueError):
            R.add_question(self.data, text="which db", klass="A")

    def test_question_dedupe(self):
        q1 = R.add_question(self.data, text="What is scope?", klass="C")
        q2 = R.add_question(self.data, text=" what is   SCOPE? ", klass="C")
        self.assertEqual(q1["id"], q2["id"])
        self.assertEqual(len(self.data["questions"]), 1)

    def test_blocking_question_blocks_baseline(self):
        R.add_requirement(self.data, statement="x", source="user_input")
        R.add_question(self.data, text="scope?", klass="C")
        with self.assertRaises(ValueError):
            R.build_baseline(self.data, decision_id="dec-1", confirmed_by="user")

    def test_blocking_adversarial_blocks_then_close(self):
        R.add_requirement(self.data, statement="x", source="user_input")
        f = R.add_adversarial(self.data, text="missing role", blocking=True)
        with self.assertRaises(ValueError):
            R.build_baseline(self.data, decision_id="dec-1", confirmed_by="user")
        R.close_adversarial(self.data, f["id"], "added role")
        R.build_baseline(self.data, decision_id="dec-1", confirmed_by="user")
        self.assertEqual(R.verify(self.data), [])

    def test_tamper_breaks_baseline(self):
        self._baseline()
        self.assertEqual(R.verify(self.data), [])
        R.add_requirement(self.data, statement="sneaky", source="agent_inference",
                          evidence="assumption A1")
        self.assertTrue(any("hash drifted" in p for p in R.verify(self.data)))

    def test_invalidate(self):
        self._baseline()
        R.invalidate(self.data, "scope changed")
        self.assertTrue(any("invalidated" in p for p in R.verify(self.data)))

    def test_change_impact(self):
        R.add_requirement(self.data, statement="a", source="user_input", rid="REQ-1")
        import copy
        old = copy.deepcopy(self.data)
        R.add_requirement(self.data, statement="a2", source="user_input", rid="REQ-1")
        R.add_requirement(self.data, statement="b", source="user_input", rid="REQ-2")
        impact = R.change_impact(old, self.data)
        self.assertIn("REQ-1", impact["changed"])
        self.assertIn("REQ-2", impact["added"])


if __name__ == "__main__":
    unittest.main()
