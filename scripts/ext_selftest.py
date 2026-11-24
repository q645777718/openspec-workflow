#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""扩展层量具自证：一次跑全部扩展校验器的坏样本/好样本检查。

用法：python3 scripts/ext_selftest.py
退出码：0 = 全部通过；1 = 有失败；2 = 环境缺失。
"""

from __future__ import annotations

import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS = os.path.join(ROOT, "scripts")

STEPS = [
    ("risk-profile", [sys.executable, os.path.join(SCRIPTS, "risk_profile.py"), "selftest"]),
    ("task-graph", [sys.executable, os.path.join(SCRIPTS, "task_graph.py"), "selftest"]),
    ("rules-packs", [sys.executable, os.path.join(SCRIPTS, "rules_pack.py"), "verify"]),
    ("rules-packs-measure", [sys.executable, os.path.join(SCRIPTS, "rules_pack.py"), "measure"]),
    ("holdout-dataset", [sys.executable, os.path.join(os.path.dirname(SCRIPTS),
                                                     "eval", "intent", "runner", "holdout_eval.py"), "check"]),
    ("collab-harness", [sys.executable, os.path.join(os.path.dirname(SCRIPTS),
                                                     "eval", "collaboration", "runner", "collab_eval.py"), "selftest"]),
]


def main() -> int:
    failed = []
    for name, cmd in STEPS:
        proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        tail = "\n".join(proc.stdout.strip().splitlines()[-2:])
        print(f"{'PASS' if proc.returncode == 0 else 'FAIL'} {name} exit={proc.returncode}")
        if tail:
            print("  " + tail.replace("\n", "\n  "))
        if proc.returncode != 0:
            failed.append(name)
            if proc.stderr.strip():
                print("  stderr: " + "\n  stderr: ".join(proc.stderr.strip().splitlines()[-5:]))
    if failed:
        print(f"ext_selftest: FAIL（{', '.join(failed)}）", file=sys.stderr)
        return 1
    print("ext_selftest: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
