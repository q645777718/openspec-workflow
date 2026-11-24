#!/usr/bin/env python3
"""运行 100k 参考实现基准，输出 JSON（stdout + 可选文件）。P95 > 30s 退出 1。"""

from __future__ import annotations

import argparse
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "examples", "order_export"))

from order_export_bench import run_bench  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--samples", type=int, default=20)
    ap.add_argument("--rows", type=int, default=100_000)
    ap.add_argument("--max-p95", type=float, default=30.0)
    ap.add_argument("--out", default="",
                    help="write JSON here; default empty = do not write (red runs must not overwrite green evidence)")
    args = ap.parse_args()

    result = run_bench(samples=args.samples, rows=args.rows, enforce_min_samples=True)
    text = json.dumps(result, ensure_ascii=False, indent=2)
    print(text)
    if args.out:
        os.makedirs(os.path.dirname(args.out), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    ok = result["p95_seconds"] <= args.max_p95
    print(f"\nP95={result['p95_seconds']}s samples={result['samples']} "
          f"rows={result['rows']} max_p95={args.max_p95}s => {'PASS' if ok else 'FAIL'}", file=sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
