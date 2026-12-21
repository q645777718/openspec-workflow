#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""osw run —— 执行循环（Phase 2）

把「实现」变成可复算的循环：brief（只给 DoD + 经验）→ 执行 → check →
绿 ⇒ checks.json + 状态推进 S4；红 ⇒ defect.md 回流，不许静默过关。

三种用法::

    # 1) 单发（推荐：外层 agent 就是执行者）
    python3 scripts/osw_run.py brief  --change <dir>                 # 打印执行简报
    …agent 在工作树里干活…
    python3 scripts/osw_run.py collect --change <dir> [--checks …]    # 收口：绿推进/红写缺陷

    # 2) 自动循环（执行者是一条命令，如子 agent / 脚本）
    python3 scripts/osw_run.py auto --change <dir> --executor-cmd "<cmd>" --attempts 3

    # 3) 沙箱执行（--sandbox：独立 worktree，产出 diff.patch 不落主树）

约束：
  * 前置 = 状态机 current==S3（review.md 已过）；已有 checks.json 时拒绝重跑（--force 重来）
  * collect 要求工作树**有改动**——"什么都没做"不是 pass
  * brief 只含 plan.md（DoD）与 .osw/memory.md 经验，不给 design/review 全文（防叙事带偏）

退出码：0 = S4 已推进；1 = 有红（缺陷已写盘）；2 = 未评估/前置不满足。
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import osw_learn as L  # noqa: E402
import osw_repo  # noqa: E402
import osw_state as S  # noqa: E402
import osw_verify as O  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CHECKS = "build,specs,test,deps,diff-review"


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)


def build_brief(change: Path, repo: Path, failures: list[dict] | None = None) -> dict:
    plan = (change / "plan.md").read_text(encoding="utf-8") if (change / "plan.md").is_file() else ""
    return {
        "schema": "osw.run.brief.v1",
        "change": change.name,
        "phase": "S4",
        "dod": plan,
        "dod_present": bool(plan.strip()),
        "memory_hints": L.read_tail(5, root=repo),
        "prior_failures": failures or [],
        "expect": "按 DoD 实现并保证 `osw check` 全绿；禁止只改测试让其通过而绕过实现",
    }


def derive_repo(change: Path) -> Path:
    """change 目录反推仓库根：<repo>/openspec/changes/<name>。"""
    repo = change.parents[2]
    if repo.name == "changes" or not (repo / "openspec").is_dir():
        raise S.StateError(f"无法从 {change} 反推仓库根（期望 <repo>/openspec/changes/<name>）")
    return repo


def _code_mutations(repo: Path) -> tuple[str, list[str]]:
    """只统计代码面改动：diff 全量；未跟踪文件排除 change 产物与 .osw 状态。"""
    diff = _git(repo, "diff", "HEAD", "--binary").stdout
    untracked = [
        x for x in _git(repo, "ls-files", "--others", "--exclude-standard").stdout.splitlines()
        if x.strip()
        and not x.startswith(("openspec/changes/", ".osw/"))
    ]
    return diff, untracked


def collect(change: Path, repo: Path, *, checks: str, python: str,
            timeout: int, profile_name: str = "run") -> tuple[int, dict | None]:
    selected = [c.strip() for c in checks.split(",") if c.strip()]
    diff, untracked = _code_mutations(repo)
    if not diff.strip() and not untracked:
        print("❌ collect：代码面无改动——'什么都没做'不是 pass", file=sys.stderr)
        return 2, None

    # 结构上不适用的项（如普通仓没有 spec 规则集）不计入；其余必须全 pass。
    selected = O.filter_profile(repo, selected)
    results = O.run_checks(repo, dict(__import__("os").environ), python, selected, diff, timeout)
    failed = [c for c in results if c["status"] != "pass"]
    record = {
        "schema": "osw.checks.v1",
        "change": change.name,
        "profile": profile_name,
        "checks": results,
        "all_pass": not failed,
        "not_green": [f"{c['id']}={c['status']}" for c in failed],
        "recorded_at": S._now(),
    }
    if failed:
        (change / "defect.md").write_text(
            "# Defect（osw run collect 自动生成）\n\n"
            + "\n".join(f"- **{c['id']}** rc={c['rc']}：{'; '.join((c.get('detail') or [])[:3])}" for c in failed)
            + "\n\n## 复现\n\n"
            + "\n".join(f"```bash\n{c['cmd']}\n```" for c in failed if c["cmd"])
            + "\n",
            encoding="utf-8",
        )
        S.state_dir(change).mkdir(parents=True, exist_ok=True)
        (S.state_dir(change) / "last-defect.json").write_text(
            json.dumps({"schema": "osw.defect.v1", "failures": failed}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        for c in failed:
            L.append("defect", f"{c['id']} 红（rc={c.get('rc')}）", change.name, root=repo)
        return 1, record

    (change / "checks.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (change / "defect.md").unlink(missing_ok=True)
    S.require_decisions_ok(change, "S4")
    S.advance(change, "S4", by="osw-run")
    return 0, record


def _resolve(args: argparse.Namespace) -> Path:
    """change 支持裸名 / 相对仓路径 / 绝对路径；仓库由 --repo / OSW_REPO / cwd 解析。"""
    repo = osw_repo.resolve_repo(getattr(args, "repo", ""))
    return osw_repo.resolve_change(repo, args.change)


def cmd_brief(args: argparse.Namespace) -> int:
    try:
        change = _resolve(args)
        state = S.load(change)
    except (S.StateError, osw_repo.RepoError) as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 2
    if state["current"] != "S3":
        print(f"❌ 前置不满足：current={state['current']}（run 需要 S3 → S4）", file=sys.stderr)
        return 2
    repo = derive_repo(change)
    failures: list[dict] = []
    dpath = S.state_dir(change) / "last-defect.json"
    if dpath.is_file():
        failures = json.loads(dpath.read_text(encoding="utf-8")).get("failures", [])
    brief = build_brief(change, repo, failures)
    print(json.dumps(brief, ensure_ascii=False, indent=2))
    return 0


def cmd_collect(args: argparse.Namespace) -> int:
    try:
        change = _resolve(args)
        state = S.load(change)
    except (S.StateError, osw_repo.RepoError) as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 2
    if state["current"] != "S3":
        print(f"❌ 前置不满足：current={state['current']}（collect 需要 S3）", file=sys.stderr)
        return 2
    repo = derive_repo(change)
    rc, record = collect(change, repo, checks=args.checks, python=args.python,
                         timeout=args.timeout)
    if rc != 0 or record is None:
        return rc
    if S.load(change)["current"] != "S4":
        if not args.force:
            print("❌ collect 全绿但状态未推进（见上方错误）", file=sys.stderr)
            return 1
        S.require_decisions_ok(change, "S4")
        S.advance(change, "S4", by="osw-run", force=True)
    print(f"✅ S4 已推进（checks {sum(1 for c in record['checks'] if c['status']=='pass')}"
          f"/{len(record['checks'])} 全绿）")
    return 0


def cmd_auto(args: argparse.Namespace) -> int:
    import shlex

    try:
        change = _resolve(args)
        state = S.load(change)
    except (S.StateError, osw_repo.RepoError) as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 2
    if state["current"] != "S3":
        print(f"❌ 前置不满足：current={state['current']}", file=sys.stderr)
        return 2
    repo = derive_repo(change)
    argv = shlex.split(args.executor_cmd)
    for attempt in range(1, args.attempts + 1):
        failures: list[dict] = []
        dpath = S.state_dir(change) / "last-defect.json"
        if dpath.is_file():
            failures = json.loads(dpath.read_text(encoding="utf-8")).get("failures", [])
        brief = build_brief(change, repo, failures if attempt > 1 else None)
        proc = subprocess.run(argv, input=json.dumps(brief, ensure_ascii=False),
                              cwd=str(repo), capture_output=True, text=True,
                              timeout=args.executor_timeout)
        print(f"--- attempt {attempt}/{args.attempts} executor rc={proc.returncode}")
        rc, _ = collect(change, repo, checks=args.checks, python=args.python,
                        timeout=args.timeout)
        if rc == 0:
            print(f"✅ S4 已推进（attempt {attempt}）")
            return 0
        if rc == 2:
            return 2
        print(f"   红已回流（defect.md + .osw/memory.md）")
    print(f"❌ {args.attempts} 次尝试后仍红；缺陷已写盘", file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="osw run", description="执行循环")
    sub = parser.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("--change", required=True,
                       help="change 名 / 相对仓路径 / 绝对路径")
        p.add_argument("--repo", default="",
                       help="目标仓根（缺省：OSW_REPO 或 cwd 向上找到的 openspec 仓）")
        p.add_argument("--checks", default=DEFAULT_CHECKS)
        p.add_argument("--python", default=sys.executable)
        p.add_argument("--timeout", type=int, default=900)
        p.add_argument("--force", action="store_true")

    p_brief = sub.add_parser("brief", help="打印执行简报（外层 agent 读它干活）")
    common(p_brief)

    p_col = sub.add_parser("collect", help="收口：check → 绿推进 S4 / 红写 defect")
    common(p_col)

    p_auto = sub.add_parser("auto", help="brief→executor→collect 循环")
    common(p_auto)
    p_auto.add_argument("--executor-cmd", required=True)
    p_auto.add_argument("--attempts", type=int, default=3)
    p_auto.add_argument("--executor-timeout", type=int, default=3600)

    args = parser.parse_args(argv)
    if args.cmd == "brief":
        return cmd_brief(args)
    if args.cmd == "collect":
        return cmd_collect(args)
    return cmd_auto(args)


if __name__ == "__main__":
    sys.exit(main())
