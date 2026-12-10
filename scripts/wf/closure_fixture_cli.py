#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Business-CLI fixture for acceptance-coverage-closure provenance tests.

Runs a deterministic fake business command and appends a run record under
``evidence/runs/<id>.jsonl`` (command / rc / stdout / stderr / ticket /
decision_id / run_id). Tests bind evidence to that log — they do not
hand-fill assertions or conflict codes.

Modes:
  success              rc=0, print ASSERT_OK (or --assert)
  export               rc=0, print ASSERT_EXPORT (+ chain fields)
  reject               rc=2, print CONFLICT:<code> (boundary reject)
  other-conflict       rc=1, print CONFLICT:<other>
  bare-fail            rc=3, no conflict marker
  crash                rc=1, print CRASH:… (non-boundary)
  success-with-code    rc=0, print CONFLICT:<code> in success output (must NOT pass boundary)
  chain-prep-fail      rc=1, prep only (complete=false)
  chain-ok             rc=0, same run_id carries ticket+decision+ASSERT_EXPORT
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import uuid
from pathlib import Path


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def build_output(mode: str, *, assertion: str, conflict: str) -> tuple[int, str, str, dict]:
    """Return (rc, stdout, stderr, meta)."""
    meta: dict = {"mode": mode, "crash": False, "conflict_code": None,
                  "complete": False}
    if mode == "success":
        out = f"{assertion}\n"
        return 0, out, "", meta
    if mode == "export":
        out = f"{assertion}\n"
        meta["complete"] = True
        return 0, out, "", meta
    if mode == "reject":
        out = f"CONFLICT:{conflict}\nREJECT_BOUNDARY\n"
        meta["conflict_code"] = conflict
        return 2, out, "", meta
    if mode == "other-conflict":
        other = conflict if conflict != "BOUNDARY_SET" else "OTHER"
        out = f"CONFLICT:{other}\n"
        meta["conflict_code"] = other
        return 1, out, "", meta
    if mode == "bare-fail":
        return 3, "FAILED\n", "", meta
    if mode == "crash":
        meta["crash"] = True
        return 1, "", "CRASH:config_error simulated\n", meta
    if mode == "success-with-code":
        # Success path that happens to mention a conflict token — must not
        # count as boundary reject.
        out = f"ok exported; note mention of {conflict} in docs\n{assertion}\n"
        return 0, out, "", meta
    if mode == "chain-prep-fail":
        out = "PREP_ONLY\n"
        meta["complete"] = False
        return 1, out, "dispatch failed\n", meta
    if mode == "chain-ok":
        out = f"DISPATCH_OK\n{assertion}\n"
        meta["complete"] = True
        return 0, out, "", meta
    raise SystemExit(f"unknown mode: {mode}")


def append_run(log_path: Path, record: dict) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Acceptance closure fixture CLI")
    ap.add_argument("--mode", required=True, choices=[
        "success", "export", "reject", "other-conflict", "bare-fail",
        "crash", "success-with-code", "chain-prep-fail", "chain-ok",
    ])
    ap.add_argument("--assert", dest="assertion", default="ASSERT_OK")
    ap.add_argument("--conflict", default="BOUNDARY_SET")
    ap.add_argument("--out", required=True, help="path to evidence/runs/<id>.jsonl")
    ap.add_argument("--change", default="")
    ap.add_argument("--decision-id", default="")
    ap.add_argument("--ticket", default="")
    ap.add_argument("--run-id", default="")
    ap.add_argument("--cwd", default=".", help="resolve --out relative to this dir")
    args = ap.parse_args(argv)

    cwd = Path(args.cwd).resolve()
    out = Path(args.out)
    if not out.is_absolute():
        out = cwd / out

    rc, stdout, stderr, meta = build_output(
        args.mode, assertion=args.assertion, conflict=args.conflict)
    run_id = args.run_id or uuid.uuid4().hex[:12]
    command = [
        sys.executable, "-m", "wf.closure_fixture_cli",
        "--mode", args.mode,
        "--assert", args.assertion,
        "--conflict", args.conflict,
        "--out", str(args.out),
    ]
    if args.change:
        command.extend(["--change", args.change])
    if args.decision_id:
        command.extend(["--decision-id", args.decision_id])
    if args.ticket:
        command.extend(["--ticket", args.ticket])
    if args.run_id:
        command.extend(["--run-id", args.run_id])

    record = {
        "event": "run",
        "at": _now(),
        "run_id": run_id,
        "command": command,
        "rc": rc,
        "stdout": stdout,
        "stderr": stderr,
        "stdout_sha256": _sha(stdout),
        "stderr_sha256": _sha(stderr),
        "change": args.change or None,
        "decision_id": args.decision_id or None,
        "ticket": args.ticket or None,
        "complete": bool(meta.get("complete")),
        "conflict_code": meta.get("conflict_code"),
        "crash": bool(meta.get("crash")),
        "mode": args.mode,
        "assertion": args.assertion if rc == 0 else None,
    }
    append_run(out, record)

    # Mirror business CLI I/O to the real process streams.
    if stdout:
        sys.stdout.write(stdout)
        sys.stdout.flush()
    if stderr:
        sys.stderr.write(stderr)
        sys.stderr.flush()
    # Emit a machine pointer line for harnesses (does not affect sha of stdout
    # already recorded — pointer goes to stderr after the business stderr).
    sys.stderr.write(
        f"FIXTURE_RUN log_path={out} run_id={run_id} rc={rc} "
        f"stdout_sha256={record['stdout_sha256']}\n"
    )
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
