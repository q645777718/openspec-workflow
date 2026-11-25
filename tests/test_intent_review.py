"""Independent label-review / anonymous-scoring packet tests (no model calls)."""

from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RUNNER = os.path.join(ROOT, "eval", "intent", "runner")
sys.path.insert(0, RUNNER)
sys.path.insert(0, os.path.dirname(__file__))
import intent_dataset as DS  # noqa: E402
import intent_review as RV  # noqa: E402
import test_intent_eval_v2 as base  # noqa: E402


def write_review(tmp, cases, reviewer="reviewer-1", decision="approve", drop=None,
                 bad_hash=False, reject=None):
    review = {
        "dataset_version": "intent-v2",
        "split": "dev",
        "label_review_version": RV.LABEL_REVIEW_VERSION,
        "reviewer": reviewer,
        "reviewed_at": "2026-11-25T00:00:00Z",
        "cases": {},
    }
    for case in cases:
        cid = case["case_id"]
        if cid == drop:
            continue
        fp = RV.label_fingerprint(case)
        if bad_hash:
            fp = "0" * 64
        review["cases"][cid] = {
            "decision": "reject" if cid == reject else decision,
            "label_sha256": fp,
            "notes": "",
        }
    path = os.path.join(tmp, "review.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(review, fh)
    return path


class LabelReviewTest(unittest.TestCase):
    def test_packet_has_no_model_output_or_runner(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = base.label(hard_fail=False)
            ds = base.make_dataset(tmp, [case], approved=False)
            out = os.path.join(tmp, "packet")
            meta = RV.make_label_packet(ds, "dev", out)
            self.assertEqual(meta["kind"], "label-review-packet")
            self.assertFalse(meta["contains_model_output"])
            self.assertFalse(meta["contains_runner"])
            for name in ("inputs/D01.md", "candidate-labels.json",
                         "label-definitions.md", "review-sheet.md",
                         "review-template.json"):
                self.assertTrue(os.path.isfile(os.path.join(out, name)), name)
            with open(os.path.join(out, "candidate-labels.json"), encoding="utf-8") as fh:
                blob = fh.read()
            self.assertNotIn("model", blob.lower())
            self.assertNotIn("runs", blob.lower())

    def test_import_requires_independent_reviewer(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = base.label(hard_fail=False, review_status="draft",
                              reviewer=None, reviewed_at=None)
            ds = base.make_dataset(tmp, [case], approved=False)
            review = write_review(tmp, [case], reviewer="runner-1")
            result = RV.import_labels(ds, "dev", review, "runner-1", apply=True)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(any("runner" in p for p in result["problems"]))
            # 未写入
            labels = DS.load_labels(ds, "dev")
            self.assertEqual(labels["D01"]["review_status"], "draft")

    def test_import_rejects_hash_mismatch_missing_and_reject(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = base.label(hard_fail=False, review_status="draft",
                              reviewer=None, reviewed_at=None)
            ds = base.make_dataset(tmp, [case], approved=False)
            for review in (
                    write_review(tmp, [case], bad_hash=True),
                    write_review(tmp, [case], drop="D01"),
                    write_review(tmp, [case], reject="D01")):
                result = RV.import_labels(ds, "dev", review, "runner-1")
                self.assertEqual(result["status"], "BLOCKED")

    def test_import_dry_run_does_not_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = base.label(hard_fail=False, review_status="draft",
                              reviewer=None, reviewed_at=None)
            ds = base.make_dataset(tmp, [case], approved=False)
            review = write_review(tmp, [case])
            result = RV.import_labels(ds, "dev", review, "runner-1", apply=False)
            self.assertEqual(result["status"], "VALID")
            self.assertFalse(result["applied"])
            self.assertEqual(DS.load_labels(ds, "dev")["D01"]["review_status"],
                             "draft")

    def test_import_apply_marks_approved_with_independent_reviewer(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = base.label(hard_fail=False, review_status="draft",
                              reviewer=None, reviewed_at=None)
            ds = base.make_dataset(tmp, [case], approved=False)
            review = write_review(tmp, [case], reviewer="human-2")
            result = RV.import_labels(ds, "dev", review, "runner-1", apply=True)
            self.assertEqual(result["status"], "APPLIED")
            labels = DS.load_labels(ds, "dev")
            self.assertEqual(labels["D01"]["review_status"], "approved")
            self.assertEqual(labels["D01"]["reviewer"], "human-2")
            elig = DS.label_eligibility(ds, "dev")
            self.assertTrue(elig["eligible"], elig["problems"])


class ScoringPacketTest(unittest.TestCase):
    def _ready(self, tmp, approved=True):
        cases = [base.label("D01", hard_fail=False),
                 base.label("D02", hard_fail=False)]
        ds = base.make_dataset(tmp, cases, approved=approved)
        runs = base.write_runs(tmp, {"D01": base.good_output(),
                                     "D02": base.good_output()}, cases,
                               isolation_verified=True)
        return ds, runs, cases

    def test_packet_is_anonymous_and_mapping_is_separate(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds, runs, _ = self._ready(tmp)
            out = os.path.join(tmp, "packet")
            mapping = os.path.join(tmp, "owner", "mapping.json")
            meta = RV.make_scoring_packet(ds, "dev", runs, out, mapping, seed=7)
            self.assertFalse(meta["contains_labels"])
            self.assertFalse(meta["contains_model_identity"])
            with open(os.path.join(out, "packet-manifest.json"), encoding="utf-8") as fh:
                blob = fh.read()
            self.assertNotIn("D01", blob)
            self.assertNotIn("fake-model", blob)
            with open(mapping, encoding="utf-8") as fh:
                owner = json.load(fh)
            self.assertEqual(set(owner["map"].values()), {"D01", "D02"})
            self.assertTrue(os.path.isdir(os.path.join(out, "items")))

    def test_packet_strips_input_header_and_redacts_echoed_case_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = base.label("D01", hard_fail=False)
            ds = base.make_dataset(tmp, [case], inputs={
                "D01": "# Intent Input D01\n\n需求正文\n"})
            runs = base.write_runs(tmp, {"D01": "我看到了 D01 这个 ID\n"}, [case])
            out = os.path.join(tmp, "packet")
            mapping = os.path.join(tmp, "mapping.json")
            meta = RV.make_scoring_packet(ds, "dev", runs, out, mapping, seed=9)
            self.assertEqual(meta["items"][0]["redacted_case_id_occurrences"], 1)
            item = os.path.join(out, "items",
                                meta["items"][0]["anon_id"] + ".md")
            with open(item, encoding="utf-8") as fh:
                text = fh.read()
            self.assertNotIn("Intent Input D01", text)
            self.assertNotIn("D01", text)
            self.assertIn("[CASE-ID-REDACTED]", text)

    def test_import_scores_blocked_when_labels_draft(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds, runs, _ = self._ready(tmp, approved=False)
            out = os.path.join(tmp, "packet")
            mapping = os.path.join(tmp, "mapping.json")
            meta = RV.make_scoring_packet(ds, "dev", runs, out, mapping, seed=1)
            with open(mapping, encoding="utf-8") as fh:
                owner = json.load(fh)
            scores = {
                "packet_id": meta["packet_id"],
                "rubric_version": meta["rubric_version"],
                "scorer": "human-2",
                "scored_at": "2026-11-25T00:00:00Z",
                "scores": {a: {"verdict": "PASS", "basis": "b"}
                           for a in owner["map"]},
            }
            sp = os.path.join(tmp, "scores.json")
            with open(sp, "w") as fh:
                    json.dump(scores, fh)
            result = RV.import_scores(ds, "dev", out, sp, mapping, "runner-1",
                                      out_dir=os.path.join(tmp, "imported"))
            self.assertEqual(result["status"], "BLOCKED")
            self.assertFalse(os.path.exists(os.path.join(
                tmp, "imported", "human-scorecard.md")))

    def test_import_scores_success_and_scorer_equals_runner(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds, runs, _ = self._ready(tmp)
            out = os.path.join(tmp, "packet")
            mapping = os.path.join(tmp, "mapping.json")
            meta = RV.make_scoring_packet(ds, "dev", runs, out, mapping, seed=2)
            with open(mapping, encoding="utf-8") as fh:
                owner = json.load(fh)
            for scorer, expected_status, expected_indep in (
                    ("human-2", "IMPORTED", "VERIFIED"),
                    ("test-runner", "BLOCKED", "INDEPENDENT_SCORING_NOT_VERIFIED")):
                scores = {
                    "packet_id": meta["packet_id"],
                    "rubric_version": meta["rubric_version"],
                    "scorer": scorer,
                    "scored_at": "2026-11-25T00:00:00Z",
                    "scores": {a: {"verdict": "PASS", "basis": "b"}
                               for a in owner["map"]},
                }
                sp = os.path.join(tmp, f"scores-{scorer}.json")
                with open(sp, "w") as fh:
                    json.dump(scores, fh)
                result = RV.import_scores(ds, "dev", out, sp, mapping, "test-runner",
                                          out_dir=os.path.join(tmp, f"imp-{scorer}"),
                                          runs_dir=runs)
                self.assertEqual(result["status"], expected_status)
                self.assertEqual(result["independent_scoring"], expected_indep)
                self.assertEqual(result["rubric_version"], meta["rubric_version"])
                self.assertIn("label_rubric_comparison", result)

    def test_import_scores_detects_missing_item_and_disagreement(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds, runs, _ = self._ready(tmp)
            out = os.path.join(tmp, "packet")
            mapping = os.path.join(tmp, "mapping.json")
            meta = RV.make_scoring_packet(ds, "dev", runs, out, mapping, seed=3)
            with open(mapping, encoding="utf-8") as fh:
                owner = json.load(fh)
            anons = list(owner["map"])
            scores = {
                "packet_id": meta["packet_id"],
                "rubric_version": meta["rubric_version"],
                "scorer": "human-2",
                "scored_at": "2026-11-25T00:00:00Z",
                "scores": {anons[0]: {"verdict": "PASS", "basis": "b"}},
            }
            sp = os.path.join(tmp, "scores.json")
            with open(sp, "w") as fh:
                    json.dump(scores, fh)
            result = RV.import_scores(ds, "dev", out, sp, mapping, "runner-1")
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(any("缺样本" in p for p in result["problems"]))

            ref = os.path.join(tmp, "ref.md")
            with open(ref, "w") as fh:
                fh.write("| Case | Verdict |\n|---|---|\n| D01 | FAIL |\n| D02 | PASS |\n")
            scores["scores"] = {a: {"verdict": "PASS", "basis": "b"} for a in anons}
            with open(sp, "w") as fh:
                    json.dump(scores, fh)
            result = RV.import_scores(ds, "dev", out, sp, mapping, "runner-1",
                                      reference_scorecard=ref)
            self.assertEqual(result["status"], "IMPORTED")
            self.assertEqual(len(result["disagreements"]), 1)


if __name__ == "__main__":
    unittest.main()
