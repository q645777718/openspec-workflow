#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""osw next —— 阶段上下文供给（Phase 2）

回答一个问题：**agent 现在只该看什么。**

``osw state`` 告诉你"走到哪了"；``osw next`` 把"当前阶段允许知道什么"装成一个
agent brief——只含本阶段产物模板 + 允许的工具 + 已通过阶段的**摘要**（不是全文）。

根治"先填空再倒推"：agent 拿不到未来阶段的模板，就不会提前把它们填成草稿。

用法::

    python3 scripts/osw_next.py --change openspec/changes/<name> [--json] [--out brief.md]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import osw_state as S  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[1]

# 每阶段允许 agent 看到的输入（越少越不容易被带偏）
PHASE_BRIEF: dict[str, dict] = {
    "S0": {
        "goal": "接需求：把用户原话固化成 issue.md",
        "produce": ["issue.md"],
        "may_read": ["用户输入"],
        "tools": [],
        "human": "确认 issue.md 三要素：现状 / 可感知变化 / 复现方式",
    },
    "S1": {
        "goal": "需求对齐：写 plan.md（DoD + 反向用例）",
        "produce": ["plan.md"],
        "may_read": ["issue.md"],
        "tools": [],
        "human": "DoD 签字（卡点 1）——只有人知道'这是不是我要的'",
    },
    "S2": {
        "goal": "架构调研：design.md（现状证据 + 候选 + 取舍）",
        "produce": ["design.md"],
        "may_read": ["issue.md", "plan.md", "codegraph"],
        "tools": ["codegraph"],
        "human": "",
    },
    "S3": {
        "goal": "开发评审：design.md 交冷评审，产出 review.md",
        "produce": ["review.md"],
        "may_read": ["design.md"],
        "tools": ["osw review packet"],
        "human": "",
    },
    "S4": {
        "goal": "实现：按 plan.md 写代码，跑 osw check",
        "produce": ["checks.json"],
        "may_read": ["plan.md", "code"],
        "tools": ["osw check"],
        "human": "",
    },
    "S5": {
        "goal": "测试验收：冷验收 + 人抽查复跑",
        "produce": ["verdict.json"],
        "may_read": ["plan.md（DoD）", "diff", "tests"],
        "tools": ["osw verify"],
        "human": "抽查复跑 1 条 check（卡点 2）",
    },
    "S6": {
        "goal": "归档：MANIFEST + 冻结 + 记忆沉淀",
        "produce": ["MANIFEST.json"],
        "may_read": ["全部已通过产物"],
        "tools": ["osw ship"],
        "human": "",
    },
}


def next_brief(change: Path) -> dict:
    """只给当前阶段；不泄露未来阶段的模板。"""
    change = change.resolve()
    state = S.load(change)
    if state["current"] == "S6":
        phase = "S6"
        done_note = "全链已归档；本次输出为终态复盘"
    else:
        phase = S.next_phase(state["current"])
        done_note = ""
    brief = dict(PHASE_BRIEF[phase])
    passed = [
        {
            "phase": p,
            "owner": state["phases"][p]["owner"],
            "artifacts": sorted(state["phases"][p]["artifacts"]),
        }
        for p in S.PHASES
        if p in state["phases"]
    ]
    missing = S.missing_artifacts(change, phase)
    memory = Path(change).parents[2] / ".osw" / "memory.md"
    return {
        "schema": "osw.next.v1",
        "change": state["change"],
        "current": state["current"],
        "phase": phase,
        "goal": brief["goal"],
        "produce": brief["produce"],
        "may_read": brief["may_read"],
        "tools": brief["tools"],
        "human_gate": brief["human"],
        "missing_artifacts": missing,
        "passed_phases": passed,
        "memory_hints": _memory_hints(memory),
        "note": done_note,
    }


def _memory_hints(memory: Path) -> list[str]:
    """注入跨 change 经验（最多 5 条最新的）。"""
    if not memory.is_file():
        return []
    lines = [
        ln.strip()
        for ln in memory.read_text(encoding="utf-8").splitlines()
        if ln.strip().startswith("- ")
    ]
    return lines[-5:]


def render_md(brief: dict) -> str:
    out = [
        f"# osw next — {brief['change']} → {brief['phase']}",
        "",
        f"**目标**：{brief['goal']}",
        "",
        f"**本阶段产物**：{', '.join(brief['produce'])}",
        f"**允许读取**：{', '.join(brief['may_read'])}",
        f"**允许工具**：{', '.join(brief['tools']) or '（无）'}",
    ]
    if brief["human_gate"]:
        out += ["", f"**人工卡点**：{brief['human_gate']}"]
    if brief["missing_artifacts"]:
        out += ["", f"**缺产物（先补再 advance）**：{', '.join(brief['missing_artifacts'])}"]
    if brief["passed_phases"]:
        out += ["", "## 已通过阶段（摘要）"]
        for p in brief["passed_phases"]:
            out.append(f"- {p['phase']}（{p['owner']}）：{', '.join(p['artifacts'])}")
    if brief["memory_hints"]:
        out += ["", "## 历史经验（来自 .osw/memory.md）"]
        out += brief["memory_hints"]
    if brief["note"]:
        out += ["", f"> {brief['note']}"]
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="osw next", description="阶段上下文供给")
    parser.add_argument("--change", required=True)
    parser.add_argument("--repo", default="",
                        help="目标仓根（缺省：OSW_REPO 或 cwd 向上找到的 openspec 仓）")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--out", default="", help="brief 输出路径")
    args = parser.parse_args(argv)

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import osw_repo

    try:
        repo = osw_repo.resolve_repo(args.repo)
        brief = next_brief(osw_repo.resolve_change(repo, args.change))
    except (S.StateError, osw_repo.RepoError) as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(brief, ensure_ascii=False, indent=2))
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(render_md(brief), encoding="utf-8")
        if not args.json:
            print(f"brief → {args.out}")
    if not args.json and not args.out:
        print(render_md(brief))
    return 0


if __name__ == "__main__":
    sys.exit(main())
