"""Intent preflight / trace / distributed-scenario checks.

These tests call verify.py's check functions directly against temporary change
directories. They do not read eval labels and do not depend on network/model
availability.
"""

from __future__ import annotations

import os
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import verify as V  # noqa: E402


GRID_ROWS = [
    ("1", "功能范围与行为", "范围", "必答", "Clear", "已核对：需求陈述"),
    ("2", "领域与数据模型", "实体", "条件", "Clear", "已核对：无新实体"),
    ("3", "交互与 UX 流程", "交互", "条件", "Clear", "已核对：无 UI 变更"),
    ("4", "非功能质量属性", "NFR", "条件", "Clear", "已核对：无 NFR 变更"),
    ("5", "集成与外部依赖", "集成", "条件", "Clear", "已核对：无外部依赖"),
    ("6", "边界与失败处理", "边界", "必答", "Clear", "已核对：无新边界"),
    ("7", "约束与权衡", "约束", "必答", "Clear", "已核对：无新约束"),
    ("8", "术语与一致性", "术语", "条件", "Clear", "已核对：术语不变"),
    ("9", "完成信号", "完成", "必答", "Clear", "已核对：验收可测"),
    ("10", "占位符/模糊表述", "模糊", "必答", "Clear", "已核对：无占位符"),
]


def profile(risk="low", unknown="low", surfaces="perf"):
    return f"""## 0. 需求画像

| 字段 | 值 |
|------|-----|
| 需求类型 | enhancement |
| 变更面 | {surfaces} |
| 风险等级 | {risk} |
| 未知度 | {unknown} |
| 必答维度 | 1 |
| 可 N/A 维度及理由 | 无（已核对：全部维度已扫描） |
| 本轮问题预算 | 1 |
| 停止条件 | 用户确认 |
"""


def grid():
    lines = ["## 覆盖网格", "", "| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |",
             "|---|------|--------|--------|------|-----------|"]
    for row in GRID_ROWS:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines) + "\n"


def intent_card(risk="low", risk_row=None, agent_source="Agent 推断",
                agent_evidence="已运行 `python3 -V`", decision="Q1 是否需要批量？",
                decision_evidence="Q1", non_goal="不改接口", test_dims="normal",
                goal="把导出按钮文案改为下载明细", tier=None):
    if tier is None:
        tier = {"low": "light", "medium": "standard", "high": "high",
                "critical": "high"}.get(risk, "standard")
    if risk_row is None:
        risk_row = ("接口：否（已核对：`docs/api.md`）；数据：否（已核对：无 schema）；"
                    "安全：否（已核对：无敏感字段）；权限：否（已核对：无鉴权变更）；"
                    "性能：否（已核对：仅文案）；并发·分布式：否（已核对：无并发）；"
                    "故障恢复：否（已核对：无状态变更）")
    return f"""## 0″. 意图理解卡（Intent Preflight）

| 项 | 内容 | 来源/状态 | 证据 / 去向 |
|----|------|-----------|-------------|
| INT-1 用户目标 / 业务结果 | {goal} | 用户确认 | REQ-1 |
| 用户 / 角色 | 运营 | 用户确认 | 对话 |
| 核心流程与范围 | 订单详情页 | 仓库事实 | `docs/ui.md` |
| 明确约束 | 只改前端显示 | 用户确认 | 对话 |
| 非目标（不擅自扩展） | {non_goal} | 用户确认 | 对话 |
| 已确认事实 | 现有按钮文案在模板中 | 仓库事实 | `templates/order.html` |
| Agent 推断（待验证） | 按钮位置不变 | {agent_source} | {agent_evidence} |
| 待确认假设 | A1 仅换展示文案 | 假设 | assumptions.md |
| 未决决策 | {decision} | 未知 | {decision_evidence} |
| 风险：接口 / 数据 / 安全 / 权限 / 性能 / 并发·分布式 / 故障恢复 | {risk_row} | risk-profile | risk-profile.md |
| 验收条件 | 页面显示「下载明细」 | 用户确认 | AS-1 |
| 测试维度 | {test_dims} | 仓库事实 | test-strategy.md |
| 风险档位与证据 | {tier}（`risk-profile.md`） | risk-profile | risk-profile.md |
"""


def clarify(risk="low", **card_kw):
    return ("# Clarify: cc-sample\n\n" + profile(risk=risk) + "\n" + intent_card(risk=risk, **card_kw)
            + "\n## 1′. 需求条目\n\n"
              "| REQ-ID | 需求陈述 | 来源 | 优先级 | 验收信号 | 状态 |\n"
              "|---|---|---|---|---|---|\n"
              "| REQ-1 | 按钮文案改为下载明细 | 用户 | P0 | 页面显示下载明细 | open |\n\n"
            + grid())


def run_check(fn, root):
    report = V.Report()
    fn(root, {}, report)
    return report


def lines(report):
    return "\n".join(line for _, _, ls in report.rows for line in ls)


class IntentPreflightIntakeTest(unittest.TestCase):
    def test_light_intent_card_is_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = os.path.join(tmp, "openspec", "changes", "cc-sample")
            os.makedirs(d)
            with open(os.path.join(d, "clarify.md"), "w", encoding="utf-8") as fh:
                fh.write(clarify(risk="low"))
            report = run_check(V.check_intake, tmp)
            self.assertNotIn("意图卡", lines(report), lines(report))

    def test_high_risk_without_evidence_is_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = os.path.join(tmp, "openspec", "changes", "cc-sample")
            os.makedirs(d)
            with open(os.path.join(d, "clarify.md"), "w", encoding="utf-8") as fh:
                fh.write(clarify(risk="high", risk_row="接口：未知；权限：未知"))
            report = run_check(V.check_intake, tmp)
            text = lines(report)
            self.assertIn("意图卡风险行缺证据", text)
            self.assertIn("风险未知项未挂决策", text)

    def test_agent_inference_cannot_be_marked_confirmed(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = os.path.join(tmp, "openspec", "changes", "cc-sample")
            os.makedirs(d)
            with open(os.path.join(d, "clarify.md"), "w", encoding="utf-8") as fh:
                fh.write(clarify(risk="low", agent_source="已确认", agent_evidence=""))
            report = run_check(V.check_intake, tmp)
            text = lines(report)
            self.assertIn("Agent 推断不得标已确认", text)
            self.assertIn("Agent 推断缺验证方式", text)

    def test_unresolved_decision_must_have_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = os.path.join(tmp, "openspec", "changes", "cc-sample")
            os.makedirs(d)
            with open(os.path.join(d, "clarify.md"), "w", encoding="utf-8") as fh:
                fh.write(clarify(risk="low", decision="要不要支持批量？", decision_evidence=""))
            report = run_check(V.check_intake, tmp)
            self.assertIn("未决决策未标 Q/OQ/A/N/A", lines(report))

    def test_non_goal_without_reason_is_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = os.path.join(tmp, "openspec", "changes", "cc-sample")
            os.makedirs(d)
            with open(os.path.join(d, "clarify.md"), "w", encoding="utf-8") as fh:
                fh.write(clarify(risk="low", non_goal="无"))
            report = run_check(V.check_intake, tmp)
            self.assertIn("非目标写「无」但无理由", lines(report))

    def test_distributed_risk_requires_distributed_dimension(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = os.path.join(tmp, "openspec", "changes", "cc-sample")
            os.makedirs(d)
            risk_row = ("接口：是（`docs/api.md`）；数据：是（schema）；安全：否；权限：否；"
                        "性能：否；并发·分布式：是（`docs/events.md`）；故障恢复：未知（Q2）")
            with open(os.path.join(d, "clarify.md"), "w", encoding="utf-8") as fh:
                fh.write(clarify(risk="high", risk_row=risk_row, test_dims="normal"))
            report = run_check(V.check_intake, tmp)
            self.assertIn("测试维度缺 distributed", lines(report))


def trace_doc(intent_row=True, req_rows=True, design="design.md 第 2 节"):
    lines = ["# Requirement Trace: cc-sample", ""]
    if intent_row:
        lines += ["## 0. 意图 → 需求映射", "",
                  "| INT-ID | 用户目标 / 业务结果 | REQ-ID | 状态 | 证据 / 备注 |",
                  "|---|---|---|---|---|",
                  "| INT-1 | 按钮文案 | REQ-1 | mapped | clarify.md §0″ |", ""]
    if req_rows:
        lines += ["## 1. REQ 追溯", "",
                  "| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |",
                  "|---|---|---|---|---|---|",
                  f"| REQ-1 | {design} | T01 | AS-1 | evidence/ | mapped |", ""]
    return "\n".join(lines)


class IntentTraceTest(unittest.TestCase):
    def _fixture(self, tmp, trace_text, with_selection=False):
        d = os.path.join(tmp, "openspec", "changes", "cc-sample")
        os.makedirs(d)
        with open(os.path.join(d, "clarify.md"), "w", encoding="utf-8") as fh:
            fh.write(clarify(risk="low"))
        with open(os.path.join(d, "requirement-trace.md"), "w", encoding="utf-8") as fh:
            fh.write(trace_text)
        if with_selection:
            with open(os.path.join(d, "selection-matrix.md"), "w", encoding="utf-8") as fh:
                fh.write("# Selection\n\n| 候选 | 结论 |\n|---|---|\n| A | 选 A |\n")
        return d

    def test_intent_mapping_gap_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._fixture(tmp, trace_doc(intent_row=False))
            report = run_check(V.check_trace, tmp)
            self.assertIn("缺「意图 → 需求映射」", lines(report))

    def test_req_must_trace_back_to_intent(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = self._fixture(tmp, trace_doc())
            # remove INT-1 from mapping but keep REQ-1
            text = trace_doc().replace(
                "| INT-1 | 按钮文案 | REQ-1 | mapped | clarify.md §0″ |\n", "")
            with open(os.path.join(d, "requirement-trace.md"), "w", encoding="utf-8") as fh:
                fh.write(text)
            report = run_check(V.check_trace, tmp)
            self.assertIn("REQ REQ-1 未回溯意图", lines(report))

    def test_architecture_link_required_when_selection_exists(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._fixture(tmp, trace_doc(design="design.md 第 2 节"), with_selection=True)
            report = run_check(V.check_trace, tmp)
            self.assertIn("未链接架构决策/选型", lines(report))

    def test_architecture_link_accepts_selection(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._fixture(tmp, trace_doc(design="selection-matrix.md §3 / ADR-0001"),
                          with_selection=True)
            report = run_check(V.check_trace, tmp)
            self.assertNotIn("未链接架构决策/选型", lines(report))


def test_strategy(with_distributed=False, valid_distributed=False):
    lines = [
        "# Test Strategy: cc-sample", "",
        "## 1. 风险分层", "",
        "| 风险项 | 层级 | 依据 |", "|---|---|---|", "| 数据一致性 | 低 | 无共享状态 |", "",
        "## 4′. 结构性风险 → 用例 → 断言", "",
        "| 信号 ID | 识别信号 | 触发证据 | 应推导用例 | 断言口径 | 层次 L1/L2/L3 | 环境 / 工具 | 绑定 AS-id |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for i in range(1, 8):
        lines.append(f"| S{i} | 信号{i} | 未触发: 无触发路径 | — | — | L1 | — | N/A: 无 |")
    lines += ["", "## 4″. 反向验证", "", "> N/A: 无触发信号，无需反向验证", ""]
    if with_distributed:
        lines += ["## 4‴. 分布式 / 并发场景推导", "",
                  "| 场景 ID | 场景 | 触发信号 / 证据 | 应推导用例 | 可观察断言 | 层次 L1/L2/L3 | 环境 / 工具 | 绑定 AS-id | 状态 |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for i in range(1, 8):
            if valid_distributed:
                lines.append(f"| D{i} | 场景{i} | 线上重复/乱序证据 | 用例{i} | 最终状态与计数 | L3 | 本地消息代理 | AS-{i} | planned |")
            else:
                lines.append(f"| D{i} | 场景{i} | 证据 | 用例{i} | 成功 | L9 | 工具 | 无 | done |")
        lines.append("")
    return "\n".join(lines)


class DistributedScenarioTest(unittest.TestCase):
    def _fixture(self, tmp, strategy):
        d = os.path.join(tmp, "openspec", "changes", "cc-sample")
        os.makedirs(d)
        with open(os.path.join(d, "test-strategy.md"), "w", encoding="utf-8") as fh:
            fh.write(strategy)
        with open(os.path.join(d, "risk-profile.md"), "w", encoding="utf-8") as fh:
            fh.write(
                "| signal-id | 类别 | 是否命中 | 证据 | 影响 |\n"
                "|---|---|---|---|---|\n"
                "| concurrency-distributed | 并发 / 分布式 | 是 | docs/events.md | 高 |\n")
        return d

    def test_distributed_signal_requires_section(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._fixture(tmp, test_strategy(with_distributed=False))
            report = run_check(V.check_fault_derivation, tmp)
            self.assertIn("分布式信号命中但缺 §4‴", lines(report))

    def test_distributed_section_rejects_unobservable_assertions(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._fixture(tmp, test_strategy(with_distributed=True, valid_distributed=False))
            report = run_check(V.check_fault_derivation, tmp)
            text = lines(report)
            self.assertIn("断言不可观察", text)
            self.assertIn("状态 'done' 非法", text)

    def test_distributed_section_accepts_observable_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._fixture(tmp, test_strategy(with_distributed=True, valid_distributed=True))
            report = run_check(V.check_fault_derivation, tmp)
            self.assertNotIn("§4‴", lines(report), lines(report))


if __name__ == "__main__":
    unittest.main()
