"""RA08/RA14 closure: findings are hash-covered; the baseline hash is HMAC-signed."""
from __future__ import annotations

import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from wf import requirements as R  # noqa: E402

KEY = b"ra-hardening-test-key-0123456789"


def _reviewed_store(change: Path) -> dict:
    data = R.empty(change)
    R.add_requirement(data, statement="ship the export feature", source="user_input",
                      kind="goal")
    R.set_project_context(data, {"fingerprint": "proj-fp-1", "target": "/tmp/x",
                                 "at": "2026-01-01T00:00:00Z"})
    review = R.add_review(data, role="testing-acceptance-adversary", independent=True,
                          scope="requirement baseline")
    R.import_findings(data, [
        {"id": "F1", "text": "missing cross-capability interaction",
         "severity": "high", "blocking": True, "role": "testing-acceptance-adversary",
         "independent": True, "review_id": review["id"],
         "resolution": "added WHEN->THEN row", "closed_by": "testing-acceptance-adversary"},
        {"id": "F2", "text": "acceptance sample density is low", "severity": "medium",
         "blocking": False, "role": "testing-acceptance-adversary",
         "independent": True, "review_id": review["id"]},
    ])
    return data


class FindingsHashTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.change = self.tmp / "c"
        self.change.mkdir()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        os.environ.pop("OPENSPEC_REQUIREMENT_HMAC_KEY", None)

    def test_baseline_requires_independent_review(self):
        data = R.empty(self.change)
        R.add_requirement(data, statement="x", source="user_input")
        with self.assertRaises(ValueError):
            R.build_baseline(data, decision_id="dec-1", confirmed_by="user",
                             require_independent_review=True)

    def test_findings_are_covered_by_baseline_hash(self):
        data = _reviewed_store(self.change)
        R.build_baseline(data, decision_id="dec-1", confirmed_by="user",
                         hmac_key=KEY, require_independent_review=True)
        self.assertEqual(R.verify(data, hmac_key=KEY, require_signature=True,
                                  require_independent_review=True), [])
        self.assertEqual(data["baseline"]["finding_ids"], ["F1", "F2"])
        self.assertEqual(len(data["baseline"]["findings_digest"]), 16)
        # Editing any finding after confirmation must break the hash.
        data["adversarial"][1]["text"] = "silently weakened"
        problems = R.verify(data, hmac_key=KEY, require_signature=True)
        self.assertTrue(any("hash drifted" in p for p in problems))

    def test_finding_without_role_is_rejected(self):
        data = R.empty(self.change)
        review = R.add_review(data, role="testing-acceptance-adversary",
                              independent=True)
        with self.assertRaises(ValueError):
            R.import_findings(data, [
                {"text": "anonymous finding", "independent": True,
                 "review_id": review["id"]}])

    def test_unknown_review_reference_is_rejected(self):
        data = R.empty(self.change)
        with self.assertRaises(ValueError):
            R.import_findings(data, [{"text": "f", "review_id": "RV-nope"}])

    def test_import_is_idempotent(self):
        data = _reviewed_store(self.change)
        again = R.import_findings(data, [{"text": "  Missing cross-capability INTERACTION "}])
        self.assertEqual(again["imported"], [])
        self.assertEqual(len(again["duplicates"]), 1)
        self.assertEqual(len(data["adversarial"]), 2)

    def test_evidence_copy_contains_findings_and_signature(self):
        data = _reviewed_store(self.change)
        R.build_baseline(data, decision_id="dec-1", confirmed_by="user", hmac_key=KEY)
        path = R.write_evidence_copy(self.change, data)
        text = path.read_text(encoding="utf-8")
        self.assertIn("findings_summary", text)
        self.assertIn("signature", text)
        self.assertIn("missing cross-capability interaction", text)


class SignedBaselineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.change = self.tmp / "c"
        self.change.mkdir()
        self.data = _reviewed_store(self.change)
        R.build_baseline(self.data, decision_id="dec-1", confirmed_by="user",
                         hmac_key=KEY, require_independent_review=True)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_signature_state_is_valid(self):
        self.assertEqual(R.signature_state(self.data, KEY), "valid")
        self.assertEqual(R.verify(self.data, hmac_key=KEY, require_signature=True), [])

    def test_tamper_with_recomputed_plain_hash_is_caught(self):
        # The bypass RA14 reported: an agent rewrites the store and recomputes
        # the plain hash. Without the external key the signature cannot follow.
        self.data["requirements"].append(
            {"id": "REQ-X", "statement": "forged extra scope", "source": "user_input",
             "kind": "goal", "status": "open"})
        self.data["baseline"]["hash"] = R.compute_hash(self.data)
        problems = R.verify(self.data, hmac_key=KEY, require_signature=True)
        self.assertTrue(any("signature does not match" in p for p in problems))

    def test_baseline_identity_tamper_is_caught(self):
        # The v2 signature covers change_id/version/decision_id/full digest.
        self.data["baseline"]["decision_id"] = "dec-evil"
        problems = R.verify(self.data, hmac_key=KEY, require_signature=True)
        self.assertTrue(any("signature does not match" in p for p in problems))
        self.data["baseline"]["decision_id"] = "dec-1"
        self.data["baseline"]["version"] = 99
        problems = R.verify(self.data, hmac_key=KEY, require_signature=True)
        self.assertTrue(any("signature does not match" in p for p in problems))

    def test_wrong_key_is_rejected(self):
        problems = R.verify(self.data, hmac_key=b"another-key", require_signature=True)
        self.assertTrue(any("signature does not match" in p for p in problems))

    def test_signed_baseline_without_key_is_not_a_pass(self):
        problems = R.verify(self.data, hmac_key=None, require_signature=True)
        self.assertTrue(any("no external key" in p for p in problems))

    def test_unsigned_baseline_fails_when_required(self):
        plain = R.empty(self.tmp / "plain")
        R.add_requirement(plain, statement="x", source="user_input")
        R.build_baseline(plain, decision_id="dec-2", confirmed_by="user")
        self.assertEqual(R.signature_state(plain, None), "unsigned")
        problems = R.verify(plain, hmac_key=KEY, require_signature=True)
        self.assertTrue(any("unsigned" in p for p in problems))


class ReviewSafetyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.change = self.tmp / "c"
        self.change.mkdir()
        self.data = R.empty(self.change)
        R.add_requirement(self.data, statement="goal", source="user_input")
        self.review = R.add_review(self.data, role="testing-acceptance-adversary",
                                   independent=True)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _finding(self, **over):
        row = {"text": "a gap", "role": "testing-acceptance-adversary",
               "independent": True, "review_id": self.review["id"]}
        row.update(over)
        return row

    def test_blocking_defaults_true(self):
        result = R.import_findings(self.data, [self._finding()])
        self.assertTrue(result["imported"][0]["blocking"])
        with self.assertRaises(ValueError):
            R.build_baseline(self.data, decision_id="dec-1", confirmed_by="user",
                             require_independent_review=True)

    def test_duplicate_import_upgrades_strength(self):
        R.import_findings(self.data, [self._finding(blocking=False, severity="low")])
        result = R.import_findings(self.data, [self._finding(blocking=True,
                                                             severity="critical")])
        self.assertEqual(result["imported"], [])
        self.assertEqual(len(result["upgraded"]), 1)
        row = self.data["adversarial"][0]
        self.assertTrue(row["blocking"])
        self.assertEqual(row["severity"], "critical")
        with self.assertRaises(ValueError):
            R.build_baseline(self.data, decision_id="dec-1", confirmed_by="user",
                             require_independent_review=True)

    def test_blocking_cannot_import_closed_without_attribution(self):
        with self.assertRaises(ValueError):
            R.import_findings(self.data, [self._finding(
                blocking=True, status="closed", resolution="fixed")])

    def test_blocking_can_import_closed_with_attribution(self):
        result = R.import_findings(self.data, [self._finding(
            blocking=True, status="closed", resolution="fixed",
            closed_by="testing-acceptance-adversary")])
        self.assertEqual(result["summary"]["blocking_open"], 0)
        R.build_baseline(self.data, decision_id="dec-1", confirmed_by="user",
                         require_independent_review=True)

    def test_finding_must_link_to_independent_review(self):
        weak = R.add_review(self.data, role="someone", independent=False)
        R.import_findings(self.data, [self._finding(review_id=weak["id"],
                                                    blocking=False)])
        with self.assertRaises(ValueError):
            R.build_baseline(self.data, decision_id="dec-1", confirmed_by="user",
                             require_independent_review=True)
        R.build_baseline(self.data, decision_id="dec-1", confirmed_by="user")
        problems = R.verify(self.data, require_independent_review=True)
        self.assertTrue(any("non-independent review" in p for p in problems))

    def test_role_must_match_review(self):
        R.import_findings(self.data, [self._finding(role="different-role",
                                                    blocking=False)])
        with self.assertRaises(ValueError):
            R.build_baseline(self.data, decision_id="dec-1", confirmed_by="user",
                             require_independent_review=True)
        R.build_baseline(self.data, decision_id="dec-1", confirmed_by="user")
        problems = R.verify(self.data, require_independent_review=True)
        self.assertTrue(any("role" in p and "!=" in p for p in problems))

    def test_duplicate_ids_rejected(self):
        R.import_findings(self.data, [self._finding(id="F1")])
        with self.assertRaises(ValueError):
            R.import_findings(self.data, [self._finding(id="F1", text="different")])
        with self.assertRaises(ValueError):
            R.add_requirement(self.data, statement="dup", source="user_input",
                              rid="REQ-1")


if __name__ == "__main__":
    unittest.main()
