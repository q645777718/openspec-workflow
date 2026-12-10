#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""在目标仓创建 change 脚手架（不伪造通过；风险信号默认“未知”，必须先评估）。

用法：
    python3 scripts/new_change.py --target DIR --name my-change --tier light \
        [--title "一句话"] [--tasks 2]

创建：
    <target>/openspec/changes/<name>/
      risk-profile.md         # 信号默认“未知” ⇒ flow_gate start 会要求评估
      clarify.md / assumptions.md / open-questions.md
      design.md / execution-contract.md / acceptance-samples.md
      equivalence-inventory.md / acceptance-attack-list.md / human-brief.md
      constituent-depth.md / test-strategy.md / requirement-trace.md
      specs/<name>/spec.md
      workpad.md / .openspec.yaml
      task-graph.json        # 仅 --tasks N 时

退出码：0 创建成功；1 已存在/缺配置；2 参数错误。
"""

from __future__ import annotations

import argparse
import json
import os
import socket
import sys

WORKFLOW_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(WORKFLOW_ROOT, "scripts"))
import risk_profile as RP  # noqa: E402


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def risk_profile_text(name, tier, title, cfg):
    overview = {
        "light": [("受影响能力数", "1"), ("受影响模块数", "1")],
        "standard": [("受影响能力数", "1"), ("受影响模块数", "2")],
        "high": [("受影响能力数", "2"), ("受影响模块数", "3")],
    }[tier]
    lines = [f"# Risk Profile: {name}", "", f"**Change**: `{name}`", f"**声明档位**: `{tier}`",
             f"**判定依据**: {title}（待补：风险信号与影响面证据）", "", "## 1. 变更概览", "",
             "| 项 | 值 |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in overview]
    lines += ["| 是否改变对外接口 | 否 |", "| 是否改变数据结构 / 迁移 | 否 |",
              "| 是否触及权限 / 安全 | 否 |", "| 是否涉及并发 / 分布式 / 顺序 | 否 |", "",
              "## 2. 风险信号表", "", "| signal-id | 类别 | 是否命中 | 证据 | 影响 |",
              "|---|---|---|---|---|"]
    for sig in cfg["signals"]:
        lines.append(f"| {sig['id']} | {sig['label']} | 未知 | 待评估：{sig['label']} | — |")
    lines += ["", "## 3. 档位判定", "", "- 计算档位: `<运行 flow_gate.py start 后填写>`",
              f"- 声明档位: `{tier}`", "- 一致: `<true / false>`", "- 升级理由: `—`", "",
              "## 5. 不可走轻量路线的理由（声明 light 时必填）", "",
              "- 待评估：若存在硬信号或证据不足，必须升 standard/high。", ""]
    return "\n".join(lines)


def workpad_text(target, name):
    host = socket.gethostname().split(".")[0]
    return "\n".join([
        f"{host}:{os.path.abspath(target)}@nogit",
        f"target={os.path.abspath(target)}@nogit",
        f"change={name}", "",
        "## 门禁记录", "",
        "| gate-id | 被审产物集 | baseline-hash | 结论 | mode | attempt | 时间戳 | verified |",
        "|---------|-----------|---------------|------|------|---------|--------|----------|", "",
        "## 进度", "",
        "| change | phase | agent | ticket | attempt |",
        "|--------|-------|-------|--------|---------|", "",
        "### 申报（删除 / 改名）", "",
        "### Confusions", "",
    ])


def task_graph_text(name, count, tier):
    tasks = []
    for i in range(1, count + 1):
        tid = f"T{i:02d}"
        tasks.append({
            "task_id": tid,
            "title": f"{name} 子任务 {i}",
            "goal": f"交付 {name} 的第 {i} 个可独立验收切片",
            "scope": "待填：本票范围内 / 范围外",
            "inputs": [{"artifact": "execution-contract.md", "version": "revision:待填"}],
            "outputs": [f"src/{name}/task{i}/__init__.py"],
            "acceptance": ["待填：可判定的验收条件"],
            "owner": "engineering-backend-architect",
            "depends_on": [] if i == 1 else [f"T{i-1:02d}"],
            "write_set": [f"src/{name}/task{i}/", f"tests/{name}/task{i}/"],
            "test_command": "python3 -m unittest discover -s tests -p 'test_*.py'",
            "expected_evidence": [f"evidence/{tid}-test-results.md"],
            "collaboration": "serial",
            "status": "pending",
            "status_log": [{"at": "2026-01-01T00:00:00Z", "from": "", "to": "pending",
                            "reason": "任务创建"}],
        })
    return json.dumps({
        "version": 1, "change": name, "authority": "workpad",
        "collaboration": {"mode": "serial",
                          "rationale": "默认串行；只有写集不重叠且契约清楚时才改 isolated_parallel。",
                          "platform_supports_parallel": False},
        "integration_review": {"reviewer": "engineering-code-reviewer", "verdict": "not_evaluated",
                               "scope": [t["task_id"] for t in tasks],
                               "cross_task_checks": ["跨任务接口", "共享状态", "重复实现", "契约兼容",
                                                     "完整测试结果"],
                               "findings": [], "basis": "任务未完成，尚未整体审查。",
                               "not_evaluated_reason": "等待任务完成"},
        "tasks": tasks,
    }, ensure_ascii=False, indent=2) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="创建 change 脚手架")
    ap.add_argument("--target", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--tier", choices=("light", "standard", "high"), required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--tasks", type=int, default=0)
    args = ap.parse_args(argv)

    target = os.path.abspath(args.target)
    name = args.name.strip()
    if not name or any(ch in name for ch in "/\\ "):
        print("FAIL: change 名不能为空或含路径字符", file=sys.stderr)
        return 2
    change = os.path.join(target, "openspec", "changes", name)
    if os.path.exists(change):
        print(f"FAIL: 已存在 {change}", file=sys.stderr)
        return 1
    cfg = RP.load_config(WORKFLOW_ROOT)
    title = args.title or f"{name}（待补一句话目标）"
    files = {
        "risk-profile.md": risk_profile_text(name, args.tier, title, cfg),
        "clarify.md": (
            f"# Clarify: {name}\n\n"
            "## 0″. 意图理解卡（Intent Preflight）\n\n"
            "| 项 | 内容 | 来源/状态 | 证据 / 去向 |\n"
            "|----|------|-----------|-------------|\n"
            "| INT-1 用户目标 / 业务结果 | 待填 | 未知 | 待填 |\n"
            "| 用户 / 角色 | 待填 | 未知 | 待填 |\n"
            "| 核心流程与范围 | 待填 | 未知 | 待填 |\n"
            "| 明确约束 | 待填 | 未知 | 待填 |\n"
            "| 非目标（不擅自扩展） | 待填 | 未知 | 待填 |\n"
            "| 已确认事实 | 待填 | 仓库事实 | 待填 |\n"
            "| Agent 推断（待验证） | 待填 | Agent 推断 | 待填 |\n"
            "| 待确认假设 | 待填 | 假设 | assumptions.md |\n"
            "| 未决决策 | 待填 | 未知 | open-questions.md |\n"
            "| 风险：接口 / 数据 / 安全 / 权限 / 性能 / 并发·分布式 / 故障恢复 | 待填 | 未知 | risk-profile.md |\n"
            "| 验收条件 | 待填 | 未知 | 待填 |\n"
            "| 测试维度 | 待填 | 未知 | test-strategy.md |\n"
            "| 风险档位与证据 | 待填 | 未知 | risk-profile.md |\n\n"
            "## 1′. 需求条目\n\n"
            "| REQ-ID | 需求陈述 | 来源 | 优先级 | 验收信号 | 状态 |\n"
            "|---|---|---|---|---|---|\n"
            "| REQ-1 | 待填 | 推断 | P0 | 待填 | open |\n\n"
            "## 覆盖网格\n\n待填：10 维适用性与 Missing 处置。\n"),
        "assumptions.md": f"# Assumptions: {name}\n\n| id | 假设 | 状态 | owner | 到期 |\n|---|---|---|---|---|\n| A1 | 待填 | open | product-manager | 待填 |\n",
        "open-questions.md": f"# Open Questions: {name}\n\n- 待填（无则写“无”并给理由）\n",
        "design.md": f"# Design: {name}\n\n## 0. 设计会话\n\n待填 S1–S5。\n\n## Seam\n\n待填。\n",
        "execution-contract.md": f"# Execution Contract: {name}\n\n**Change**: `{name}`\n**Status**: designed\n**输入**: proposal/design/spec/acceptance-samples\n\n## 票\n\n| Title | What it delivers | 执行者 | Blocked by | Status | attempt | implementation notes | Acceptance criteria |\n|---|---|---|---|---|---|---|---|\n| 待填 | 待填 | — | — | ready-for-agent | 0 | 待填 | 待填 |\n",
        "acceptance-samples.md": f"# Acceptance Samples: {name}\n\n## positive\n\n- 待填\n\n## negative\n\n- 待填\n",
        "equivalence-inventory.md": f"# Equivalence Inventory: {name}\n\n| 类 | 取值 | 样本 |\n|---|---|---|\n| 待填 | 待填 | 待填 |\n",
        "acceptance-attack-list.md": f"# Acceptance Attack List: {name}\n\n| 攻击 | 结论 | owner |\n|---|---|---|\n| 待填 | 待填 | testing-acceptance-adversary |\n",
        "human-brief.md": f"# Human Brief: {name}\n\n## 一句话\n\n{title}\n\n## 扫读\n\n- 范围：待填\n- 门禁：G0–G4（归档另加 G5）\n",
        "constituent-depth.md": "> N/A: 待填（若本变更无可评构成深度，请给出真实理由；否则替换为构成深度表）\n",
        "test-strategy.md": "> N/A: 待填（若本变更无测试策略需求，请给出真实理由；否则替换为测试策略）\n",
        "requirement-trace.md": (
            f"# Requirement Trace: {name}\n\n"
            "## 0. 意图 → 需求映射\n\n"
            "| INT-ID | 用户目标 / 业务结果 | REQ-ID | 状态 | 证据 / 备注 |\n"
            "|---|---|---|---|---|\n"
            "| INT-1 | 待填 | REQ-1 | mapped | clarify.md §0″ |\n\n"
            "## 1. REQ 追溯\n\n"
            "| REQ-ID | 设计/ADR | 任务 | AS/测试 | 证据 | 状态 |\n"
            "|---|---|---|---|---|---|\n"
            "| REQ-1 | 待填 | T01 | AS-1 | 待填 | mapped |\n"),
        f"specs/{name}/spec.md": f"# {name}\n\n## Requirement\n\n待填：可验证的需求。\n\n### Validation Matrix\n\n| 验证项 | 方式 |\n|---|---|\n| 待填 | 待填 |\n\n### Definition of Done\n\n- [ ] 待填\n",
        "workpad.md": workpad_text(target, name),
        ".openspec.yaml": (
            f"name: {name}\nstatus: aligned\n"
            "capability_profile: current-2026-11\n"
            "requirement_hardening: true\n"
            "codebase_aware: true\n"
            "decision_gate: true\n"
            "audit_evidence: true\n"
            "gate_binding: required\n"
            "acceptance_closure: true\n"),
    }
    if args.tasks:
        files["task-graph.json"] = task_graph_text(name, args.tasks, args.tier)
    for rel, body in files.items():
        write(os.path.join(change, rel), body)
    print(f"PASS: created {change}（tier={args.tier}, files={len(files)}）")
    print("下一步：填写风险信号与影响面，然后运行 flow_gate.py start（默认签名“未知”会要求评估）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
