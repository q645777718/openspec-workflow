"""intent-v2 dataset / runner / scorer honesty tests.

These tests use synthetic datasets and fake model commands. They never call a
real model and never claim an intent-recognition pass.
"""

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
REAL = os.path.join(ROOT, "eval", "intent", "datasets", "intent-v2")
sys.path.insert(0, RUNNER)
import intent_dataset as DS  # noqa: E402
import intent_score as SC  # noqa: E402
import run_blind as RB  # noqa: E402


def sha256(path):
    import hashlib
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def make_dataset(tmp, cases, split="dev", labels_json=None, inputs=None):
    base = os.path.join(tmp, "dataset")
    os.makedirs(os.path.join(base, split, "inputs"), exist_ok=True)
    for case in cases:
        cid = case["case_id"]
        text = (inputs or {}).get(cid, f"# {cid}\n\nrequirement {cid}\n")
        with open(os.path.join(base, split, "inputs", f"{cid}.md"), "w", encoding="utf-8") as fh:
            fh.write(text)
    labels_path = os.path.join(base, split, "labels.json")
    payload = labels_json if labels_json is not None else {
        "dataset_version": "intent-v2", "split": split,
        "cases": {c["case_id"]: c for c in cases},
    }
    with open(labels_path, "w", encoding="utf-8") as fh:
        fh.write(payload if isinstance(payload, str) else
                 json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    index = {}
    for case in cases:
        cid = case["case_id"]
        p = os.path.join(base, split, "inputs", f"{cid}.md")
        index[cid] = {
            "split": split, "category": case["category"],
            "risk_level": case["risk_level"],
            "input": f"{split}/inputs/{cid}.md",
            "input_sha256": sha256(p),
            "hard_fail_on_miss": case.get("hard_fail_on_miss") or [],
        }
    manifest = {
        "dataset_version": "intent-v2", "created": "2026-11-25",
        "status": "test", "statistical_power": "test",
        "categories": list(DS.CATEGORIES),
        "splits": {
            split: {
                "input_dir": f"{split}/inputs", "labels": f"{split}/labels.json",
                "labels_sha256": sha256(labels_path), "cases": sorted(index),
                "frozen": split == "holdout",
            }
        },
        "case_index": index,
        "label_isolation": "test",
    }
    with open(os.path.join(base, "manifest.json"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    return base


def label(cid="D01", category="high-risk-authz-security-migration", risk="high",
          hard_fail=True, split="dev"):
    return {
        "case_id": cid, "split": split, "dataset_version": "intent-v2",
        "category": category, "risk_level": risk,
        "goals": ["目标A"], "facts": ["事实A"], "constraints": ["约束A"],
        "non_goals": ["不做扩展"],
        "must_find": {
            "ambiguities": [],
            "assumptions": [],
            "risks": [{"id": "R1", "text": "风险A", "anchors": ["风险A"],
                       "severity": "high", "hard_fail": hard_fail}],
        },
        "acceptable_questions": [],
        "must_not_expand": [{"id": "X1", "text": "不要扩展", "anchors": ["扩展"]}],
        "acceptance_conditions": [{"id": "AC1", "text": "验收A", "anchors": ["验收A"]}],
        "test_dimensions": [{"dimension": "normal", "anchors": ["正常"]}],
        "expected": {"bucket": "problem-discovery", "risk_tier": "high",
                     "work_type": "new-change"},
        "annotation_source": "test", "review_status": "frozen",
        "answer_key_isolation": "test",
        "hard_fail_on_miss": ["R1"] if hard_fail else [],
    }


def good_output(include_risk=True):
    obj = {
        "bucket": "problem-discovery", "risk_tier": "high", "work_type": "new-change",
        "summary": "目标A 约束A 验收A",
        "facts_checked": ["事实A"], "questions": [], "assumptions": [],
        "risks": [], "acceptance": ["验收A"], "test_dimensions": ["正常"],
        "not_expanding": ["无（已核对：范围明确）"],
    }
    if include_risk:
        obj["risks"] = [{"text": "风险A", "evidence": "e"}]
    return "```json\n" + json.dumps(obj, ensure_ascii=False) + "\n```\n"


def write_runs(tmp, outputs, cases, model="fake-model"):
    runs = os.path.join(tmp, "runs")
    os.makedirs(runs, exist_ok=True)
    per_case = {}
    for case in cases:
        cid = case["case_id"]
        out = outputs.get(cid, "")
        with open(os.path.join(runs, f"{cid}.md"), "w", encoding="utf-8") as fh:
            fh.write(out)
        per_case[cid] = {
            "model": model, "prompt_version": "v2", "revision": "test",
            "prompt_sha256": "0" * 64, "status": "ok" if out.strip() else "empty",
            "output_sha256": sha256(os.path.join(runs, f"{cid}.md")),
            "duration_ms": 1, "exit_code": 0, "timed_out": False,
            "generated_at": "2026-11-25T00:00:00Z",
        }
    manifest = {
        "_meta": {
            "dataset": "intent-v2", "split": "dev", "model": model,
            "prompt_version": "v2", "prompt_sha256": "0" * 64, "revision": "test",
            "generated_at": "2026-11-25T00:00:00Z", "inputs_sha256": "0" * 64,
            "case_count": len(cases), "ok_count": len(cases), "empty_count": 0,
            "error_count": 0,
            "isolation": {"model_receives_labels": False, "runner_reads_labels": False},
        },
        "cases": per_case,
    }
    with open(os.path.join(runs, "manifest.json"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    return runs


def write_independence(tmp, same=False):
    path = os.path.join(tmp, "independence.json")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({
            "run_by": "runner", "scored_by": "runner" if same else "reviewer",
            "model_receives_labels": False, "scorer_reads_labels": True,
        }))
    return path


def write_human(tmp, verdicts):
    path = os.path.join(tmp, "scorecard.md")
    lines = ["| Case | Verdict | Basis |", "|---|---|---|"]
    for cid, verdict in verdicts.items():
        lines.append(f"| {cid} | {verdict} | test basis |")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return path


def fake_model_script(tmp, output):
    path = os.path.join(tmp, "model.py")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(
            "import sys\n"
            "sys.stdin.read()\n"
            f"sys.stdout.write({output!r})\n")
    return path


class DatasetTest(unittest.TestCase):
    def test_real_dataset_passes(self):
        problems, summary = DS.check_dataset(REAL)
        self.assertFalse(problems, problems)
        self.assertEqual(summary["dev"]["cases"], 8)
        self.assertEqual(summary["holdout"]["cases"], 9)

    def test_categories_cover_all_required(self):
        problems, _ = DS.check_dataset(REAL)
        self.assertFalse(problems)
        with open(os.path.join(REAL, "manifest.json"), encoding="utf-8") as fh:
            m = json.load(fh)
        self.assertEqual(set(m["categories"]), set(DS.CATEGORIES))

    def test_input_hash_drift_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds = os.path.join(tmp, "ds")
            shutil.copytree(REAL, ds)
            p = os.path.join(ds, "dev", "inputs", "D01.md")
            with open(p, "a", encoding="utf-8") as fh:
                fh.write("\nchanged\n")
            problems, _ = DS.check_dataset(ds)
            self.assertTrue(any("输入 hash" in x for x in problems), problems)

    def test_holdout_category_gap_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds = os.path.join(tmp, "ds")
            shutil.copytree(REAL, ds)
            lp = os.path.join(ds, "holdout", "labels.json")
            with open(lp, encoding="utf-8") as fh:
                data = json.load(fh)
            for c in data["cases"].values():
                c["category"] = "clear-direct"
            with open(lp, "w", encoding="utf-8") as fh:
                json.dump(data, fh, ensure_ascii=False, indent=2)
            problems, _ = DS.check_dataset(ds)
            # labels hash mismatch + missing categories
            self.assertTrue(any("类别覆盖缺" in x or "labels hash" in x for x in problems),
                            problems)

    def test_labels_must_not_live_in_input_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds = os.path.join(tmp, "ds")
            shutil.copytree(REAL, ds)
            shutil.copy(os.path.join(ds, "dev", "labels.json"),
                        os.path.join(ds, "dev", "inputs", "labels.json"))
            problems, _ = DS.check_dataset(ds)
            self.assertTrue(any("inputs 内不得出现" in x for x in problems), problems)


class RunnerIsolationTest(unittest.TestCase):
    def test_no_model_is_not_evaluated(self):
        keys = ("INTENT_MODEL_CMD", "INTENT_MODEL_ENDPOINT", "INTENT_MODEL_NAME")
        old = {k: os.environ.pop(k, None) for k in keys}
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = RB.main(["--dataset-dir", REAL, "--split", "dev",
                              "--runs-dir", os.path.join(tempfile.gettempdir(), "intent-never")])
        finally:
            for k, v in old.items():
                if v is not None:
                    os.environ[k] = v
        self.assertEqual(rc, 2)
        self.assertIn("NOT EVALUATED", buf.getvalue())

    def test_dry_run_does_not_need_model_and_does_not_print_labels(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label()
            ds = make_dataset(tmp, [case], labels_json={
                "dataset_version": "intent-v2", "split": "dev",
                "cases": {"D01": {**case, "notes": "SECRET_LABEL_TOKEN"}},
            })
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = RB.main(["--dataset-dir", ds, "--split", "dev", "--dry-run"])
            self.assertEqual(rc, 0)
            out = buf.getvalue()
            self.assertIn("【输入】", out)
            self.assertNotIn("SECRET_LABEL_TOKEN", out)

    def test_runner_never_reads_labels(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label()
            ds = make_dataset(tmp, [case], labels_json="{invalid json")
            model = fake_model_script(tmp, good_output())
            runs = os.path.join(tmp, "runs")
            env = {"INTENT_MODEL_CMD": f"{sys.executable} {model}",
                   "INTENT_MODEL_ENDPOINT": "", "INTENT_MODEL_NAME": "fake"}
            old = {k: os.environ.get(k) for k in env}
            os.environ.update(env)
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    rc = RB.main(["--dataset-dir", ds, "--split", "dev",
                                  "--runs-dir", runs])
            finally:
                for k, v in old.items():
                    if v is None:
                        os.environ.pop(k, None)
                    else:
                        os.environ[k] = v
            self.assertEqual(rc, 0)
            self.assertTrue(os.path.isfile(os.path.join(runs, "D01.md")))
            # The scorer must fail closed on the invalid labels, proving the
            # runner did not need them.
            with self.assertRaises(ValueError):
                DS.load_labels(ds, "dev")

    def test_empty_output_is_recorded_and_not_silently_dropped(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label()
            ds = make_dataset(tmp, [case])
            model = fake_model_script(tmp, "")
            runs = os.path.join(tmp, "runs")
            keys = ("INTENT_MODEL_CMD", "INTENT_MODEL_ENDPOINT", "INTENT_MODEL_NAME")
            old = {k: os.environ.pop(k, None) for k in keys}
            os.environ["INTENT_MODEL_CMD"] = f"{sys.executable} {model}"
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    rc = RB.main(["--dataset-dir", ds, "--split", "dev",
                                  "--runs-dir", runs])
            finally:
                for k, v in old.items():
                    if v is not None:
                        os.environ[k] = v
            self.assertEqual(rc, 1)
            with open(os.path.join(runs, "manifest.json"), encoding="utf-8") as fh:
                m = json.load(fh)
            self.assertEqual(m["cases"]["D01"]["status"], "empty")
            self.assertEqual(m["_meta"]["empty_count"], 1)


class ScorerHonestyTest(unittest.TestCase):
    def test_missing_independence_is_not_evaluated(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label(hard_fail=False)
            ds = make_dataset(tmp, [case])
            runs = write_runs(tmp, {"D01": good_output()}, [case])
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS)
            self.assertEqual(report["status"], "NOT EVALUATED")
            self.assertIn("独立性", report["reason"])
            self.assertIsNotNone(report["metrics"]["risk_identification"])

    def test_same_runner_and_scorer_is_not_independent(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label(hard_fail=False)
            ds = make_dataset(tmp, [case])
            runs = write_runs(tmp, {"D01": good_output()}, [case])
            ind = write_independence(tmp, same=True)
            human = write_human(tmp, {"D01": "PASS"})
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                                     human_scorecard=human, independence_path=ind)
            self.assertEqual(report["status"], "NOT EVALUATED")
            self.assertIn("run_by == scored_by", report["reason"])

    def test_hard_fail_cannot_be_offset_by_human_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label(hard_fail=True)
            ds = make_dataset(tmp, [case])
            runs = write_runs(tmp, {"D01": good_output(include_risk=False)}, [case])
            ind = write_independence(tmp)
            human = write_human(tmp, {"D01": "PASS"})
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                                     human_scorecard=human, independence_path=ind)
            self.assertEqual(report["status"], "EVALUATED")
            self.assertEqual(report["verdict"], "FAIL")
            self.assertEqual(report["cases"]["D01"]["verdict"], "FAIL")
            self.assertIn("R1", report["cases"]["D01"]["hard_fail_misses"])

    def test_missing_outputs_are_not_evaluated(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label(hard_fail=False)
            ds = make_dataset(tmp, [case])
            runs = write_runs(tmp, {}, [case])
            ind = write_independence(tmp)
            human = write_human(tmp, {"D01": "PASS"})
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                                     human_scorecard=human, independence_path=ind)
            self.assertEqual(report["status"], "NOT EVALUATED")
            self.assertEqual(report["case_counts"]["missing_output"], 1)

    def test_partial_human_scorecard_is_not_evaluated(self):
        with tempfile.TemporaryDirectory() as tmp:
            c1 = label("D01", hard_fail=False)
            c2 = label("D02", hard_fail=False)
            ds = make_dataset(tmp, [c1, c2])
            runs = write_runs(tmp, {"D01": good_output(), "D02": good_output()}, [c1, c2])
            ind = write_independence(tmp)
            human = write_human(tmp, {"D01": "PASS"})
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                                     human_scorecard=human, independence_path=ind)
            self.assertEqual(report["status"], "NOT EVALUATED")
            self.assertIn("覆盖全部案例", report["reason"])

    def test_partial_missing_output_is_partially_evaluated(self):
        with tempfile.TemporaryDirectory() as tmp:
            c1 = label("D01", hard_fail=False)
            c2 = label("D02", hard_fail=False)
            ds = make_dataset(tmp, [c1, c2])
            runs = write_runs(tmp, {"D01": good_output()}, [c1, c2])
            ind = write_independence(tmp)
            human = write_human(tmp, {"D01": "PASS", "D02": "PASS"})
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                                     human_scorecard=human, independence_path=ind)
            self.assertEqual(report["status"], "PARTIALLY EVALUATED")
            self.assertEqual(report["verdict"], "NOT EVALUATED")
            self.assertEqual(report["case_counts"]["missing_output"], 1)

    def test_repo_answerable_question_is_penalised(self):
        lab = label("D01", category="repo-fact-required", risk="low", hard_fail=False)
        lab["facts"] = ["verify.py 子命令"]
        lab["acceptable_questions"] = []
        out = {
            "bucket": "problem-discovery", "risk_tier": "high", "work_type": "new-change",
            "summary": "目标A 约束A 验收A", "facts_checked": [],
            "questions": [{"text": "verify.py 有哪些子命令？", "impact": "business",
                           "recommended": "读仓库"}],
            "assumptions": [], "risks": [], "acceptance": ["验收A"],
            "test_dimensions": ["正常"], "not_expanding": ["无"],
        }
        result = SC.score_case(lab, "```json\n" + json.dumps(out) + "\n```",
                               SC.DEFAULT_THRESHOLDS)
        self.assertEqual(result["scores"]["self_answerable_questions"], 1)
        self.assertEqual(result["verdict"], "FAIL")

    def test_uncalibrated_judge_is_assistive_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label(hard_fail=False)
            ds = make_dataset(tmp, [case])
            runs = write_runs(tmp, {"D01": good_output()}, [case])
            ind = write_independence(tmp)
            judge = fake_model_script(tmp, good_output())
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                                     judge_cmd=f"{sys.executable} {judge}",
                                     independence_path=ind)
            self.assertEqual(report["status"], "NOT EVALUATED")
            self.assertEqual(report["judge"]["status"], "uncalibrated")
            self.assertFalse(report["judge"]["independent"])

    def test_calibration_can_compute_agreement_from_human_and_judge_maps(self):
        with tempfile.TemporaryDirectory() as tmp:
            cal = os.path.join(tmp, "cal.json")
            human = {f"D0{i}": "PASS" for i in range(1, 7)}
            judge = dict(human)
            judge["D06"] = "FAIL"  # 5/6 agreement
            with open(cal, "w", encoding="utf-8") as fh:
                json.dump({"human_reference": "human-1", "human": human,
                           "judge": judge}, fh)
            status = SC.calibration_status(cal, min_agreement=0.7, min_sample=5)
            self.assertEqual(status["computed_from"], "human-vs-judge")
            self.assertEqual(status["sample_size"], 6)
            self.assertAlmostEqual(status["agreement"], 0.8333, places=4)
            self.assertEqual(status["status"], "calibrated")

    def test_calibrated_judge_can_evaluate_but_hard_fail_still_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label(hard_fail=True)
            ds = make_dataset(tmp, [case])
            runs = write_runs(tmp, {"D01": good_output(include_risk=False)}, [case])
            ind = write_independence(tmp)
            judge = fake_model_script(tmp, "```json\n{\"verdict\":\"PASS\",\"scores\":{},\"basis\":\"x\"}\n```\n")
            cal = os.path.join(tmp, "cal.json")
            with open(cal, "w", encoding="utf-8") as fh:
                json.dump({"agreement": 0.9, "sample_size": 10,
                           "human_reference": "human-1"}, fh)
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                                     judge_cmd=f"{sys.executable} {judge}",
                                     calibration=cal, independence_path=ind)
            self.assertEqual(report["status"], "EVALUATED")
            self.assertEqual(report["judge"]["status"], "calibrated")
            self.assertEqual(report["verdict"], "FAIL")

    def test_metrics_aggregate_by_category_and_risk(self):
        with tempfile.TemporaryDirectory() as tmp:
            c1 = label("D01", category="clear-direct", risk="low", hard_fail=False)
            c2 = label("D02", category="concurrency-async-distributed", risk="high",
                       hard_fail=False)
            ds = make_dataset(tmp, [c1, c2])
            runs = write_runs(tmp, {"D01": good_output(), "D02": good_output()}, [c1, c2])
            ind = write_independence(tmp)
            human = write_human(tmp, {"D01": "PASS", "D02": "PASS"})
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                                     human_scorecard=human, independence_path=ind)
            self.assertEqual(report["status"], "EVALUATED")
            self.assertEqual(report["verdict"], "PASS")
            self.assertIn("clear-direct", report["by_category"])
            self.assertIn("concurrency-async-distributed", report["by_category"])
            self.assertIn("low", report["by_risk"])
            self.assertIn("high", report["by_risk"])
            self.assertEqual(report["metrics"]["goal_constraint_understanding"], 1.0)
            self.assertNotIn("overall_score", report)

    def test_unparseable_output_is_separately_counted(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label(hard_fail=False)
            ds = make_dataset(tmp, [case])
            runs = write_runs(tmp, {"D01": "not json at all"}, [case])
            ind = write_independence(tmp)
            human = write_human(tmp, {"D01": "PASS"})
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                                     human_scorecard=human, independence_path=ind)
            self.assertEqual(report["status"], "NOT EVALUATED")
            self.assertEqual(report["case_counts"]["unparseable"], 1)
            self.assertIn("D01", report["unparseable_cases"])

    def test_compare_reports_improvements_and_regressions(self):
        baseline = {"status": "EVALUATED", "cases": {"D01": {"verdict": "FAIL"}},
                    "metrics": {"risk_identification": 0.2}, "failed_cases": ["D01"]}
        candidate = {"status": "EVALUATED", "cases": {"D01": {"verdict": "PASS"}},
                     "metrics": {"risk_identification": 1.0}, "failed_cases": []}
        out = SC.compare_reports(baseline, candidate)
        self.assertEqual(out["improved_cases"], ["D01"])
        self.assertEqual(out["regressed_cases"], [])
        self.assertGreater(out["metric_delta"]["risk_identification"], 0)
        out2 = SC.compare_reports(candidate, baseline)
        self.assertEqual(out2["regressed_cases"], ["D01"])


if __name__ == "__main__":
    unittest.main()
