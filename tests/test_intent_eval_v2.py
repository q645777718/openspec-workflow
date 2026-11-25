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
REAL_V3 = os.path.join(ROOT, "eval", "intent", "datasets", "intent-v3")
V2_HOLDOUT_LABELS_SHA = "a2272fcc0f0b05f3cad866f94767e295748534512b53725d0f54056d5e564c58"
sys.path.insert(0, RUNNER)
import intent_dataset as DS  # noqa: E402
import intent_score as SC  # noqa: E402
import intent_status as ST  # noqa: E402
import run_blind as RB  # noqa: E402


def sha256(path):
    import hashlib
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def make_dataset(tmp, cases, split="dev", labels_json=None, inputs=None,
                 approved=True):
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
                "labels_review_status": "approved" if approved else "draft",
                "labels_reviewer": "human-reviewer-1" if approved else None,
                "labels_reviewed_at": ("2026-11-25T00:00:00Z" if approved else None),
            }
        },
        "case_index": index,
        "label_isolation": "test",
    }
    with open(os.path.join(base, "manifest.json"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    return base


def label(cid="D01", category="high-risk-authz-security-migration", risk="high",
          hard_fail=True, split="dev", review_status="approved",
          reviewer="human-reviewer-1", reviewed_at="2026-11-25T00:00:00Z"):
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
        "annotation_source": "test", "review_status": review_status,
        "reviewer": reviewer, "reviewed_at": reviewed_at,
        "writer": "test-writer", "source": "test-fixture",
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


def write_runs(tmp, outputs, cases, model="fake-model", split=None,
               isolation_verified=True, inputs_sha=None, case_filter=None,
               subset=False, dataset_case_count=None):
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
            "isolation_status": "VERIFIED" if isolation_verified else "NOT VERIFIED",
        }
    if split is None:
        split = cases[0].get("split", "dev") if cases else "dev"
    if inputs_sha is None:
        default_inputs = {c["case_id"]: f"# {c['case_id']}\n\nrequirement {c['case_id']}\n"
                          for c in cases}
        inputs_sha = DS.aggregate_inputs_hash(default_inputs)
    manifest = {
        "_meta": {
            "dataset": "intent-v2", "split": split, "model": model,
            "prompt_version": "v2", "prompt_sha256": "0" * 64, "revision": "test",
            "generated_at": "2026-11-25T00:00:00Z", "inputs_sha256": inputs_sha,
            "case_count": len(cases), "ok_count": len(cases), "empty_count": 0,
            "error_count": 0,
            "dataset_case_count": dataset_case_count if dataset_case_count is not None
            else len(cases),
            "case_filter": case_filter or sorted(per_case),
            "subset": subset,
            "run_by": "test-runner",
            "isolation": {
                "model_receives_labels": False, "runner_reads_labels": False,
                "independence_status": "VERIFIED" if isolation_verified else "NOT VERIFIED",
                "method": "test",
                "probe": {
                    "relative_reads_blocked": bool(isolation_verified),
                    "absolute_reads_blocked": bool(isolation_verified),
                },
                "limitations": [] if isolation_verified else ["test: 隔离未验证"],
            },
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

    def test_v2_holdout_labels_are_byte_unchanged(self):
        path = os.path.join(REAL, "holdout", "labels.json")
        self.assertEqual(sha256(path), V2_HOLDOUT_LABELS_SHA)

    def test_real_v2_labels_are_not_eligible(self):
        elig = DS.label_eligibility(REAL, "holdout")
        self.assertFalse(elig["eligible"])
        self.assertEqual(elig["status"], "not_approved")
        self.assertTrue(any("review_status" in p for p in elig["problems"]))
        self.assertTrue(any("reviewer" in p for p in elig["problems"]))

    def test_v3_dataset_is_structurally_valid(self):
        problems, summary = DS.check_dataset(REAL_V3)
        self.assertFalse(problems, problems)
        self.assertEqual(summary["dev"]["cases"], 3)
        self.assertEqual(summary["holdout"]["cases"], 9)
        self.assertIn("non-functional-requirements",
                      summary["holdout"]["categories"])
        self.assertEqual(summary["holdout"]["labels_review_status"], "approved")
        self.assertEqual(summary["dev"]["labels_review_status"], "draft")

    def test_v3_holdout_labels_are_approved(self):
        elig = DS.label_eligibility(REAL_V3, "holdout")
        self.assertTrue(elig["eligible"], elig["problems"])
        self.assertEqual(len(elig["approved_cases"]), 9)
        self.assertEqual(elig["not_approved_cases"], [])
        dev = DS.label_eligibility(REAL_V3, "dev")
        self.assertFalse(dev["eligible"])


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

    def test_worker_cwd_contains_only_prompt_and_relative_labels_are_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label(hard_fail=False)
            ds = make_dataset(tmp, [case])
            label_abs = os.path.join(ds, "dev", "labels.json")
            model = os.path.join(tmp, "probe_model.py")
            with open(model, "w", encoding="utf-8") as fh:
                fh.write(
                    "import json, os, sys\n"
                    "sys.stdin.read()\n"
                    "out = {'cwd_entries': sorted(os.listdir('.')),"
                    " 'relative_opened': False, 'absolute_opened': False}\n"
                    "try:\n"
                    "    with open('dev/labels.json', 'rb') as fh:\n"
                    "        fh.read(1)\n"
                    "    out['relative_opened'] = True\n"
                    "except OSError:\n"
                    "    pass\n"
                    "try:\n"
                    f"    with open({label_abs!r}, 'rb') as fh:\n"
                    "        fh.read(1)\n"
                    "    out['absolute_opened'] = True\n"
                    "except OSError:\n"
                    "    pass\n"
                    "print(json.dumps(out))\n")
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
            self.assertEqual(rc, 0)
            with open(os.path.join(runs, "D01.md"), encoding="utf-8") as fh:
                probed = json.load(fh)
            self.assertEqual(probed["cwd_entries"], ["prompt.txt"])
            self.assertFalse(probed["relative_opened"])
            self.assertTrue(probed["absolute_opened"],
                            "同一用户进程仍能读绝对路径 ⇒ 隔离不得标 VERIFIED")
            with open(os.path.join(runs, "manifest.json"), encoding="utf-8") as fh:
                m = json.load(fh)
            iso = m["_meta"]["isolation"]
            self.assertEqual(iso["independence_status"], "NOT VERIFIED")
            self.assertTrue(iso["probe"]["relative_reads_blocked"])
            self.assertFalse(iso["probe"]["absolute_reads_blocked"])
            self.assertFalse(iso["labels_copied_to_worker"])

    def test_isolation_probe_reports_not_verified_without_sandbox(self):
        label_path = os.path.join(REAL_V3, "holdout", "labels.json")
        probe = RB.probe_isolation(label_path)
        self.assertEqual(probe["independence_status"], "NOT VERIFIED")
        self.assertTrue(probe["relative_reads_blocked"])
        self.assertFalse(probe["absolute_reads_blocked"])
        self.assertTrue(probe["limitations"])

    def test_unknown_case_filter_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label()
            ds = make_dataset(tmp, [case])
            with contextlib.redirect_stderr(io.StringIO()):
                rc = RB.main(["--dataset-dir", ds, "--split", "dev", "--case", "Z99",
                              "--runs-dir", os.path.join(tmp, "runs")])
            self.assertEqual(rc, 2)

    def test_model_params_and_run_by_are_recorded(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label()
            ds = make_dataset(tmp, [case])
            model = fake_model_script(tmp, good_output())
            runs = os.path.join(tmp, "runs")
            keys = ("INTENT_MODEL_CMD", "INTENT_MODEL_ENDPOINT", "INTENT_MODEL_NAME",
                    "INTENT_MODEL_MAX_TOKENS", "INTENT_MODEL_TEMPERATURE", "INTENT_RUN_BY")
            old = {k: os.environ.pop(k, None) for k in keys}
            os.environ["INTENT_MODEL_CMD"] = f"{sys.executable} {model}"
            os.environ["INTENT_MODEL_MAX_TOKENS"] = "1234"
            os.environ["INTENT_MODEL_TEMPERATURE"] = "0.2"
            os.environ["INTENT_RUN_BY"] = "test-runner-1"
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
            with open(os.path.join(runs, "manifest.json"), encoding="utf-8") as fh:
                meta = json.load(fh)["_meta"]
            self.assertEqual(meta["model_params"]["max_tokens"], 1234)
            self.assertEqual(meta["model_params"]["temperature"], 0.2)
            self.assertEqual(meta["run_by"], "test-runner-1")


    def test_prompt_v2_strips_input_header(self):
        out = RB.prompt_v2("RUBRIC", "# Intent Input H01\n\n需求正文\n")
        self.assertNotIn("Intent Input H01", out)
        self.assertIn("需求正文", out)


class ScorerHonestyTest(unittest.TestCase):
    def test_blind_scoring_independence_is_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label(hard_fail=False)
            ds = make_dataset(tmp, [case])
            runs = write_runs(tmp, {"D01": good_output()}, [case])
            ind = os.path.join(tmp, "ind-blind.json")
            with open(ind, "w", encoding="utf-8") as fh:
                json.dump({"run_by": "runner", "scored_by": "human-2",
                           "model_receives_labels": False,
                           "scorer_reads_labels": False,
                           "blind_scoring": True, "owner_unblinds": True}, fh)
            human = write_human(tmp, {"D01": "PASS"})
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                                     human_scorecard=human, independence_path=ind)
            self.assertTrue(report["isolation"]["independent"])
            self.assertEqual(report["status"], "EVALUATED")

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

    def test_subset_run_cannot_produce_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            c1 = label("D01", hard_fail=False)
            c2 = label("D02", hard_fail=False)
            ds = make_dataset(tmp, [c1, c2])
            runs = write_runs(tmp, {"D01": good_output()}, [c1], split="dev",
                              case_filter=["D01"], subset=True,
                              dataset_case_count=2,
                              inputs_sha=DS.aggregate_inputs_hash({
                                  "D01": "# D01\n\nrequirement D01\n",
                                  "D02": "# D02\n\nrequirement D02\n",
                              }))
            ind = write_independence(tmp)
            human = write_human(tmp, {"D01": "PASS", "D02": "PASS"})
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                                     human_scorecard=human, independence_path=ind)
            self.assertEqual(report["run_subset"]["subset"], True)
            self.assertEqual(report["status"], "PARTIALLY EVALUATED")
            self.assertNotEqual(report["verdict"], "PASS")
            self.assertEqual(report["case_counts"]["missing_output"], 1)

    def test_draft_labels_cannot_be_evaluated_even_with_full_pass_scorecard(self):
        with tempfile.TemporaryDirectory() as tmp:
            draft = label(hard_fail=False, review_status="draft",
                          reviewer=None, reviewed_at=None)
            ds = make_dataset(tmp, [draft], approved=False)
            runs = write_runs(tmp, {"D01": good_output()}, [draft])
            ind = write_independence(tmp)
            human = write_human(tmp, {"D01": "PASS"})
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                                     human_scorecard=human, independence_path=ind)
            self.assertEqual(report["status"], "NOT EVALUATED")
            self.assertNotEqual(report["verdict"], "PASS")
            self.assertEqual(report["layers"]["label_eligibility"]["status"],
                             "NOT ELIGIBLE")
            self.assertIn("标签未审核通过", report["reason"])
            self.assertEqual(report["case_counts"]["passed"], 0)
            self.assertEqual(report["case_counts"]["diagnostic_passed"], 1)
            self.assertEqual(report["cases"]["D01"]["verdict"], "NOT EVALUATED")
            self.assertEqual(report["cases"]["D01"]["diagnostic_verdict"], "PASS")

    def test_missing_reviewer_or_timestamp_blocks_evaluation(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label(hard_fail=False, reviewer=None)
            ds = make_dataset(tmp, [case])
            runs = write_runs(tmp, {"D01": good_output()}, [case])
            ind = write_independence(tmp)
            human = write_human(tmp, {"D01": "PASS"})
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                                     human_scorecard=human, independence_path=ind)
            self.assertEqual(report["status"], "NOT EVALUATED")
            self.assertTrue(any("reviewer" in p
                                for p in report["label_eligibility"]["problems"]))

    def test_duplicate_case_ids_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label(hard_fail=False)
            ds = make_dataset(tmp, [case])
            labels_path = os.path.join(ds, "dev", "labels.json")
            case_json = json.dumps(case, ensure_ascii=False)
            raw = ('{"dataset_version":"intent-v2","split":"dev","cases":{'
                   f'"D01":{case_json},"D01":{case_json}' '}}')
            with open(labels_path, "w", encoding="utf-8") as fh:
                fh.write(raw)
            with self.assertRaises(ValueError) as ctx:
                DS.load_labels(ds, "dev")
            self.assertIn("重复键", str(ctx.exception))

    def test_input_hash_mismatch_blocks_evaluation(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label(hard_fail=False)
            ds = make_dataset(tmp, [case])
            runs = write_runs(tmp, {"D01": good_output()}, [case])
            ind = write_independence(tmp)
            human = write_human(tmp, {"D01": "PASS"})
            with open(os.path.join(ds, "dev", "inputs", "D01.md"), "a",
                      encoding="utf-8") as fh:
                fh.write("\nchanged\n")
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                                     human_scorecard=human, independence_path=ind)
            self.assertEqual(report["status"], "NOT EVALUATED")
            self.assertTrue(any("输入 hash" in p
                                for p in report["label_eligibility"]["problems"]))

    def test_run_manifest_inputs_hash_mismatch_blocks_evaluation(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label(hard_fail=False)
            ds = make_dataset(tmp, [case])
            runs = write_runs(tmp, {"D01": good_output()}, [case],
                              inputs_sha="0" * 64)
            ind = write_independence(tmp)
            human = write_human(tmp, {"D01": "PASS"})
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                                     human_scorecard=human, independence_path=ind)
            self.assertEqual(report["status"], "NOT EVALUATED")
            self.assertTrue(any("inputs_sha256" in p
                                for p in report["run_manifest_problems"]))

    def test_output_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label(hard_fail=False)
            ds = make_dataset(tmp, [case])
            runs = write_runs(tmp, {"D01": good_output()}, [case])
            with open(os.path.join(runs, "D01.md"), "a", encoding="utf-8") as fh:
                fh.write("\nappended\n")
            ind = write_independence(tmp)
            human = write_human(tmp, {"D01": "PASS"})
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                                     human_scorecard=human, independence_path=ind)
            self.assertEqual(report["status"], "NOT EVALUATED")
            self.assertTrue(any("输出文件 hash" in p
                                for p in report["run_manifest_problems"]))

    def test_unverified_isolation_blocks_evaluation(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label(hard_fail=False)
            ds = make_dataset(tmp, [case])
            runs = write_runs(tmp, {"D01": good_output()}, [case],
                              isolation_verified=False)
            ind = write_independence(tmp)
            human = write_human(tmp, {"D01": "PASS"})
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                                     human_scorecard=human, independence_path=ind)
            self.assertEqual(report["status"], "NOT EVALUATED")
            self.assertFalse(report["isolation"]["verified"])
            self.assertIn("盲测隔离未验证", report["reason"])

    def test_real_v2_draft_holdout_full_scorecard_is_not_evaluated(self):
        """Regression: existing draft holdout labels + all-PASS scorecard must refuse PASS."""
        with tempfile.TemporaryDirectory() as tmp:
            labels = DS.load_labels(REAL, "holdout")
            inputs = DS.load_inputs(REAL, "holdout")
            cases = [labels[cid] for cid in sorted(labels)]
            runs = write_runs(tmp, {cid: good_output() for cid in labels}, cases,
                              split="holdout",
                              inputs_sha=DS.aggregate_inputs_hash(inputs))
            ind = write_independence(tmp)
            human = write_human(tmp, {cid: "PASS" for cid in labels})
            report = SC.build_report(REAL, "holdout", runs, SC.DEFAULT_THRESHOLDS,
                                     human_scorecard=human, independence_path=ind)
            self.assertEqual(report["status"], "NOT EVALUATED")
            self.assertNotEqual(report["verdict"], "PASS")
            self.assertEqual(report["layers"]["label_eligibility"]["status"],
                             "NOT ELIGIBLE")
            self.assertIn("review_status", " ".join(
                report["label_eligibility"]["problems"]))
            self.assertEqual(report["case_counts"]["scored"], 9)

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
        base = {"dataset": "intent-v2", "split": "dev", "status": "EVALUATED",
                "label_eligibility": {"status": "approved"},
                "isolation": {"verified": True},
                "cases": {"D01": {"verdict": "FAIL"}},
                "metrics": {"risk_identification": 0.2}, "failed_cases": ["D01"]}
        cand = {"dataset": "intent-v2", "split": "dev", "status": "EVALUATED",
                "label_eligibility": {"status": "approved"},
                "isolation": {"verified": True},
                "cases": {"D01": {"verdict": "PASS"}},
                "metrics": {"risk_identification": 1.0}, "failed_cases": []}
        out = SC.compare_reports(base, cand)
        self.assertEqual(out["comparison_status"], "EVALUATED")
        self.assertEqual(out["improved_cases"], ["D01"])
        self.assertEqual(out["regressed_cases"], [])
        self.assertGreater(out["metric_delta"]["risk_identification"], 0)
        out2 = SC.compare_reports(cand, base)
        self.assertEqual(out2["regressed_cases"], ["D01"])

    def test_compare_rejects_reports_without_label_proof(self):
        old_style = {"dataset": "intent-v2", "split": "dev", "status": "EVALUATED",
                     "cases": {"D01": {"verdict": "PASS"}}, "metrics": {}}
        out = SC.compare_reports(old_style, old_style)
        self.assertEqual(out["comparison_status"], "NOT EVALUATED")
        self.assertTrue(out["diagnostics_only"])
        self.assertIn("label_eligibility", out["comparison_reason"])

    def test_compare_cli_exits_not_evaluated_for_unapproved_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "rep.json")
            with open(path, "w", encoding="utf-8") as fh:
                json.dump({"dataset": "intent-v2", "split": "dev",
                           "status": "EVALUATED", "cases": {}, "metrics": {}}, fh)
            out_json = os.path.join(tmp, "cmp.json")
            with contextlib.redirect_stdout(io.StringIO()):
                rc = SC.main(["compare", "--baseline", path, "--candidate", path,
                              "--out-json", out_json])
            self.assertEqual(rc, 2)
            with open(out_json, encoding="utf-8") as fh:
                data = json.load(fh)
            self.assertEqual(data["comparison_status"], "NOT EVALUATED")


class StatusAndResumeTest(unittest.TestCase):
    def _positive(self, tmp, isolation_verified=True, same_person=False):
        cases = [label("D01", hard_fail=False), label("D02", hard_fail=False)]
        ds = make_dataset(tmp, cases)
        runs = write_runs(tmp, {"D01": good_output(), "D02": good_output()}, cases,
                          isolation_verified=isolation_verified)
        ind = write_independence(tmp, same=same_person)
        human = write_human(tmp, {"D01": "PASS", "D02": "PASS"})
        report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                                 human_scorecard=human, independence_path=ind)
        return ds, runs, report

    def test_status_evaluated_when_all_conditions_hold(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, _, report = self._positive(tmp)
            st = report["statuses"]
            self.assertEqual(st["run"]["status"], "RUN_COMPLETE")
            self.assertEqual(st["labels"]["status"], "LABELS_APPROVED")
            self.assertEqual(st["scoring"]["status"], "SCORING_COMPLETE")
            self.assertEqual(st["independence"]["status"], "VERIFIED")
            self.assertEqual(st["isolation"]["status"], "VERIFIED")
            self.assertEqual(st["overall"]["status"], "EVALUATED")
            self.assertEqual(report["claim"]["improvement"], "NO CLAIM")

    def test_status_same_person_is_not_independent(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, _, report = self._positive(tmp, same_person=True)
            st = report["statuses"]
            self.assertEqual(st["independence"]["status"],
                             "INDEPENDENT_SCORING_NOT_VERIFIED")
            self.assertEqual(st["overall"]["status"], "NOT EVALUATED")
            self.assertTrue(any("独立" in m for m in st["overall"]["missing"]))

    def test_status_isolation_not_verified_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, _, report = self._positive(tmp, isolation_verified=False)
            st = report["statuses"]
            self.assertEqual(st["isolation"]["status"], "NOT VERIFIED")
            self.assertEqual(st["overall"]["status"], "NOT EVALUATED")

    def test_status_draft_labels_not_approved(self):
        with tempfile.TemporaryDirectory() as tmp:
            draft = label("D01", hard_fail=False, review_status="draft",
                          reviewer=None, reviewed_at=None)
            ds = make_dataset(tmp, [draft], approved=False)
            runs = write_runs(tmp, {"D01": good_output()}, [draft])
            ind = write_independence(tmp)
            human = write_human(tmp, {"D01": "PASS"})
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                                     human_scorecard=human, independence_path=ind)
            st = report["statuses"]
            self.assertEqual(st["labels"]["status"], "LABELS_NOT_APPROVED")
            self.assertEqual(st["overall"]["status"], "NOT EVALUATED")

    def test_status_run_not_started_without_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label(hard_fail=False)
            ds = make_dataset(tmp, [case])
            runs = os.path.join(tmp, "no-runs")
            os.makedirs(runs)
            report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS)
            st = report["statuses"]
            self.assertEqual(st["run"]["status"], "RUN_NOT_STARTED")
            self.assertEqual(st["scoring"]["status"], "SCORING_NOT_STARTED")
            self.assertEqual(st["overall"]["status"], "NOT EVALUATED")

    def test_status_subset_is_run_partial(self):
        with tempfile.TemporaryDirectory() as tmp:
            c1 = label("D01", hard_fail=False)
            c2 = label("D02", hard_fail=False)
            ds = make_dataset(tmp, [c1, c2])
            runs = write_runs(tmp, {"D01": good_output()}, [c1], split="dev",
                              case_filter=["D01"], subset=True,
                              dataset_case_count=2,
                              inputs_sha=DS.aggregate_inputs_hash({
                                  "D01": "# D01\n\nrequirement D01\n",
                                  "D02": "# D02\n\nrequirement D02\n",
                              }))
            st = ST.compute_statuses(ds, "dev", runs)
            self.assertEqual(st["run"]["status"], "RUN_PARTIAL")
            self.assertEqual(st["overall"]["status"], "NOT EVALUATED")
            self.assertIn("D02", st["run"]["reason"])

    def test_status_output_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, runs, _ = self._positive(tmp)
            with open(os.path.join(runs, "D01.md"), "a", encoding="utf-8") as fh:
                fh.write("\ntampered\n")
            st = ST.compute_statuses(os.path.join(tmp, "dataset"), "dev", runs)
            self.assertEqual(st["run"]["status"], "RUN_PARTIAL")
            self.assertTrue(any("hash" in p.lower() for p in st["hash_problems"]))

    def _flag_model(self, tmp):
        path = os.path.join(tmp, "flag_model.py")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("import os, sys\n"
                     "sys.stdin.read()\n"
                     "sys.stdout.write(os.environ.get('FAKE_OUT', ''))\n")
        return path

    def test_resume_retries_failed_and_keeps_attempts(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label(hard_fail=False)
            ds = make_dataset(tmp, [case])
            model = self._flag_model(tmp)
            runs = os.path.join(tmp, "runs")
            keys = ("INTENT_MODEL_CMD", "INTENT_MODEL_ENDPOINT", "INTENT_MODEL_NAME",
                    "FAKE_OUT")
            old = {k: os.environ.pop(k, None) for k in keys}
            os.environ["INTENT_MODEL_CMD"] = f"{sys.executable} {model}"
            os.environ["INTENT_MODEL_NAME"] = "flag-model"
            os.environ["FAKE_OUT"] = ""
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    rc1 = RB.main(["--dataset-dir", ds, "--split", "dev",
                                   "--runs-dir", runs])
                os.environ["FAKE_OUT"] = good_output()
                with contextlib.redirect_stdout(io.StringIO()):
                    rc2 = RB.main(["--dataset-dir", ds, "--split", "dev",
                                   "--runs-dir", runs, "--resume"])
            finally:
                for k, v in old.items():
                    if v is None:
                        os.environ.pop(k, None)
                    else:
                        os.environ[k] = v
            self.assertEqual(rc1, 1)
            self.assertEqual(rc2, 0)
            with open(os.path.join(runs, "manifest.json"), encoding="utf-8") as fh:
                rec = json.load(fh)["cases"]["D01"]
            self.assertEqual(rec["status"], "ok")
            self.assertEqual(len(rec["attempts"]), 1)
            self.assertEqual(rec["attempts"][0]["status"], "empty")
            self.assertTrue(os.path.isfile(os.path.join(
                runs, rec["attempts"][0]["attempt_output_file"])))

    def test_resume_skips_existing_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label(hard_fail=False)
            ds = make_dataset(tmp, [case])
            model = self._flag_model(tmp)
            runs = os.path.join(tmp, "runs")
            keys = ("INTENT_MODEL_CMD", "INTENT_MODEL_ENDPOINT", "INTENT_MODEL_NAME",
                    "FAKE_OUT")
            old = {k: os.environ.pop(k, None) for k in keys}
            os.environ["INTENT_MODEL_CMD"] = f"{sys.executable} {model}"
            os.environ["INTENT_MODEL_NAME"] = "flag-model"
            os.environ["FAKE_OUT"] = good_output()
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    RB.main(["--dataset-dir", ds, "--split", "dev", "--runs-dir", runs])
                with open(os.path.join(runs, "manifest.json"), encoding="utf-8") as fh:
                    before = json.load(fh)["cases"]["D01"]
                with contextlib.redirect_stdout(io.StringIO()):
                    rc = RB.main(["--dataset-dir", ds, "--split", "dev",
                                  "--runs-dir", runs, "--resume"])
            finally:
                for k, v in old.items():
                    if v is None:
                        os.environ.pop(k, None)
                    else:
                        os.environ[k] = v
            self.assertEqual(rc, 0)
            with open(os.path.join(runs, "manifest.json"), encoding="utf-8") as fh:
                after = json.load(fh)
            self.assertEqual(after["cases"]["D01"], before)
            self.assertIn("D01", after["_meta"]["resume"]["skipped_existing"])

    def test_resume_with_different_model_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = label(hard_fail=False)
            ds = make_dataset(tmp, [case])
            model = self._flag_model(tmp)
            runs = os.path.join(tmp, "runs")
            keys = ("INTENT_MODEL_CMD", "INTENT_MODEL_ENDPOINT", "INTENT_MODEL_NAME",
                    "FAKE_OUT")
            old = {k: os.environ.pop(k, None) for k in keys}
            os.environ["INTENT_MODEL_CMD"] = f"{sys.executable} {model}"
            os.environ["INTENT_MODEL_NAME"] = "model-a"
            os.environ["FAKE_OUT"] = good_output()
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    RB.main(["--dataset-dir", ds, "--split", "dev", "--runs-dir", runs])
                os.environ["INTENT_MODEL_NAME"] = "model-b"
                with contextlib.redirect_stderr(io.StringIO()):
                    rc = RB.main(["--dataset-dir", ds, "--split", "dev",
                                  "--runs-dir", runs, "--resume"])
            finally:
                for k, v in old.items():
                    if v is None:
                        os.environ.pop(k, None)
                    else:
                        os.environ[k] = v
            self.assertEqual(rc, 2)


if __name__ == "__main__":
    unittest.main()
