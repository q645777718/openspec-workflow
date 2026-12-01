"""Skip helpers for tests that need a real git checkout/history.

A source ZIP has no ``.git``; those failures are environment (NOT_EVALUATED),
not product defects. Tests that genuinely need git should skip explicitly.
"""

from __future__ import annotations

import os
import shutil
import subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

GIT_REQUIRED = "需要 git 工作区（请用 git clone 交付，勿用无 .git 的源码压缩包）"


def _git(args, root=ROOT):
    if shutil.which("git") is None:
        return False
    try:
        proc = subprocess.run(["git", "-C", root, *args],
                              capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return False
    return proc.returncode == 0


def has_git_repo(root=ROOT) -> bool:
    return _git(["rev-parse", "--git-dir"], root)


def has_commit(sha: str, root=ROOT) -> bool:
    return has_git_repo(root) and _git(["cat-file", "-e", f"{sha}^{{commit}}"], root)
