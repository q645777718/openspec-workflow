#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Acceptance coverage closure CLI (formal completion helper).

Used by ``flow_gate.py done`` and can be invoked directly:

    python3 scripts/acceptance_ctl.py check --change-dir <dir>
    python3 scripts/acceptance_ctl.py check --change-dir <dir> --json
    python3 scripts/acceptance_ctl.py matrix --change-dir <dir>

Exit: 0 = overall pass; 1 = fail present; 2 = not_evaluated blockers.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf import acceptance_closure as AC  # noqa: E402


def cmd_check(args):
    report = AC.run_closure(args.change_dir, persist=not args.no_persist)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(report["short"])
        if args.full:
            print("--- full matrix ---")
            for row in report["evaluation"]["rows"]:
                print(
                    f"{row['id']}\t{row['status']}\t"
                    f"{'req' if row.get('required') else 'opt'}\t"
                    f"{row.get('reason')}"
                )
    overall = report["evaluation"]["overall"]
    if overall == AC.STATUS_PASS:
        return 0
    if overall == AC.STATUS_FAIL:
        return 1
    return 2


def cmd_matrix(args):
    criteria = AC.load_criteria(args.change_dir)
    if args.json:
        print(json.dumps({"criteria": criteria}, ensure_ascii=False, indent=2))
    else:
        for c in criteria:
            print(
                f"{c['id']}\t{'req' if c.get('required') else 'opt'}\t"
                f"{c.get('entry')}\t{c.get('source')}\t{c.get('text')}"
            )
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Acceptance coverage closure")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check")
    p.add_argument("--change-dir", required=True)
    p.add_argument("--json", action="store_true")
    p.add_argument("--full", action="store_true",
                   help="also print full criterion matrix")
    p.add_argument("--no-persist", action="store_true")
    p = sub.add_parser("matrix")
    p.add_argument("--change-dir", required=True)
    p.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if args.cmd == "check":
        return cmd_check(args)
    if args.cmd == "matrix":
        return cmd_matrix(args)
    return 2


if __name__ == "__main__":
    sys.exit(main())
