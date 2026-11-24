#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""定向变异：把「空组 ⇒ NOT EVALUATED」分支关掉，selftest 必须变红。

用法：python3 scripts/mutation-verify-summary.py
退出码：0 = 变异被抓住；1 = 未抓住；2 = 变异锚点未命中。
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SRC = os.path.join(HERE, "verify.py")

ANCHOR = """        elif not evaluated:
            status = GROUP_NOT_EVALUATED"""
MUTATED = """        elif False:  # MUTATION: 空组/全 SKIP 被当成 pass
            status = GROUP_NOT_EVALUATED"""


def main():
    text = open(SRC, encoding="utf-8").read()
    if ANCHOR not in text:
        print("MUTATION ANCHOR NOT FOUND")
        return 2
    tmp = tempfile.mkdtemp(prefix="verify-summary-mutation-")
    dst = os.path.join(tmp, "verify_mutated.py")
    with open(dst, "w", encoding="utf-8") as fh:
        fh.write(text.replace(ANCHOR, MUTATED, 1))

    proc = subprocess.run(
        [sys.executable, dst, "selftest", "--root", REPO],
        capture_output=True, text=True,
    )
    tail = "\n".join(proc.stdout.splitlines()[-8:])
    print(f"COMMAND: python3 {os.path.relpath(dst, REPO)} selftest --root {REPO}")
    print(f"EXIT: {proc.returncode}")
    print(tail)
    caught = proc.returncode != 0 and "分组三态用例失败" in proc.stdout
    print("MUTATION CAUGHT" if caught else "MUTATION NOT CAUGHT")
    return 0 if caught else 1


if __name__ == "__main__":
    sys.exit(main())
