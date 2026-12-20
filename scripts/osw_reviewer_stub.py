#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""冷评审桩（仅测试/离线演示用）

**它不做任何判断** —— 只按参数回放结论，用来验证协议与隔离是否成立。
真实评审请用 ``--reviewer-cmd`` 接入模型（读 stdin 评审包，写 stdout 结论）。

用法::

    echo '{"dod":"","diff":""}' | python3 scripts/osw_reviewer_stub.py
    echo '{}' | python3 scripts/osw_reviewer_stub.py --verdict return \
        --evidence "scripts/osw.py:1" --why "缺少分页边界用例"
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description="冷评审桩（不做判断）")
    parser.add_argument("--verdict", choices=["pass", "return"], default="pass")
    parser.add_argument("--evidence", default="")
    parser.add_argument("--why", default="桩：未做真实评审")
    args = parser.parse_args()

    raw = sys.stdin.read()
    try:
        packet = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        print("stub: 输入不是 JSON", file=sys.stderr)
        return 2

    digest = hashlib.sha256(
        json.dumps(packet, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()

    response = {
        "verdict": args.verdict,
        "blocking": [],
        "notes": [
            "STUB：本结论不代表真实评审",
            f"packet_sha256={digest[:16]}",
            f"dod_present={bool(str(packet.get('dod', '')).strip())}",
        ],
    }
    if args.verdict == "return":
        response["blocking"] = [{"id": "R1", "why": args.why, "evidence": args.evidence}]

    print(json.dumps(response, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
