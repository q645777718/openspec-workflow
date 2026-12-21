#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""osw —— 个人 harness 命令面（S3：core 分级 + 快速自检）

两条路分工明确：

* ``osw check``  —— 在**当前工作树**跑 core 检查（快、不隔离；提交前自检）
* ``osw verify`` —— 冷上下文验收（独立 worktree + 白名单；委派 ``osw_verify.py``）

profile 与耗时（本仓库实测）：

===========  ==========================================  =========
profile      检查                                        目标耗时
===========  ==========================================  =========
``fast``     build / specs / deps / diff-review           < 5s
``core``     fast + test（单元/集成全量）                < 60s
``full``     core + lint / types / perf（缺工具记未评估）  视工具
===========  ==========================================  =========

退出码：``0`` = 全部通过，``1`` = 有 FAIL，``2`` = 无 FAIL 但有 NOT_EVALUATED。

用法::

    python3 scripts/osw.py check [--profile fast|core|full] [--json] [--out FILE]
    python3 scripts/osw.py verify --change openspec/changes/<name> --out verdict.json
    python3 scripts/osw.py plan --change openspec/changes/<name>   # 只读：算下一步
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import osw_state as S  # noqa: E402
import osw_verify as O  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[1]

PROFILES: dict[str, list[str]] = {
    "fast": ["build", "specs", "deps", "diff-review"],
    "core": ["build", "specs", "deps", "diff-review", "test"],
    "full": ["build", "specs", "deps", "diff-review", "test", "lint", "types", "perf"],
}

ICONS = {"pass": "✓", "fail": "✗", "not_evaluated": "·", "known_failure": "⚠"}


def exit_code(results: list[dict]) -> int:
    """0 = 全通过；1 = 有 FAIL；2 = 无 FAIL 但存在 NOT_EVALUATED。"""
    if any(r["status"] == "fail" for r in results):
        return 1
    if any(r["status"] == "not_evaluated" for r in results):
        return 2
    return 0


def worktree_patch() -> str:
    proc = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "diff", "HEAD", "--binary"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return proc.stdout


def apply_allowlist(results: list[dict], allowed: set[str]) -> list[str]:
    """把显式允许的失败降级为 ``known_failure``（不隐藏，只不阻断）。

    与 ``osw verify --baseline-ref`` 的区别：这里是**人工白名单**，
    用于 ``fast``/``core`` 自检时已知的仓库基线红；真实验收必须用基线差分。
    """
    hit: list[str] = []
    for result in results:
        if result["status"] == "fail" and result["id"] in allowed:
            result["status"] = "known_failure"
            hit.append(result["id"])
    return hit


def cmd_check(args: argparse.Namespace) -> int:
    """在**目标仓**跑检查（旧实现锚定 REPO_ROOT ⇒ 目标仓的必失败测试仍判绿）。"""
    import osw_repo

    try:
        repo = osw_repo.resolve_repo(args.repo)
    except osw_repo.RepoError as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 1
    selected = O.filter_profile(repo, PROFILES[args.profile])
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    results = O.run_checks(
        repo,
        env,
        args.python,
        selected,
        worktree_patch(),
        args.timeout,
    )
    allowed = {x.strip() for x in args.allow.split(",") if x.strip()}
    known = apply_allowlist(results, allowed)
    verdict = {
        "schema": "osw.check.v1",
        "repo": str(repo),
        "profile": args.profile,
        "checks": results,
        "failed": [r["id"] for r in results if r["status"] == "fail"],
        "not_evaluated": [r["id"] for r in results if r["status"] == "not_evaluated"],
        "allowed_known_failures": known,
        "exit_code": exit_code(results),
    }
    text = json.dumps(verdict, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text + "\n", encoding="utf-8")

    if args.json:
        print(text)
    else:
        total = sum(r["duration_ms"] for r in results)
        mark = {0: "✅", 1: "❌", 2: "⏭️"}[verdict["exit_code"]]
        print(f"{mark} osw check --profile {args.profile}  ({total}ms)  repo={repo}")
        for r in results:
            print(
                f"   {ICONS[r['status']]} {r['id']:<12} {r['name']:<10} "
                f"rc={str(r['rc']):<4} {r['duration_ms']:>6}ms"
            )
            for line in (r["detail"] or [])[:2]:
                print(f"       {line[:140]}")
        if verdict["failed"]:
            print(f"   FAIL = {', '.join(verdict['failed'])}")
        if verdict["not_evaluated"]:
            print(f"   未评估 = {', '.join(verdict['not_evaluated'])}")
        if args.out:
            print(f"   → {args.out}")
    return verdict["exit_code"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="osw", description="个人 harness 命令面")
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="在目标仓跑 core 检查（快）")
    p_check.add_argument("--profile", choices=sorted(PROFILES), default="core")
    p_check.add_argument("--repo", default="",
                         help="目标仓根（缺省：OSW_REPO 或 cwd 向上找到的 openspec 仓）")
    p_check.add_argument("--python", default=sys.executable)
    p_check.add_argument("--timeout", type=int, default=900)
    p_check.add_argument("--json", action="store_true")
    p_check.add_argument("--out", default="")
    p_check.add_argument(
        "--allow",
        default="",
        help="显式忽略的已知红（逗号分隔，如 test）；只降级为 known_failure，不隐藏",
    )
    p_check.set_defaults(func=cmd_check)

    # 透传型子命令一律 add_help=False：否则父级子解析器会先吃掉 `--help`，
    # 只回显 `usage: osw new [-h]`，与 README「各命令参数：osw.py <cmd> --help」不符。
    # 关掉后 `--help` 落入 rest，由各模块自己 argparse 输出真实参数。
    for name, help_text in (
        ("verify", "冷上下文验收（隔离 worktree）"),
        ("state", "阶段状态机（init/advance/verify/show/freeze）"),
        ("review", "冷评审协议（packet/check）"),
        ("new", "轻量 change 脚手架（3 文件）"),
        ("next", "阶段上下文供给（agent 只看当前阶段）"),
        ("plan", "目标驱动规划器（A* + 每步重规划；只读）"),
        ("run", "执行循环（brief/collect/auto）"),
        ("ship", "发布收口（MANIFEST + S6 + 冻结 + 记忆）"),
        ("learn", "记忆循环（跨 change 经验）"),
    ):
        sub.add_parser(name, help=help_text, add_help=False)

    # 子命令的内部参数由各自模块解析（argparse 的 REMAINDER 与父级选项冲突）
    args, rest = parser.parse_known_args(argv)
    if args.command == "verify":
        return O.main([a for a in rest if a != "--"])
    if args.command == "state":
        return S.main([a for a in rest if a != "--"])
    if args.command == "review":
        import osw_review as RV

        return RV.main([a for a in rest if a != "--"])
    if args.command == "new":
        import osw_new as NW

        return NW.main([a for a in rest if a != "--"])
    if args.command == "next":
        import osw_next as NX

        return NX.main([a for a in rest if a != "--"])
    if args.command == "plan":
        import osw_plan as PL

        return PL.main([a for a in rest if a != "--"])
    if args.command == "run":
        import osw_run as RN

        return RN.main([a for a in rest if a != "--"])
    if args.command == "ship":
        import osw_ship as SP

        return SP.main([a for a in rest if a != "--"])
    if args.command == "learn":
        import osw_learn as LN

        return LN.main([a for a in rest if a != "--"])
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
