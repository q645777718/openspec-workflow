#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reproducible intent-loop demo: one light change and one high-risk distributed change.

Creates a temporary target repository, writes the Phase 0 intent card, requirement
trace, risk profile and test strategy, then runs the real validators:

    verify.py intake / trace / fault-derivation / clarify
    flow_gate.py start

Evidence is written to docs/testing/evidence/intent-loop/ (or --out).
The demo does not call a model and does not claim intent-recognition improvement.

Usage:
    python3 scripts/intent_loop_demo.py [--out DIR] [--keep-target]

Exit codes: 0 all expected checks passed; 1 a check failed; 2 setup error.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import risk_profile as RP  # noqa: E402
import verify as V  # noqa: E402

VERIFY = os.path.join(ROOT, "scripts", "verify.py")
FLOW_GATE = os.path.join(ROOT, "scripts", "flow_gate.py")
DEFAULT_OUT = os.path.join(ROOT, "docs", "testing", "evidence", "intent-loop")


def write(path: str, text: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def grid(states=None):
    states = states or {}
    lines = ["## 覆盖网格", "", "| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |",
             "|---|------|--------|--------|------|-----------|"]
    for i, dim in enumerate(V.CC_GRID_DIMENSIONS, 1):
        st = states.get(dim, "Clear")
        lines.append(f"| {i} | {dim} | 本变更 {dim} | 必答 | {st} | 已核对：{dim} 无未决缺口 |")
    return "\n".join(lines) + "\n"


def risk_profile_text(name: str, tier: str, hard_hits: set[str], why: str) -> str:
    cfg = RP.load_config(ROOT)
    overview = {
        "light": [("受影响能力数", "1"), ("受影响模块数", "1"),
                  ("是否改变对外接口", "否"), ("是否改变数据结构 / 迁移", "否"),
                  ("是否触及权限 / 安全", "否"), ("是否涉及并发 / 分布式 / 顺序", "否")],
        "high": [("受影响能力数", "2"), ("受影响模块数", "3"),
                 ("是否改变对外接口", "否"), ("是否改变数据结构 / 迁移", "否"),
                 ("是否触及权限 / 安全", "否"), ("是否涉及并发 / 分布式 / 顺序", "是")],
    }[tier]
    lines = [f"# Risk Profile: {name}", "", f"**Change**: `{name}`",
             f"**声明档位**: `{tier}`", f"**判定依据**: {why}", "",
             "## 1. 变更概览", "", "| 项 | 值 |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in overview]
    lines += ["", "## 2. 风险信号表", "",
              "| signal-id | 类别 | 是否命中 | 证据 | 影响 |",
              "|---|---|---|---|---|"]
    for sig in cfg["signals"]:
        sid = sig["id"]
        hit = "是" if sid in hard_hits else "否"
        ev = ("docs/events.md：订单事件消费与库存扣减；线上重复扣减/旧覆盖"
              if sid in hard_hits else
              f"已核对：本变更未触及 {sig['label']}")
        lines.append(f"| {sid} | {sig['label']} | {hit} | {ev} | — |")
    lines += ["", "## 3. 档位判定", "", f"- 计算档位: `{tier}`",
              f"- 声明档位: `{tier}`", "- 一致: `true`", "- 升级理由: `—`", "",
              "## 4. 必留产物与门禁", "",
              "| 项 | 类型 | 必需 | 落点 | 状态 |", "|----|------|------|------|------|",
              "| G0 | gate | yes | workpad 门禁记录 | pending |",
              "| G2 | gate | yes | workpad 门禁记录 | pending |",
              "| G3 | gate | yes | workpad 门禁记录 | pending |",
              "| G4 | gate | yes | workpad 门禁记录 | pending |",
              "| G5 | gate | yes | workpad 门禁记录 | pending |",
              "| 相关测试 | artifact | yes | `evidence/test-results.md` | pending |", "",
              "## 5. 不可走轻量路线的理由（声明 light 时必填）", "",
              ("- N/A（无硬信号、影响面可证有限）" if tier == "light"
               else "- 命中 `concurrency-distributed` 硬信号 ⇒ 必须 high"), "",
              "## 6. 升级触发条件", "",
              "- 新增权限/数据迁移/对外接口不兼容/并发或分布式信号时升级。", ""]
    return "\n".join(lines)


INTENT_ROWS_LIGHT = [
    ("INT-1 用户目标 / 业务结果", "把订单详情页「导出」按钮文案改为「下载明细」", "用户确认", "REQ-1"),
    ("用户 / 角色", "运营在订单详情页下载明细", "用户确认", "对话"),
    ("核心流程与范围", "订单详情页按钮 → 点击下载；仅前端文案", "仓库事实", "`templates/order.html`"),
    ("明确约束", "只改前端文案，不改接口", "用户确认", "对话"),
    ("非目标（不擅自扩展）", "不改导出接口、权限与导出格式", "用户确认", "对话"),
    ("已确认事实", "按钮文案在模板中维护", "仓库事实", "`templates/order.html`"),
    ("Agent 推断（待验证）", "按钮位置与交互不变", "Agent 推断", "已运行 `python3 -m unittest tests`"),
    ("待确认假设", "A1：仅换展示文案", "假设", "assumptions.md"),
    ("未决决策", "无（已核对：需求明确）", "未知", "无"),
    ("风险：接口 / 数据 / 安全 / 权限 / 性能 / 并发·分布式 / 故障恢复",
     "接口：否（`docs/api.md`）；数据：否；安全：否；权限：否；性能：否；并发·分布式：否；故障恢复：否",
     "仓库事实", "risk-profile.md"),
    ("验收条件", "页面显示「下载明细」", "用户确认", "AS-1"),
    ("测试维度", "normal", "仓库事实", "test-strategy.md"),
    ("风险档位与证据", "light（`risk-profile.md`）", "risk-profile", "risk-profile.md"),
]

INTENT_ROWS_HIGH = [
    ("INT-1 用户目标 / 业务结果", "库存扣减正确，重复与旧事件不破坏状态", "用户确认", "REQ-1"),
    ("用户 / 角色", "库存服务消费订单事件", "仓库事实", "`docs/events.md`"),
    ("核心流程与范围", "订单事件 → 库存扣减；重复/乱序防护", "仓库事实", "`docs/events.md`"),
    ("明确约束", "至少一次投递；需要可复跑测试", "用户确认", "对话"),
    ("非目标（不擅自扩展）", "不重构订单服务或库存模型", "用户确认", "对话"),
    ("已确认事实", "线上出现重复扣减与旧事件覆盖", "仓库事实", "`docs/incidents/stock.md`"),
    ("Agent 推断（待验证）", "需要消费端幂等键", "Agent 推断", "`docs/events.md` + 集成测试"),
    ("待确认假设", "A1：事件至少一次投递", "假设", "assumptions.md"),
    ("未决决策", "Q1：幂等键与旧事件判序规则", "未知", "clarify §3 / Q1"),
    ("风险：接口 / 数据 / 安全 / 权限 / 性能 / 并发·分布式 / 故障恢复",
     "接口：否（`docs/api.md`）；数据：是（`docs/schema.sql`）；安全：否；权限：否；性能：否；"
     "并发·分布式：是（`docs/events.md`）；故障恢复：是（`docs/events.md`）",
     "仓库事实", "risk-profile.md"),
    ("验收条件", "重复只扣一次；乱序/旧事件不覆盖新状态", "用户确认", "AS-1"),
    ("测试维度", "normal / exception / distributed", "仓库事实", "test-strategy.md"),
    ("风险档位与证据", "high（`risk-profile.md`）", "risk-profile", "risk-profile.md"),
]


def clarify_text(name: str, tier: str, rows, question: str = "无待澄清问题"):
    risk = "low" if tier == "light" else "high"
    unknown = "low" if tier == "light" else "medium"
    surfaces = "UI" if tier == "light" else "async"
    lines = [f"# Clarify: {name}", "",
             "## 0. 需求画像", "",
             "| 字段 | 值 |", "|------|-----|",
             f"| 需求类型 | enhancement |", f"| 变更面 | {surfaces} |",
             f"| 风险等级 | {risk} |", f"| 未知度 | {unknown} |",
             "| 必答维度 | 1 |", "| 可 N/A 维度及理由 | 无（已核对：全部维度已扫描） |",
             "| 本轮问题预算 | 1 |", "| 停止条件 | 用户确认 |", "",
             "## 0″. 意图理解卡（Intent Preflight）", "",
             "| 项 | 内容 | 来源/状态 | 证据 / 去向 |",
             "|----|------|-----------|-------------|"]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    lines += ["", "## 1′. 需求条目", "",
              "| REQ-ID | 需求陈述 | 来源 | 优先级 | 验收信号 | 状态 |",
              "|---|---|---|---|---|---|",
              "| REQ-1 | 交付用户确认的业务结果 | 用户 | P0 | 验收样本 AS-1 可观察 | open |", ""]
    lines.append(grid({"边界与失败处理": "Clear"}))
    lines += ["## 2′. 歧义扫描", "",
              "> N/A: 未知度 low/medium 且风险未达 high/critical；已核对无两种合理解释。" if tier == "light"
              else "> N/A: 已在意图卡与 Q1 中处理幂等/判序；无其他未决歧义。", "",
              "## 2″. 示例映射", "",
              "| 规则 ID | 规则（一句话） | 例子（WHEN…THEN…） | 待决问题 | 落到 |",
              "|---------|----------------|-------------------|----------|------|",
              "| REQ-1 | 业务结果可观察 | WHEN 用户完成操作 THEN 页面/状态可验证 | 无 | AS-1 |", "",
              "## 3. 问题卡", ""]
    if question == "无待澄清问题":
        lines += ["无待澄清问题（已核对：需求与约束明确）。", ""]
    else:
        lines += ["| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 | 默认假设（若用户不答） | 优先级 |",
                  "|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|------------------------|--------|",
                  "| Q1 | 幂等键与旧事件判序规则是什么？ | 幂等策略 | spec/design | 5 | 5 | 25 | 重复扣减 | 旧覆盖新状态 | 待答 | 用户明确 | 无 | P0 |", ""]
    lines += ["## 4. 假设", "",
              "| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |",
              "|----|------|------|------------|----------|-------|------|------|",
              "| A1 | 业务结果可用可观察验收验证 | 用户确认 | 验收偏差 | AS-1 执行 | product-manager | open | 2026-12-31 |", "",
              "## 5. 决策账本", "",
              "| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |",
              "|----|------|------|------|----------|------|",
              "| D1 | 采用意图卡作为 Phase 0 记录 | 已采纳 | 用户 | spec/design/AS | decided |", "",
              "## 6. DoR", "", "- [x] 网格无未处置 Missing", "- [x] 高影响问题已关闭",
              "- [x] 假设有影响与验证", "- [x] 验收可测", "- [x] 非目标明确",
              "- [x] 决策账本可追溯", "- [x] 需求画像已定", "- [x] REQ 条目已编号", "",
              "## 7. 问题召回双统计", "",
              "| 指标 | 计数 | 清单（可写「无」） |", "|------|------|-------------------|",
              "| 漏问 | 0（已核对） | 无 |", "| 加戏 | 0（已核对） | 无 |", ""]
    return "\n".join(lines)


def trace_text(name: str) -> str:
    return f"""# Requirement Trace: {name}

## 0. 意图 → 需求映射

| INT-ID | 用户目标 / 业务结果 | REQ-ID | 状态 | 证据 / 备注 |
|---|---|---|---|---|
| INT-1 | 业务结果 | REQ-1 | mapped | clarify.md §0″ |

## 1. REQ 追溯

| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |
|---|---|---|---|---|---|
| REQ-1 | selection-matrix.md §3 / ADR-0001 | T01 | AS-1 | evidence/T01-test-results.md | mapped |
"""


def test_strategy_light() -> str:
    return """# Test Strategy: intent-light

## 1. 风险分层

| 风险项 | 层级 | 依据 |
|--------|------|------|
| 文案错误 | 低 | 仅展示层 |

## 3. 功能测试范围

AS-1：页面显示「下载明细」。

> fault-derivation N/A: 纯文案变更，无结构性风险信号。
"""


def test_strategy_high() -> str:
    lines = ["# Test Strategy: intent-high", "",
             "## 1. 风险分层", "",
             "| 风险项 | 层级 | 依据 |", "|--------|------|------|",
             "| 重复扣减 / 旧覆盖 | 高 | 线上事故；分布式消费 |", "",
             "## 4′. 结构性风险 → 用例 → 断言", "",
             "| 信号 ID | 识别信号 | 触发证据 | 应推导用例 | 断言口径 | 层次 L1/L2/L3 | 环境 / 工具 | 绑定 AS-id |",
             "|---|---|---|---|---|---|---|---|"]
    for i in range(1, 8):
        if i in (2, 3):
            lines.append(f"| S{i} | 乱序/重复 | docs/events.md | 用例 S{i} | 最终库存与扣减次数 | L2 | 本地消息代理 | AS-1 |")
        else:
            lines.append(f"| S{i} | 信号{i} | 未触发: 无对应路径 | — | — | L1 | — | N/A: 无 |")
    lines += ["", "## 4″. 反向验证", "",
              "| 变异（故意错误的实现） | 应失败的用例 ID | 实际结果（命令 + 输出） | 结论（抓住 / 未抓住） |",
              "|------------------------|-----------------|-------------------------|------------------------|",
              "| 删除幂等判断 | S3 | `python3 -m unittest tests.test_stock` → FAIL 1 | 抓住 |", "",
              "## 4‴. 分布式 / 并发场景推导", "",
              "| 场景 ID | 场景 | 触发信号 / 证据 | 应推导用例 | 可观察断言 | 层次 L1/L2/L3 | 环境 / 工具 | 绑定 AS-id | 状态 |",
              "|---|---|---|---|---|---|---|---|---|"]
    scenarios = [
        ("D1", "重复投递 / 至少一次", "docs/events.md", "重复事件", "库存只扣一次、扣减记录数=1"),
        ("D2", "乱序 / 迟到事件 / 旧覆盖", "docs/incidents/stock.md", "旧事件后到", "最终状态为新状态"),
        ("D3", "重试 / 幂等 / 副作用去重", "docs/events.md", "重试同一事件", "副作用只发生一次"),
        ("D4", "网络分区 / 断连 / 超时", "docs/events.md", "断连后恢复", "积压恢复且无重复扣减"),
        ("D5", "分区再均衡 / 成员变更 / 多实例", "docs/events.md", "多实例消费", "最终库存一致"),
        ("D6", "多进程 / 多副本共享状态", "docs/events.md", "双实例并发", "无丢失更新"),
        ("D7", "故障恢复 / 重启 / 补偿", "docs/events.md", "重启后重放", "最终状态可对账"),
    ]
    for did, scene, ev, case, assertion in scenarios:
        lines.append(f"| {did} | {scene} | {ev} | {case} | {assertion} | L3 | 本地消息代理 | AS-1 | planned |")
    lines.append("")
    return "\n".join(lines)


def assumptions_text(name: str) -> str:
    return f"""# Assumptions: {name}

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 业务结果可用可观察验收验证 | 用户确认 | 验收偏差 | AS-1 执行 | product-manager | open | 2026-12-31 |
"""


def open_questions_text(name: str, high: bool) -> str:
    answer = "Q1 待用户答复" if high else "无（已核对：需求明确）"
    return f"""# Open Questions: {name}

| ID | 问题 | 为什么重要 | 阻塞哪个门禁 | Owner | 截止 | 状态 | 结论 |
|----|------|------------|--------------|-------|------|------|------|
| OQ1 | 幂等键与旧事件判序规则 | 决定正确性 | G0 | product-manager | 2026-12-31 | open | {answer} |
"""


def selection_matrix() -> str:
    return """# Selection Matrix: intent-high

## 3. 决策

| 候选 | 结论 |
|------|------|
| 消费端幂等键 | 选用（ADR-0001） |
| 仅依赖上游去重 | 否决：无法防旧事件覆盖 |
"""


def design_text(name: str) -> str:
    return f"""# Design: {name}

## Seam

库存消费端（订单事件 → 库存扣减）。

## 3. 选型

见 `selection-matrix.md` §3；ADR-0001 记录幂等键决策。
"""


def write_change(target: str, name: str, tier: str):
    change = os.path.join(target, "openspec", "changes", name)
    os.makedirs(change, exist_ok=True)
    hard_hits = {"concurrency-distributed"} if tier == "high" else set()
    why = ("命中并发/分布式硬信号" if tier == "high"
           else "仅前端文案，无硬信号，影响面可证有限")
    rows = INTENT_ROWS_HIGH if tier == "high" else INTENT_ROWS_LIGHT
    write(os.path.join(change, "risk-profile.md"),
          risk_profile_text(name, tier, hard_hits, why))
    write(os.path.join(change, "clarify.md"),
          clarify_text(name, tier, rows,
                       question="Q1 待答" if tier == "high" else "无待澄清问题"))
    write(os.path.join(change, "assumptions.md"), assumptions_text(name))
    write(os.path.join(change, "open-questions.md"), open_questions_text(name, tier == "high"))
    write(os.path.join(change, "requirement-trace.md"), trace_text(name))
    write(os.path.join(change, "test-strategy.md"),
          test_strategy_high() if tier == "high" else test_strategy_light())
    write(os.path.join(change, "design.md"), design_text(name))
    write(os.path.join(change, "selection-matrix.md"), selection_matrix())
    write(os.path.join(change, "acceptance-samples.md"),
          "# Acceptance Samples\n\n## positive\n\n- AS-1：业务结果可观察\n\n## negative\n\n- 失败路径可见\n")
    return change


def run(cmd, out_dir, label):
    proc = subprocess.run(cmd, capture_output=True, text=True)
    log = os.path.join(out_dir, f"{label}.log")
    write(log, "$ " + " ".join(cmd) + "\n" + f"exit={proc.returncode}\n"
          + proc.stdout + proc.stderr)
    return proc.returncode, proc.stdout + proc.stderr, log


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--keep-target", action="store_true")
    args = ap.parse_args(argv)
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)
    target = tempfile.mkdtemp(prefix="intent-loop-demo-")
    try:
        os.makedirs(os.path.join(target, "scripts"), exist_ok=True)
        shutil.copy(os.path.join(ROOT, "scripts", "invariants.json"),
                    os.path.join(target, "scripts", "invariants.json"))
        write(os.path.join(target, "CONTEXT.md"), "# CONTEXT\n\nDemo target.\n")
        light = write_change(target, "intent-light", "light")
        high = write_change(target, "intent-high", "high")

        results = []
        for name, change in (("intent-light", light), ("intent-high", high)):
            for check in ("clarify", "intake", "trace"):
                cmd = [sys.executable, VERIFY, check, "--root", target,
                       "--change", name, "--json"]
                rc, text, log = run(cmd, out, f"{name}-{check}")
                results.append((f"{name}/{check}", rc, log))
            if name == "intent-high":
                cmd = [sys.executable, VERIFY, "fault-derivation", "--root", target,
                       "--change", name, "--json"]
                rc, text, log = run(cmd, out, f"{name}-fault-derivation")
                results.append((f"{name}/fault-derivation", rc, log))
            cmd = [sys.executable, FLOW_GATE, "start", "--change-dir", change, "--phase", "0"]
            rc, text, log = run(cmd, out, f"{name}-flow-gate-start")
            results.append((f"{name}/flow-gate-start", rc, log))

        lines = ["# Intent Loop Demo Evidence", "",
                 f"- generated_at: {datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}",
                 f"- workflow_revision: {subprocess.run(['git', '-C', ROOT, 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip() or 'nogit'}",
                 f"- target: `{target}`", "",
                 "| 检查 | 退出码 | 日志 |", "|------|--------|------|"]
        for label, rc, log in results:
            lines.append(f"| {label} | {rc} | `{os.path.relpath(log, ROOT)}` |")
        lines += ["", "说明：本 demo 只验证产物形状与追踪链可被校验器核对；",
                  "不调用模型、不评分、不声称意图识别能力提升。", ""]
        write(os.path.join(out, "README.md"), "\n".join(lines))
        bad = [r for r in results if r[1] != 0]
        print("\n".join(lines))
        if bad:
            print("FAIL: 以下检查未通过：" + ", ".join(b[0] for b in bad), file=sys.stderr)
            return 1
        print(f"PASS: 证据写入 {os.path.relpath(out, ROOT)}")
        return 0
    finally:
        if args.keep_target:
            print(f"target kept: {target}")
        else:
            shutil.rmtree(target, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
