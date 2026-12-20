#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""osw run auto 的执行者桩（仅测试用）：吃到 brief 后在工作树放一个可编译文件。

契约：stdin 收 brief JSON；stdout 输出一行摘要；退出码 0 表示"声称完成"。
真实执行者 = 外层 agent / 子 agent / 脚本，只要满足同一契约即可。
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> int:
    brief = json.loads(sys.stdin.read() or "{}")
    cwd = Path.cwd()
    scripts = cwd / "scripts"
    scripts.mkdir(exist_ok=True)
    (scripts / "impl.py").write_text("VALUE = 1\n", encoding="utf-8")
    print(f"stub-executor: dod_present={brief.get('dod_present')} memory={len(brief.get('memory_hints', []))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
