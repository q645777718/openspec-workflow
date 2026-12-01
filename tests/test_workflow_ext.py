#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""扩展层单测：风险档位、规则包、任务图、CI 映射、holdout 与对照 harness。

只用标准库；与 scripts/*_selftest 互补：
- selftest 证明坏样本会被抓；
- 本文件证明核心函数在正/反例上的返回值与退出语义。
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import sys
import subprocess
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS = os.path.join(ROOT, "scripts")
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, os.path.join(ROOT, "eval", "intent", "runner"))
sys.path.insert(0, os.path.dirname(__file__))
from _git_fixture import GIT_REQUIRED, has_git_repo  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "eval", "collaboration", "runner"))

import _ext_common as C  # noqa: E402
import risk_profile as RP  # noqa: E402
import rules_pack as RPK  # noqa: E402
import task_graph as TG  # noqa: E402
import ci_check as CI  # noqa: E402
import holdout_eval as HE  # noqa: E402
import collab_eval as CE  # noqa: E402


def all_signals(cfg, hit="否", evidence="仓库无相关路径"):
    return {s["id"]: {"hit": RP.normalize_hit(hit, cfg), "evidence": evidence, "row": {}} for s in cfg["signals"]}


class RiskProfileTests(unittest.TestCase):
    def setUp(self):
        self.cfg = RP.load_config(ROOT)

    def test_low_risk_is_light(self):
        tier, _r, _h = RP.classify(self.cfg, all_signals(self.cfg))
        self.assertEqual(tier, "light")

    def test_hard_signal_escalates_high(self):
        signals = all_signals(self.cfg)
        signals["authz"] = {"hit": "hit", "evidence": "src/auth/permission.ts", "row": {}}
        tier, reasons, _h = RP.classify(self.cfg, signals)
        self.assertEqual(tier, "high")
        self.assertTrue(any("authz" in r for r in reasons))

    def test_two_soft_signals_standard(self):
        signals = all_signals(self.cfg)
        signals["cross-module"] = {"hit": "hit", "evidence": "a/, b/", "row": {}}
        signals["user-facing"] = {"hit": "hit", "evidence": "ui/", "row": {}}
        tier, _r, _h = RP.classify(self.cfg, signals)
        self.assertEqual(tier, "standard")

    def test_unknown_escalates_high(self):
        signals = all_signals(self.cfg)
        signals["data-migration"] = {"hit": "unknown", "evidence": "", "row": {}}
        tier, _r, _h = RP.classify(self.cfg, signals)
        self.assertEqual(tier, "high")

    def test_placeholder_evidence_becomes_unknown(self):
        signals = all_signals(self.cfg)
        signals["security"] = {"hit": "hit", "evidence": "—", "row": {}}
        hits = RP.effective_hits(self.cfg, signals)
        self.assertEqual(hits["security"][0], "unknown")

    def test_light_with_hard_signal_fails(self):
        tmp = tempfile.mkdtemp(prefix="risk-test-")
        try:
            RP._write_min_change(tmp, {s["id"]: ("是", "src/auth/x.ts") if s["id"] == "authz"
                                       else ("否", "无") for s in self.cfg["signals"]}, "light", self.cfg)
            res = RP.check_change(tmp, ROOT, "plan")
            self.assertEqual(res.status, C.FAIL)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_gate_table_detected_after_progress_table(self):
        tmp = tempfile.mkdtemp(prefix="workpad-")
        try:
            path = os.path.join(tmp, "workpad.md")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("## 进度\n\n| change | phase | agent | ticket | attempt |\n"
                         "|---|---|---|---|---|\n| c | 3 | a | T01 | 1 |\n\n"
                         "## 门禁记录表\n\n| gate-id | 被审产物集 | baseline-hash | 结论 | mode | attempt | 时间戳 | verified |\n"
                         "|---|---|---|---|---|---|---|---|\n"
                         "| G2 | x | aaaaaaaaaaaa | pass | — | 1 | 2026-11-24T00:00:00Z | true |\n")
            gates = RP.parse_gates(path)
            self.assertIn("G2", gates)
            self.assertEqual(gates["G2"]["结论"], "pass")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_done_demo_passes(self):
        demo = os.path.join(ROOT, "docs", "testing", "evidence", "risk-profile-demo")
        self.assertEqual(RP.check_change(demo, ROOT, "done").status, C.PASS)

    def test_archived_requires_g5(self):
        import glob
        demo = os.path.join(ROOT, "docs", "testing", "evidence", "risk-profile-demo")
        tmp = tempfile.mkdtemp(prefix="risk-arch-")
        try:
            dst = os.path.join(tmp, "demo")
            shutil.copytree(demo, dst)
            pad = os.path.join(dst, "workpad.md")
            text = open(pad, encoding="utf-8").read()
            text = "\n".join(ln for ln in text.splitlines() if not ln.startswith("| G5 |")) + "\n"
            open(pad, "w", encoding="utf-8").write(text)
            self.assertEqual(RP.check_change(dst, ROOT, "done").status, C.PASS)
            self.assertEqual(RP.check_change(dst, ROOT, "archived").status, C.FAIL)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_examples_match_declared_tiers(self):
        import glob
        paths = glob.glob(os.path.join(ROOT, "docs", "ext", "examples", "*.md"))
        self.assertGreaterEqual(len(paths), 3)
        for path in paths:
            parsed = RP.parse_profile(path, self.cfg)
            tier, _r, _h = RP.classify(self.cfg, parsed["signals"])
            self.assertEqual(parsed["declared"], tier, path)

    def test_declared_above_computed_requires_reason(self):
        tmp = tempfile.mkdtemp(prefix="risk-test-")
        try:
            RP._write_min_change(tmp, {s["id"]: ("否", "无") for s in self.cfg["signals"]}, "standard", self.cfg)
            # _write_min_change 写入"保守升级"理由，先把理由改成占位验证失败
            path = os.path.join(tmp, "risk-profile.md")
            text = open(path, encoding="utf-8").read().replace("- 升级理由: `保守升级`", "- 升级理由: `—`")
            open(path, "w", encoding="utf-8").write(text)
            res = RP.check_change(tmp, ROOT, "plan")
            self.assertEqual(res.status, C.FAIL)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class RulePackTests(unittest.TestCase):
    def _fixture(self, duplicate=False, missing_invariant=False):
        tmp = tempfile.mkdtemp(prefix="rules-pack-test-")
        os.makedirs(os.path.join(tmp, "openspec", "ext"))
        ag = ["# AGENTS", "", "## 四条铁律", "", "铁律正文", "",
              "## 门禁分级", "", "门禁正文", "", "## Phase 0 规则", "", "phase0 规则正文", "",
              "## Phase 1 规则", "", "phase1 规则正文", ""]
        wf = ["# WORKFLOW", "", "## Phase 0: 对齐", "", "p0 正文", "",
              "## Phase 1: 设计", "", "p1 正文", ""]
        filler = ["## 无关章节", "", ("与本阶段无关的长文本 " * 20), ""]
        ag = ag + filler
        wf = wf + filler
        gl = ["# GLOSSARY", "", "## 状态机语义", "", "状态机正文", ""] + filler
        open(os.path.join(tmp, "AGENTS.md"), "w").write("\n".join(ag))
        open(os.path.join(tmp, "WORKFLOW.md"), "w").write("\n".join(wf))
        os.makedirs(os.path.join(tmp, "docs"))
        open(os.path.join(tmp, "docs", "glossary.md"), "w").write("\n".join(gl))
        cfg = {
            "full_baseline": ["AGENTS.md", "WORKFLOW.md", "docs/glossary.md"],
            "core": {"anchors": [
                {"file": "AGENTS.md", "heading": "四条铁律"},
                {"file": "AGENTS.md", "heading": "门禁分级"},
                {"file": "docs/glossary.md", "heading": "状态机语义"},
            ], "files": []},
            "phases": {
                "0": {"anchors": [{"file": "WORKFLOW.md", "heading": "Phase 0: 对齐"}],
                      "files": [], "skills": [], "skills_na_reason": "无技能", "gate": None},
                "1": {"anchors": [{"file": "WORKFLOW.md", "heading": "Phase 1: 设计"}],
                      "files": [], "skills": [], "skills_na_reason": "无技能", "gate": None},
            },
        }
        if duplicate:
            cfg["phases"]["0"]["anchors"].append({"file": "AGENTS.md", "heading": "Phase 0 规则"})
            cfg["phases"]["1"]["anchors"].append({"file": "AGENTS.md", "heading": "Phase 0 规则"})
        if missing_invariant:
            cfg["core"]["anchors"].append({"file": "AGENTS.md", "heading": "不存在的节"})
        with open(os.path.join(tmp, "openspec", "ext", "rule-packs.json"), "w") as fh:
            json.dump(cfg, fh, ensure_ascii=False)
        return tmp

    def tearDown(self):
        pass

    def test_valid_fixture_passes(self):
        tmp = self._fixture()
        try:
            res, _details = RPK.verify(tmp)
            self.assertEqual(res.status, C.PASS)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_duplicate_section_fails(self):
        tmp = self._fixture(duplicate=True)
        try:
            res, details = RPK.verify(tmp)
            self.assertEqual(res.status, C.FAIL)
            self.assertTrue(details["duplicates"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_missing_core_invariant_fails(self):
        tmp = self._fixture(missing_invariant=True)
        try:
            res, _details = RPK.verify(tmp)
            self.assertEqual(res.status, C.FAIL)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_real_repo_pack_reduces_context(self):
        res, details = RPK.verify(ROOT)
        self.assertEqual(res.status, C.PASS)
        full = details["full"]["tokens"]
        for phase, data in details["phases"].items():
            self.assertLess(data["tokens"], full, phase)

    def test_glob_matching(self):
        self.assertTrue(C.path_matches("specs/**/spec.md", "specs/a/b/spec.md"))
        self.assertTrue(C.path_matches("specs/**/spec.md", "specs/spec.md"))
        self.assertFalse(C.path_matches("specs/**/spec.md", "other/spec.md"))


class TaskGraphTests(unittest.TestCase):
    def tearDown(self):
        pass

    def test_single_serial_task_passes(self):
        res = TG.validate_graph(ROOT, TG._graph(), "", "plan")
        self.assertEqual(res.status, C.PASS)

    def test_cycle_rejected(self):
        g = TG._graph()
        g["tasks"].append(dict(g["tasks"][0], task_id="T02", depends_on=["T01"]))
        g["tasks"][0]["depends_on"] = ["T02"]
        res = TG.validate_graph(ROOT, g, "", "plan")
        self.assertEqual(res.status, C.FAIL)
        self.assertTrue(any("有环" in line for line in res.lines))

    def test_parallel_write_set_conflict_rejected(self):
        g = TG._graph()
        g["collaboration"] = {"mode": "isolated_parallel", "rationale": "写集互不重叠且契约清楚。",
                              "platform_supports_parallel": True}
        shared_log = [{"at": "2026-11-24T00:00:00Z", "from": "", "to": "pending", "reason": "任务创建"},
                      {"at": "2026-11-24T00:01:00Z", "from": "pending", "to": "ready", "reason": "依赖已清"},
                      {"at": "2026-11-24T00:02:00Z", "from": "ready", "to": "running", "reason": "开工"}]
        t1 = dict(g["tasks"][0], status="running", collaboration="isolated_parallel",
                  worktree="../wt1", status_log=shared_log)
        t2 = dict(g["tasks"][0], task_id="T02", status="running", collaboration="isolated_parallel",
                  worktree="../wt2", write_set=["a/sub/"], status_log=shared_log)
        g["tasks"] = [t1, t2]
        res = TG.validate_graph(ROOT, g, "", "plan")
        self.assertEqual(res.status, C.FAIL)
        self.assertTrue(any("写集冲突" in line for line in res.lines))

    def test_platform_without_parallel_must_degrade(self):
        g = TG._graph()
        g["collaboration"] = {"mode": "isolated_parallel", "rationale": "写集互不重叠且契约清楚。",
                              "platform_supports_parallel": False}
        t1 = dict(g["tasks"][0], collaboration="isolated_parallel", worktree="../wt1")
        g["tasks"] = [t1]
        res = TG.validate_graph(ROOT, g, "", "plan")
        self.assertEqual(res.status, C.FAIL)

    def test_done_requires_reviews_and_evidence(self):
        g = TG._graph()
        g["tasks"][0]["status"] = "done"
        g["tasks"][0]["status_log"] = [
            {"at": "2026-11-24T00:00:00Z", "from": "", "to": "pending", "reason": "任务创建"},
            {"at": "2026-11-24T00:01:00Z", "from": "pending", "to": "ready", "reason": "依赖已清"},
            {"at": "2026-11-24T00:02:00Z", "from": "ready", "to": "running", "reason": "开工"},
            {"at": "2026-11-24T00:03:00Z", "from": "running", "to": "review", "reason": "提审"},
            {"at": "2026-11-24T00:04:00Z", "from": "review", "to": "done", "reason": "审查通过"},
        ]
        g["tasks"][0]["handoff"] = {"artifact": "handoff.md", "open_items": [], "blockers": []}
        res = TG.validate_graph(ROOT, g, "", "done")
        self.assertEqual(res.status, C.FAIL)

    def test_ready_with_unfinished_dependency_rejected(self):
        g = TG._graph()
        log = [{"at": "2026-11-24T00:00:00Z", "from": "", "to": "pending", "reason": "任务创建"},
               {"at": "2026-11-24T00:01:00Z", "from": "pending", "to": "ready", "reason": "排队"}]
        g["tasks"].append(dict(g["tasks"][0], task_id="T02", depends_on=["T01"], status="ready",
                               status_log=log))
        res = TG.validate_graph(ROOT, g, "", "plan")
        self.assertEqual(res.status, C.FAIL)

    def test_demo_done_passes(self):
        base = os.path.join(ROOT, "docs", "testing", "evidence", "task-graph-demo")
        res = TG.validate_graph(ROOT, json.load(open(os.path.join(base, "task-graph.json"))),
                                os.path.join(base, "workpad.md"), "done")
        self.assertEqual(res.status, C.PASS)

    def test_single_done_task_requires_integration_review(self):
        g = TG._graph()
        t = g["tasks"][0]
        t["status"] = "done"
        t["status_log"] = [
            {"at": "2026-11-24T00:00:00Z", "from": "", "to": "pending", "reason": "任务创建"},
            {"at": "2026-11-24T00:01:00Z", "from": "pending", "to": "ready", "reason": "依赖已清"},
            {"at": "2026-11-24T00:02:00Z", "from": "ready", "to": "running", "reason": "开工"},
            {"at": "2026-11-24T00:03:00Z", "from": "running", "to": "review", "reason": "提审"},
            {"at": "2026-11-24T00:04:00Z", "from": "review", "to": "done", "reason": "审查通过"},
        ]
        t["handoff"] = {"artifact": "handoff.md", "open_items": [], "blockers": []}
        res = TG.validate_graph(ROOT, g, "", "plan")
        self.assertTrue(any("integration_review" in line for line in res.lines))

    def test_write_set_prefix_overlap(self):
        self.assertTrue(TG.write_sets_conflict("src/a/", "src/a/sub/"))
        self.assertFalse(TG.write_sets_conflict("src/a/", "src/b/"))


class CiMappingTests(unittest.TestCase):
    def test_project_commands_language_default(self):
        self.assertEqual(CI.project_commands({"language": "python", "test_commands": []}),
                         ["python3 -m unittest discover -s tests -p 'test_*.py'"])
        self.assertEqual(CI.project_commands({"language": "ruby", "test_commands": []}), [])

    def test_strict_flag_passed_to_verify(self):
        cmd, _root = CI.verify_command({"kind": "workflow-verify", "arg": "all"},
                                       {"strict": True}, "/tmp/business")
        self.assertIn("--strict", cmd)

    def test_strict_not_passed_to_selftest(self):
        cmd, _root = CI.verify_command({"kind": "verify", "arg": "selftest"},
                                       {"strict": True}, "/tmp/business")
        self.assertNotIn("--strict", cmd)

    def test_workflow_verify_uses_workflow_root(self):
        tmp = tempfile.mkdtemp(prefix="business-")
        try:
            item = CI.run_check({"id": "w", "kind": "workflow-verify", "arg": "all"}, tmp, {})
            self.assertIn(CI.WORKFLOW_ROOT, item["command"])
            self.assertNotIn(f"--root {tmp}", item["command"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_verify_exit_mapping(self):
        self.assertEqual(CI.map_verify_exit(0), C.PASS)
        self.assertEqual(CI.map_verify_exit(1), C.FAIL)
        self.assertEqual(CI.map_verify_exit(2), C.NOT_EVALUATED)

    def test_summary_never_turns_ne_into_pass(self):
        results = [{"id": "a", "status": C.PASS, "required": True},
                   {"id": "b", "status": C.NOT_EVALUATED, "required": True}]
        status, code = CI.summarize(results, set())
        self.assertEqual(status, C.NOT_EVALUATED)
        self.assertEqual(code, 2)

    def test_allowed_ne_still_not_pass(self):
        results = [{"id": "a", "status": C.PASS, "required": True},
                   {"id": "b", "status": C.NOT_EVALUATED, "required": False}]
        status, code = CI.summarize(results, {"b"})
        self.assertEqual(status, C.PASS)
        self.assertEqual(code, 0)

    def test_non_required_failure_still_fails(self):
        results = [{"id": "a", "status": C.PASS, "required": True},
                   {"id": "b", "status": C.FAIL, "required": False}]
        status, code = CI.summarize(results, set())
        self.assertEqual(status, C.FAIL)
        self.assertEqual(code, 1)

    def test_missing_project_command_is_ne(self):
        item = CI.run_check({"id": "p", "kind": "project"}, ROOT,
                            {"test_commands": []})
        self.assertEqual(item["status"], C.NOT_EVALUATED)

    def test_command_exit_2_can_be_ne(self):
        item = CI.run_check({"id": "x", "kind": "command", "command": "exit 2",
                             "not_evaluated_exit_codes": [2]}, ROOT, {})
        self.assertEqual(item["status"], C.NOT_EVALUATED)


class HoldoutTests(unittest.TestCase):
    def _quiet(self, fn, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            return fn(*args)

    def test_dataset_integrity(self):
        self.assertEqual(self._quiet(HE.check), 0)

    def test_no_runs_is_not_evaluated(self):
        self.assertEqual(self._quiet(HE.status, True), 2)

    def test_metrics_without_rows_is_not_evaluated(self):
        self.assertEqual(self._quiet(HE.metrics, os.path.join(ROOT, "eval", "intent", "scorecard-holdout.md")), 2)

    def test_synthetic_scorecard_marks_missing_denominators_ne(self):
        tmp = tempfile.mkdtemp(prefix="holdout-metrics-")
        try:
            path = os.path.join(tmp, "scorecard.md")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("| Case | Category | KeyOmission | Unjustified | AnswerableQ | Questions | DurationS | Verdict | Basis |\n")
                fh.write("|---|---|---|---|---|---|---|---|---|\n")
                cats = ["ambiguity", "risk", "architecture-selection", "cross-capability",
                        "distributed-test", "over-questioning", "self-answerable"]
                for i, cat in enumerate(cats, 1):
                    fh.write(f"| H{i:02d} | {cat} | yes | 0 | 0 | 0 | 0 | PASS | basis enough here |\n")
            with contextlib.redirect_stdout(io.StringIO()) as buf:
                code = HE.metrics(path)
            self.assertEqual(code, 2)
            self.assertIn("not_evaluated_metrics", buf.getvalue())
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_runs_without_manifest_fail(self):
        tmp = tempfile.mkdtemp(prefix="holdout-manifest-")
        old_sc, old_runs = HE.SCORECARD, HE.RUNS
        try:
            runs = os.path.join(tmp, "runs")
            os.makedirs(runs)
            with open(os.path.join(runs, "H01.md"), "w", encoding="utf-8") as fh:
                fh.write("# run\n")
            sc = os.path.join(tmp, "scorecard.md")
            with open(sc, "w", encoding="utf-8") as fh:
                fh.write("| Case | Category | KeyOmission | Unjustified | AnswerableQ | Questions | DurationS | Verdict | Basis |\n")
                fh.write("|---|---|---|---|---|---|---|---|---|\n")
                cats = ["ambiguity", "risk", "architecture-selection", "cross-capability",
                        "distributed-test", "over-questioning", "self-answerable"]
                for i, cat in enumerate(cats, 1):
                    fh.write(f"| H{i:02d} | {cat} | yes | 0 | 0 | 1 | 1 | PASS | basis enough here |\n")
            HE.SCORECARD, HE.RUNS = sc, runs
            with contextlib.redirect_stdout(io.StringIO()) as buf:
                code = HE.status(True)
            self.assertEqual(code, 1)
            self.assertIn("manifest", buf.getvalue())
        finally:
            HE.SCORECARD, HE.RUNS = old_sc, old_runs
            shutil.rmtree(tmp, ignore_errors=True)

    def test_run_blind_without_model_is_not_evaluated(self):
        env = dict(os.environ)
        env.pop("INTENT_MODEL_CMD", None)
        proc = subprocess.run([sys.executable, os.path.join(ROOT, "eval", "intent", "runner",
                                                            "run_blind.py"),
                               "--suite", "holdout"], cwd=ROOT, env=env,
                              capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("NOT EVALUATED", proc.stdout)

    def test_existing_blind_unchanged(self):
        base = HE.load(HE.BASELINE)
        self.assertEqual(len(base["blind"]), 13)
        for fn, want in base["blind"].items():
            self.assertEqual(HE.sha256(os.path.join(HE.BLIND, fn)), want)


class ResultStateTests(unittest.TestCase):
    def test_skip_does_not_override_ne(self):
        r = C.Result("x")
        r.ne("未评估")
        r.skip("不适用")
        self.assertEqual(r.status, C.NOT_EVALUATED)

    def test_ne_upgrades_skip(self):
        r = C.Result("x")
        r.skip("不适用")
        r.ne("未评估")
        self.assertEqual(r.status, C.NOT_EVALUATED)

    def test_skip_does_not_override_fail(self):
        r = C.Result("x")
        r.add(False, "真实失败")
        r.skip("不适用")
        self.assertEqual(r.status, C.FAIL)

    def test_ne_does_not_override_fail(self):
        r = C.Result("x")
        r.ne("未评估")
        r.add(False, "真实失败")
        r.skip("不适用")
        r.ne("再次未评估")
        self.assertEqual(r.status, C.FAIL)


class DoctorTests(unittest.TestCase):
    def _run_doctor(self, home, copies):
        env = dict(os.environ, HOME=home, OPENSPEC_RUNTIME_COPIES=copies)
        return subprocess.run([sys.executable, "scripts/doctor.py", "--json"],
                              cwd=ROOT, env=env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")

    def test_stale_copy_is_not_evaluated_not_fail(self):
        tmp = tempfile.mkdtemp(prefix="doctor-stale-")
        home = tempfile.mkdtemp(prefix="doctor-home-")
        try:
            fake = os.path.join(tmp, "SKILL.md")
            with open(fake, "w", encoding="utf-8") as fh:
                fh.write("> **派生副本**：派生自 `revision` = `000000000000`\n")
            proc = self._run_doctor(home, fake)
            self.assertNotEqual(proc.returncode, 1)
            data = json.loads(proc.stdout)
            self.assertEqual(data["status"], "NOT EVALUATED")
            self.assertTrue(any("运行时不生效" in line for line in data["lines"]))
            self.assertTrue(any("宿主未安装" in line for line in data["lines"]))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
            shutil.rmtree(home, ignore_errors=True)

    def test_no_stale_copy_without_host_is_skip(self):
        import verify as V
        tmp = tempfile.mkdtemp(prefix="doctor-current-")
        home = tempfile.mkdtemp(prefix="doctor-home-")
        try:
            cfg = V.load_cfg(ROOT)
            want = V.aggregate(cfg["revision_set"], ROOT)
            fake = os.path.join(tmp, "SKILL.md")
            with open(fake, "w", encoding="utf-8") as fh:
                fh.write(f"> **派生副本**：派生自 `revision` = `{want}`\n")
            proc = self._run_doctor(home, fake)
            data = json.loads(proc.stdout)
            self.assertEqual(data["status"], "SKIP")
            self.assertTrue(any("宿主未安装" in line for line in data["lines"]))
            self.assertFalse(any("运行时不生效" in line for line in data["lines"]))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
            shutil.rmtree(home, ignore_errors=True)


@unittest.skipUnless(has_git_repo(), GIT_REQUIRED)
class WorktreeScriptTests(unittest.TestCase):
    def test_list_runs(self):
        proc = subprocess.run(["bash", "scripts/worktree_iso.sh", "list"], cwd=ROOT,
                              capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(proc.returncode, 0)
        self.assertIn(ROOT, proc.stdout)

    def test_clean_refuses_without_confirm(self):
        proc = subprocess.run(["bash", "scripts/worktree_iso.sh", "clean", "--path", "/tmp/nope"],
                              cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("REFUSED", proc.stderr)

    def test_create_refuses_existing_path(self):
        tmp = tempfile.mkdtemp(prefix="wt-existing-")
        try:
            proc = subprocess.run(["bash", "scripts/worktree_iso.sh", "create", "--task", "T01",
                                   "--path", tmp, "--dry-run"], cwd=ROOT,
                                  capture_output=True, text=True, encoding="utf-8", errors="replace")
            self.assertEqual(proc.returncode, 2)
            self.assertIn("拒绝覆盖", proc.stderr)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class CollabTests(unittest.TestCase):
    def test_results_record_is_valid(self):
        data = CE.load(os.path.join(ROOT, "eval", "collaboration", "results.json"))
        self.assertIn(data["status"], {"exploratory", "evaluated", "not_evaluated"})
        self.assertEqual(CE.validate(data), [])
        if data["status"] != "not_evaluated":
            self.assertGreaterEqual(len(data["groups"]), 3)

    def test_selftest(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(CE.selftest(), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
