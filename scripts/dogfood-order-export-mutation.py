#!/usr/bin/env python3
"""Change E dogfood：对订单导出参考实现做一次定向变异。

变异：把状态版本单调守卫改为恒不生效（旧状态可覆盖新状态）。
期望：`test_stale_status_does_not_overwrite_new` 变红。
"""

import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "examples", "order_export")


def main() -> int:
    tmp = tempfile.mkdtemp(prefix="order-export-mutation-")
    dst = os.path.join(tmp, "order_export")
    try:
        shutil.copytree(SRC, dst)
        target = os.path.join(dst, "order_export.py")
        with open(target, encoding="utf-8") as fh:
            text = fh.read()
        needle = (
            '    if int(event.get("version", 0)) <= int(order.get("version", 0)):\n'
            "        return dict(order)\n"
        )
        replacement = (
            "    if False:  # MUTATION: 去掉旧状态守卫\n"
            "        return dict(order)\n"
        )
        if needle not in text:
            print("MUTATION SETUP FAILED: 未找到版本守卫", file=sys.stderr)
            return 2
        with open(target, "w", encoding="utf-8") as fh:
            fh.write(text.replace(needle, replacement))

        cmd = [
            sys.executable,
            "-m",
            "unittest",
            "discover",
            "-s",
            "tests",
            "-k",
            "stale_status",
            "-v",
        ]
        print("COMMAND:", " ".join(cmd))
        print("CWD:", dst)
        env = dict(os.environ)
        env["PYTHONPATH"] = dst
        proc = subprocess.run(cmd, cwd=dst, env=env, text=True, capture_output=True)
        print(proc.stdout, end="")
        print(proc.stderr, end="", file=sys.stderr)
        if proc.returncode == 0:
            print("MUTATION NOT CAUGHT: 变异后测试仍通过", file=sys.stderr)
            return 1
        print("MUTATION CAUGHT: 指定用例变红（退出码 %d）" % proc.returncode)
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
