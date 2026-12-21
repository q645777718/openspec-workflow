#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""osw new —— 轻量 change 脚手架（S5）

原来 ``new_change.py`` 一次生成 **16 个空文档**，逼着人先填空再倒推。
个人 harness 只需要 **3 个人写产物**，其余由工具自动产出：

======================  ======================  ==============
文件                    谁写                    用途
======================  ======================  ==============
``issue.md``            人                     现状 / 可感知变化 / 复现
``plan.md``             人                     DoD（可判定）+ 反向用例
``design.md``           人                     现状证据 + 候选 + 取舍
``review.md``           冷评审（osw review）
``checks.json``        ``osw check --out``
``verdict.json``       ``osw verify --out``
``MANIFEST.json``       归档
======================  ======================  ==============

同时初始化 ``.harness/state.json``（阶段状态机，见 ``osw_state.py``）。

用法::

    python3 scripts/osw_new.py --target /abs/repo --name csv-paging \\
        --title "CSV 导出加分页" [--force]

退出码：``0`` 创建成功；``1`` 已存在 / 目标非法；``2`` 参数错误。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import osw_state as S  # noqa: E402

ISSUE = """# Issue: {title}

## 需求来源

- 原话：{title}
- 提出人 / 日期：

## 现状（可核对）

- 相关文件：`path/to/file.py:1`（待补）
- 现有行为：

## 用户可感知变化

-

## 复现方式

```bash
# 最小复现命令
```

## 影响面

- 涉及模块：
- 是否破坏兼容：否 / 是（说明）
- 是否需要迁移：
"""

PLAN = """# Plan: {title}

## Definition of Done（每条必须可判定）

| id | Given | When | Then | 验证命令 |
|----|-------|------|------|----------|
| D1 |  |  |  | `pytest -k ...` |

## 反向用例（由验收方写，开发方不看）

| id | 场景 | 期望 |
|----|------|------|
| N1 | 边界： | 拒绝 / 报错 |
| N2 | 权限： | 403 |

## 非功能

- 性能：
- 兼容性：
- 可观测性：

## 任务分解

- [ ] T1
- [ ] T2

## 验收命令

```bash
.venv/bin/python scripts/osw.py check --profile core
```
"""

DESIGN = """# Design: {title}

## 现状证据（必须带 path:line）

-

## 候选方案

### 方案 A

- 做法：
- 优点：
- 缺点：

### 方案 B

- 做法：
- 优点：
- 缺点：

## 取舍

- 选择：A / B
- 理由：
- **被否决方案的理由**（必填）：

## 影响面

- 改动文件：
- 数据 / 接口兼容：
- 回滚方式：
"""

TEMPLATES: dict[str, str] = {
    "issue.md": ISSUE,
    "plan.md": PLAN,
    "design.md": DESIGN,
}


def scaffold_openspec(target: Path) -> list[str]:
    """把普通仓库补成 openspec 仓（``openspec/changes/`` + 最小 ``config.yaml``）。

    为什么需要：README 首屏第一条命令是 ``osw new --target /path/to/repo``，
    但旧实现要求 ``<target>/openspec`` 已存在 ⇒ 新用户照抄必失败。
    这里只补**必要骨架**，不生成规则集副本（规则集由本工具仓提供）。
    """
    made: list[str] = []
    changes = target / "openspec" / "changes"
    if not changes.is_dir():
        changes.mkdir(parents=True, exist_ok=True)
        made.append("openspec/changes/")
    cfg = target / "openspec" / "config.yaml"
    if not cfg.is_file():
        cfg.write_text(
            "# openspec-workflow 最小配置（osw new 自动生成）\n"
            f"name: {target.name}\n"
            "revision_set:\n"
            "  - AGENTS.md\n"
            "gates: {}\n",
            encoding="utf-8",
        )
        made.append("openspec/config.yaml")
    return made


def create(target: Path, name: str, title: str, *, force: bool = False) -> dict:
    change = (target / "openspec" / "changes" / name).resolve()
    if change.exists() and not force:
        raise S.StateError(f"已存在：{change}（需要覆盖请加 --force）")

    made = scaffold_openspec(target)
    change.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for filename, template in TEMPLATES.items():
        path = change / filename
        if path.exists() and not force:
            continue
        path.write_text(template.replace("{title}", title or name), encoding="utf-8")
        written.append(filename)

    state = S.init(change, force=True)
    # delta-parity：增量路由声明写进被跟踪配置（默认有增量；纯重构由作者改为 true）
    decl = change / ".openspec.yaml"
    if decl.is_file():
        text = decl.read_text(encoding="utf-8")
        if "skip_specs:" not in text:
            decl.write_text(text.rstrip("\n") + "\nskip_specs: false\n", encoding="utf-8")
    else:
        decl.write_text(f"name: {name}\nskip_specs: false\n", encoding="utf-8")
    return {"change": str(change), "written": written, "current": state["current"],
            "scaffolded": made}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="osw new", description="轻量 change 脚手架（3 文件）")
    parser.add_argument("--target", default="",
                        help="目标仓根目录（缺省：$OSW_REPO 或当前目录）")
    parser.add_argument("--name", required=True, help="change 名（kebab-case）")
    parser.add_argument("--title", default="", help="一句话标题")
    parser.add_argument("--force", action="store_true", help="覆盖已存在的文件")
    args = parser.parse_args(argv)

    # 目标仓**不要求**已有 openspec/（下面会自动补骨架），故不能用 resolve_repo
    target = Path(args.target).expanduser().resolve() if args.target else Path.cwd().resolve()
    if not target.is_dir():
        print(f"❌ 目标目录不存在：{target}", file=sys.stderr)
        return 1
    if not (target / "openspec").is_dir():
        # 不再拒绝：普通仓库也能起步（自动补最小骨架，并在输出里说明补了什么）
        print(f"· 目标尚无 openspec/ ⇒ 自动初始化最小骨架：{target / 'openspec'}")

    try:
        result = create(target, args.name, args.title, force=args.force)
    except S.StateError as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 1

    print(f"✅ {result['change']}")
    if result.get("scaffolded"):
        print(f"   已补骨架 = {', '.join(result['scaffolded'])}")
    print(f"   人写产物 = {', '.join(result['written']) or '(已存在，跳过)'}")
    print("   状态机   = .harness/state.json")
    # HITL 硬门禁：新 change 一开始就是已配置状态，避免「未初始化即放行」。
    try:
        from wf.decision import write_config as _write_gate_config

        payload = _write_gate_config(result["change"], enabled=True,
                                     phase_requirements_mode="all")
        print(f"   决策门禁 = .flow/decision-gate.json"
              f"（enabled={payload['enabled']}，"
              f"phase_requirements_mode={payload['phase_requirements_mode']}）")
    except Exception as exc:  # noqa: BLE001 - 失败必须可见，不得静默降级
        print(f"   ❌ 决策门禁初始化失败：{type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print("   下一步   = 填 plan.md 的 DoD，再 `osw state advance --phase S0`")
    return 0


if __name__ == "__main__":
    sys.exit(main())
