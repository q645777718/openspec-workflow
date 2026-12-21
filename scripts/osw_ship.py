#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""osw ship —— 发布收口（Phase 2）

S5 verdict 为 pass 后的一次性动作（不可重复推进，终态 S6）：

1. 生成 ``MANIFEST.json``（产物 sha256 + verdict 摘要 + 复跑命令）
2. 状态机推进 S6（advance 自带终态/重复防护）
3. ``osw state freeze`` 冻结 change（此后任何改动可检出）
4. ``osw learn`` 把本次经验沉淀进 ``.osw/memory.md``

前置：``verdict.json`` 存在且 ``verdict == "pass"``（known_failure 不算过）。

用法::

    python3 scripts/osw_ship.py --change openspec/changes/<name> [--json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import osw_learn as L  # noqa: E402
import osw_state as S  # noqa: E402


def _declared_skip_specs(change: Path) -> bool:
    """`.openspec.yaml` 声明 skip_specs: true ⇒ 纯重构/文档变更，豁免增量合并。"""
    path = change / ".openspec.yaml"
    if not path.is_file():
        return False
    for raw in path.read_text(encoding="utf-8").splitlines():
        code = raw.split("#", 1)[0].strip()
        if code.startswith("skip_specs:"):
            return code.split(":", 1)[1].strip().lower() in ("true", "yes", "1")
    return False


def ship(change: Path, *, allow_unreviewed: bool = False) -> dict:
    change = change.resolve()
    # HITL 硬门禁：必须在**任何写入之前**判定——否则被拒时已留下 MANIFEST.json。
    S.require_decisions_ok(change, "S5")
    state = S.load(change)
    if state["current"] != "S5":
        raise S.StateError(f"ship 需要 S5（verdict 已过），当前 {state['current']}")

    # S5 记录后 verdict.json 不得再被改动：手改顶层（如 not_evaluated→pass）
    # 正是绕过 --allow-unreviewed 约束的路径；哈希对不上即拒绝。
    recorded = (state["phases"].get("S5") or {}).get("artifacts", {}).get("verdict.json", {})
    want = recorded.get("sha256")
    got = S.sha256_file(change / "verdict.json")
    if want and got != want:
        raise S.StateError(
            "verdict.json 在 S5 记录后被改动（哈希不符）⇒ 拒绝发布。"
            "如为合法重跑：osw verify --out … && osw state advance --phase S5 --force && osw ship"
        )

    verdict = json.loads((change / "verdict.json").read_text(encoding="utf-8"))
    S.check_verdict_shape(verdict)
    status = verdict.get("verdict")
    unreviewed = False
    if status == "not_evaluated":
        # 唯一允许的「未评估」来源 = 没接评审方（review 项）；其余未评估仍属缺陷。
        pending = [c["id"] for c in verdict.get("checks", [])
                   if c.get("status") == "not_evaluated"]
        if not allow_unreviewed:
            raise S.StateError(
                f"verdict=not_evaluated（未评估项：{', '.join(pending) or '?'}）；"
                "不得发布。接评审方后重跑 osw verify，或显式 osw ship --allow-unreviewed"
            )
        if set(pending) - {"review"}:
            raise S.StateError(
                f"未评估项不止 review（{', '.join(pending)}）；--allow-unreviewed 只覆盖冷评审缺失"
            )
        if verdict.get("blocking"):
            raise S.StateError("verdict 仍有阻断项；不得发布")
        unreviewed = True
    elif status != "pass":
        raise S.StateError(f"verdict={status!r} ≠ pass；不得发布")

    # 规格增量合并（路线 b）：必须在 MANIFEST 之前；失败即拒绝发布（不落半成品）。
    # skip_specs 声明豁免；无操作头的能力不自动合并（全篇重写型走人工路径）。
    merge_report: dict = {}
    if not _declared_skip_specs(change):
        from wf.spec_merge import merge_change_specs, register_index
        specs_root = change.parents[1] / "specs"
        merge_report = merge_change_specs(change, specs_root)
        applied = {c: r for c, r in merge_report.items()
                   if not r.get("skipped_full_rewrite")}
        if applied:
            register_index(specs_root, state["change"], applied)

    # 发布声明先落盘：MANIFEST / freeze 的产物哈希必须包含最终状态（current: S6）。
    S.mark_shipped(change)
    manifest = {
        "schema": "osw.manifest.v1",
        "change": state["change"],
        "shipped_at": S._now(),
        "verdict": {
            "verdict": verdict["verdict"],
            # reviewed 由明细推导，不信任任何手写顶层
            "reviewed": {c.get("id"): c.get("status") for c in verdict.get("checks", [])}.get(
                "review") == "pass",
            "checks": {c["id"]: c["status"] for c in verdict.get("checks", [])},
            "known_failures": verdict.get("known_failures", []),
        },
        "artifacts": S._iter_artifacts(change),
        "repro": verdict.get("repro", []),
    }
    (change / "MANIFEST.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    S.advance(change, "S6", by="osw-ship")
    S.freeze(change, reason="osw ship：已发布归档，只读")
    L.append(
        "lesson" if not verdict.get("known_failures") else "decision",
        f"发布成功（checks={len(manifest['verdict']['checks'])}，"
        f"known_failures={verdict.get('known_failures') or '无'}）",
        state["change"],
        root=change.parents[2],
    )
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="osw ship", description="发布收口")
    parser.add_argument("--change", required=True)
    parser.add_argument("--repo", default="",
                        help="目标仓根（缺省：OSW_REPO 或 cwd 向上找到的 openspec 仓）")
    parser.add_argument("--allow-unreviewed", action="store_true",
                        help="verdict=not_evaluated 且仅缺冷评审时仍发布；MANIFEST 记 reviewed=false")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import osw_repo

    try:
        repo = osw_repo.resolve_repo(args.repo)
        manifest = ship(osw_repo.resolve_change(repo, args.change),
                        allow_unreviewed=args.allow_unreviewed)
    except (S.StateError, osw_repo.RepoError, FileNotFoundError,
            json.JSONDecodeError) as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps({"shipped": True, "artifacts": len(manifest["artifacts"])}, indent=2))
    else:
        print(f"🚀 已发布 {manifest['change']}")
        if manifest["verdict"].get("reviewed") is False:
            print("   ⚠ 未执行冷评审（--allow-unreviewed）；MANIFEST 已记 reviewed=false")
        print(f"   MANIFEST = {len(manifest['artifacts'])} 份产物哈希")
        print("   S6 已推进，change 已冻结（只读）")
        print("   经验已沉淀 .osw/memory.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
