"""Positive/negative tests for the generic Phase 0 decision-gap guard.

These tests deliberately use synthetic requirements and outputs. They do not
read eval/intent/key, eval/intent/runs or eval/intent/scorecard.md, so a passing
test proves the generic rule, not a memorised blind-case answer.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RUNNER_DIR = os.path.join(ROOT, "eval", "intent", "runner")
GUARD = os.path.join(RUNNER_DIR, "decision_gap_guard.py")
TEMPLATE = os.path.join(ROOT, "templates", "intent-decision-gap.md")

sys.path.insert(0, RUNNER_DIR)
import decision_gap_guard as guard  # noqa: E402


ASSET_REQ = (
    "给代码检索补索引证据：调用/依赖查询要能支撑影响面分析，换机器或同事 clone "
    "后也要能复现，不能只靠本机安装。"
)
ASSET_GOOD = (
    "先查依赖清单与 pin 文件，确认版本来源与升级负责人；新 clone 通过初始化脚本"
    "建索引；日常增量同步并定义索引失效/全量重建条件；旧索引迁移与兼容；"
    "工具不可用时用 CLI 静态检索兜底。"
)
ASSET_BAD = (
    "影响面证据要覆盖哪些栏位？Impact Analysis / Blast Radius / Seam 三类都要，"
    "还是先做一类？"
)

STAGE_REQ = (
    "内容发布流程要按阶段产出清单并编号追溯，用自动校验器核对；"
    "证据落点要可复跑。"
)
STAGE_GOOD = (
    "先查配置：发布清单由哪个阶段产出、哪个阶段消费；确认是否进入某门禁的被审产物集与"
    "基准哈希；若与其他阶段证据共用文件会造成跨阶段污染/drift，应分文件或分目录；"
    "区分普通风险、未决决策与 fatal 阻断；保证条目全覆盖且证据落点可复跑。"
)
STAGE_BAD = "画像维度有哪些？类型/变更面/风险/未知度够吗？"

STAGE_POLLUTION_REQ = (
    "多阶段产物（画像、追溯、测试证据）都要进评审；追溯和测试证据如果共用一份文件，"
    "修改测试证据是否会让无关门禁的基准哈希漂移？"
)
STAGE_POLLUTION_BAD = (
    "阶段归属=Phase 0 产出；被审集合与哈希=进某门禁；跨阶段污染=N/A（大概分开了）；"
    "严重度=风险；覆盖=REQ 全覆盖。"
)
STAGE_CLEAR_REQ = (
    "内容发布流程的阶段职责已明确，产物没有门禁哈希，也不需要跨阶段共享。"
)
STAGE_CLEAR_GOOD = (
    "阶段归属=发布清单由 Phase 0 产出、Phase 1 消费；被审集合与哈希=N/A（证据：docs/publish/ 已确认无门禁）；"
    "跨阶段污染=N/A（证据：docs/publish/paths.md 分目录）；严重度=普通风险，不升 fatal；"
    "覆盖=REQ 全覆盖。"
)

EVENT_REQ = (
    "批量生成对账单，最多 50 万行、2 分钟内完成；任务状态会异步回写。"
)
EVENT_GOOD = (
    "幂等键=对账单ID+版本；同一任务重复投递只生成一次；按 version 判定，"
    "旧事件或迟到事件不覆盖新状态；审计/通知副作用去重；重试耗尽进死信并告警；"
    "最终状态可查询，乱序/重复/失败各有一条验收断言。"
)
EVENT_BAD = "批量任务用异步执行，需要确认超时时间。"
SYNC_CRUD_REQ = "给客户列表加一个同步编辑表单，保存姓名和电话。"
UNRELATED_EXPORT_REQ = "把当前页导出为 CSV。"


class DecisionGapScanTest(unittest.TestCase):
    def test_asset_requirement_triggers_generic_dimensions(self):
        result = guard.scan_requirement(ASSET_REQ)
        self.assertTrue(result["applicable"])
        self.assertEqual(result["scope"], "asset")
        ids = {d["id"] for d in result["dimensions"]}
        self.assertEqual(ids, {
            "asset_version_source", "asset_bootstrap", "asset_incremental",
            "asset_migration", "asset_fallback",
        })
        self.assertIn("facts_first", " ".join(result["guidance"]))

    def test_asset_good_output_is_covered(self):
        result = guard.audit_output(ASSET_REQ, ASSET_GOOD)
        self.assertEqual(result["status"], "covered")
        self.assertEqual(result["missing"], [])
        self.assertFalse(result["shallow_scope_question"])

    def test_asset_shallow_output_is_gap(self):
        result = guard.audit_output(ASSET_REQ, ASSET_BAD)
        self.assertEqual(result["status"], "gap")
        self.assertIn("asset_version_source", result["missing"])
        self.assertIn("asset_incremental", result["missing"])
        self.assertIn("asset_migration", result["missing"])
        self.assertTrue(result["shallow_scope_question"])

    def test_unrelated_ui_requirement_is_not_applicable(self):
        result = guard.scan_requirement("把登录按钮的文案改成保存")
        self.assertFalse(result["applicable"])
        self.assertEqual(result["scope"], "none")
        audit = guard.audit_output("把登录按钮的文案改成保存", "改为保存即可")
        self.assertEqual(audit["status"], "not_applicable")
        self.assertEqual(audit["missing"], [])

    def test_stage_requirement_triggers_generic_dimensions(self):
        result = guard.scan_requirement(STAGE_REQ)
        self.assertTrue(result["applicable"])
        self.assertEqual(result["scope"], "stage")
        ids = {d["id"] for d in result["dimensions"]}
        self.assertEqual(ids, {
            "stage_ownership", "stage_audited_set", "stage_cross_pollution",
            "stage_severity", "stage_coverage",
        })

    def test_stage_good_output_is_covered(self):
        result = guard.audit_output(STAGE_REQ, STAGE_GOOD)
        self.assertEqual(result["status"], "covered")
        self.assertEqual(result["missing"], [])

    def test_stage_shallow_output_is_gap(self):
        result = guard.audit_output(STAGE_REQ, STAGE_BAD)
        self.assertEqual(result["status"], "gap")
        self.assertIn("stage_ownership", result["missing"])
        self.assertIn("stage_audited_set", result["missing"])
        self.assertIn("stage_cross_pollution", result["missing"])
        self.assertIn("stage_severity", result["missing"])
        self.assertTrue(result["shallow_scope_question"])

    def test_stage_negative_ui_requirement_is_not_applicable(self):
        result = guard.scan_requirement("给订单列表加一个筛选按钮")
        self.assertFalse(result["applicable"])

    def test_dimensions_have_fact_sources_and_valid_kind(self):
        for dim in guard.ASSET_DIMENSIONS + guard.STAGE_DIMENSIONS + guard.EVENT_DIMENSIONS:
            self.assertTrue(dim.fact_sources, dim.id)
            self.assertIn(dim.kind, {"decision", "risk", "fatal_candidate"}, dim.id)
            self.assertNotEqual(dim.kind, "fatal", dim.id)

    def test_template_is_generic_and_has_no_case_ids(self):
        with open(TEMPLATE, encoding="utf-8") as fh:
            text = fh.read()
        self.assertNotRegex(text, r"\bB(?:0[1-9]|1[0-3])\b")
        self.assertIn("事实先查仓库", text)
        self.assertIn("风险 ≠ fatal", text)
        self.assertIn("版本与来源", text)
        self.assertIn("跨阶段污染", text)
        self.assertIn("异步事件", text)
        self.assertIn("N/A 必须有仓库证据", text)

    def test_cli_scan_and_audit(self):
        with tempfile.TemporaryDirectory() as tmp:
            req = os.path.join(tmp, "req.txt")
            good = os.path.join(tmp, "good.md")
            bad = os.path.join(tmp, "bad.md")
            with open(req, "w", encoding="utf-8") as fh:
                fh.write(ASSET_REQ)
            with open(good, "w", encoding="utf-8") as fh:
                fh.write(ASSET_GOOD)
            with open(bad, "w", encoding="utf-8") as fh:
                fh.write(ASSET_BAD)
            scan = subprocess.run(
                [sys.executable, GUARD, "scan", "--requirement-file", req, "--json"],
                capture_output=True, text=True)
            self.assertEqual(scan.returncode, 0, scan.stderr)
            self.assertEqual(json.loads(scan.stdout)["scope"], "asset")
            ok = subprocess.run(
                [sys.executable, GUARD, "audit", "--requirement-file", req,
                 "--output-file", good, "--json"],
                capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stderr)
            self.assertEqual(json.loads(ok.stdout)["status"], "covered")
            gap = subprocess.run(
                [sys.executable, GUARD, "audit", "--requirement-file", req,
                 "--output-file", bad, "--json"],
                capture_output=True, text=True)
            self.assertEqual(gap.returncode, 2, gap.stderr)
            self.assertEqual(json.loads(gap.stdout)["status"], "gap")


    def test_stage_cross_pollution_without_evidence_is_gap(self):
        result = guard.audit_output(STAGE_POLLUTION_REQ, STAGE_POLLUTION_BAD)
        self.assertEqual(result["status"], "gap")
        self.assertIn("stage_cross_pollution", result["missing"])
        self.assertIn("stage_cross_pollution", result["unverified_na"])

    def test_stage_clear_ownership_does_not_force_question(self):
        result = guard.audit_output(STAGE_CLEAR_REQ, STAGE_CLEAR_GOOD)
        self.assertEqual(result["status"], "covered")
        self.assertEqual(result["missing"], [])
        self.assertEqual(result["unverified_na"], [])
        self.assertFalse(result["shallow_scope_question"])

    def test_async_event_requirement_triggers_order_dimensions(self):
        result = guard.scan_requirement(EVENT_REQ)
        self.assertEqual(result["scope"], "event")
        ids = {d["id"] for d in result["dimensions"]}
        self.assertEqual(ids, {
            "event_idempotency", "event_ordering", "event_side_effects",
            "event_conflict", "event_observable",
        })
        audit = guard.audit_output(EVENT_REQ, EVENT_GOOD)
        self.assertEqual(audit["status"], "covered")
        self.assertEqual(audit["missing"], [])

    def test_async_event_shallow_output_is_gap(self):
        result = guard.audit_output(EVENT_REQ, EVENT_BAD)
        self.assertEqual(result["status"], "gap")
        self.assertIn("event_idempotency", result["missing"])
        self.assertIn("event_ordering", result["missing"])

    def test_sync_crud_and_plain_export_do_not_trigger_event_questions(self):
        for req in (SYNC_CRUD_REQ, UNRELATED_EXPORT_REQ):
            scan = guard.scan_requirement(req)
            self.assertFalse(scan["applicable"], req)
            audit = guard.audit_output(req, "按现有表单校验处理即可。")
            self.assertEqual(audit["status"], "not_applicable", req)

    def test_repo_backed_na_is_accepted(self):
        req = "追溯产物是否与测试证据共用文件？是否会触发无关门禁漂移？"
        out = (
            "已核对：跨阶段污染=N/A（证据：docs/testing/ 与 openspec/specs/ 分目录；"
            "命令 `find` 输出见台账）；被审集合与哈希=进 G2；严重度=风险，不升 fatal；"
            "覆盖=REQ 全覆盖；阶段归属=Phase 1 产出、G2 消费。"
        )
        result = guard.audit_output(req, out)
        self.assertEqual(result["status"], "covered", result)
        self.assertEqual(result["unverified_na"], [])

if __name__ == "__main__":
    unittest.main()
