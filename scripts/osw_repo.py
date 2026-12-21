#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""目标仓解析 —— 让 osw 的 check / verify / learn 作用于**你的项目**，而不是工具仓自身。

历史缺陷（2026-12-20 独立验收 #2 抓到）：``osw.py`` 里 ``REPO_ROOT`` 指向脚本所在仓，
``cmd_check`` 把 ``REPO_ROOT`` 传给 ``run_checks``。于是接入方仓库里跑 ``osw check``
时，实际检查的是 harness 仓：目标仓的必失败测试仍被判 ``test rc=0``（**假绿**），
``verify`` 的沙箱基线、``learn`` 的经验落点也都在 harness 仓。

解析优先级（**显式 > 环境 > 当前目录**）：

1. 调用方显式传入的 ``--repo`` / ``--root``；
2. 环境变量 ``OSW_REPO``；
3. 当前工作目录向上找到的第一个含 ``openspec/`` 的目录。

**不再兜底到工具仓**：旧实现找不到时静默改用工具仓，后果是「在任意目录跑 osw check
都在检查工具仓」——既假绿又可能触发自我递归（工具仓的测试里再跑同一套测试）。
找不到就报错并要求 ``--repo``，把选择权交回调用方。
"""

from __future__ import annotations

import os
from pathlib import Path

TOOL_ROOT = Path(__file__).resolve().parents[1]


class RepoError(RuntimeError):
    """无法确定目标仓（信息足够，调用方据此提示 --repo）。"""


def looks_like_repo(path: Path) -> bool:
    return (path / "openspec").is_dir()


def find_repo(start: Path) -> Path | None:
    """从 start 向上找最近的 openspec 仓根；到根为止。"""
    cur = start.resolve()
    for candidate in (cur, *cur.parents):
        if looks_like_repo(candidate):
            return candidate
    return None


def resolve_repo(explicit: str | os.PathLike | None = None) -> Path:
    """按模块文档的优先级解析目标仓；显式传入但非法时抛 RepoError（不静默回退）。"""
    if explicit:
        path = Path(explicit).expanduser().resolve()
        if not path.is_dir():
            raise RepoError(f"--repo 指向的目录不存在：{path}")
        return path

    env = os.environ.get("OSW_REPO", "").strip()
    if env:
        path = Path(env).expanduser().resolve()
        if not path.is_dir():
            raise RepoError(f"OSW_REPO 指向的目录不存在：{path}")
        return path

    found = find_repo(Path.cwd())
    if found is not None:
        return found

    raise RepoError(
        f"当前目录不在 openspec 仓内：{Path.cwd()}\n"
        f"       用 --repo <仓根> 指定目标仓（或在仓内运行）；工具仓 = {TOOL_ROOT}"
    )


def resolve_change(repo: Path, change: str, *, required: bool = True) -> Path:
    """把 ``--change`` 的三种写法统一成路径。

    - 绝对路径 → 原样；
    - 含分隔符的相对路径 → 相对 repo；
    - 裸名（``my-change``） → ``<repo>/openspec/changes/<name>``。

    为什么要三态：裸名在旧实现里会被拼成 ``<repo>/<name>``，静默指向不存在的目录，
    再产出空评审包（``dod_present=false``）而不报错 —— 比报错更坏。
    """
    raw = str(change).strip()
    cand = Path(raw).expanduser()
    if cand.is_absolute():
        path = cand
    elif os.sep in raw or "/" in raw:
        path = (repo / cand)
    else:
        path = repo / "openspec" / "changes" / raw
    path = path.resolve()
    if required and not path.is_dir():
        raise RepoError(
            f"change 目录不存在：{path}\n"
            f"       （裸名会解析为 <repo>/openspec/changes/<name>；当前 repo = {repo}）"
        )
    return path


def require_git_repo(repo: Path) -> None:
    """verify 需要 git（worktree + diff）；非 git 仓要明说，不要在后面抛难懂的 git 错误。"""
    if not (repo / ".git").exists():
        raise RepoError(f"目标仓不是 git 仓库：{repo}（osw verify 需要 git worktree）")
