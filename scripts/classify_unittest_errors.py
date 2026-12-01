#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Classify unittest ERROR/FAIL blocks into code vs environment candidates.

This does not run tests and does not change their verdict. Feed it the raw
``python -m unittest`` output; it extracts each block and proposes a category so
a human can confirm instead of guessing.

Usage:
    python3 scripts/classify_unittest_errors.py --log full-run.txt
    python3 scripts/classify_unittest_errors.py --log full-run.txt --json

Categories:
    code-candidate      likely product-code defect (frame under scripts/)
    test-candidate      likely test/assertion issue (frame under tests/)
    env:git             git binary/repository/worktree unavailable
    env:docker          Docker absent/daemon down
    env:codegraph       CodeGraph absent/not consented
    env:sandbox         OS sandbox unavailable/blocked
    env:platform        fcntl/msvcrt/platform-specific import
    env:permission      filesystem permission denied
    env:dependency      missing third-party module
    gate:not-evaluated  NotEvaluated (missing evidence/approval/environment)
    assertion           AssertionError; needs human triage
    unknown             insufficient evidence

Exit code: 0 when the log was parsed (even if it contains failures); 2 on usage.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

BLOCK_RE = re.compile(r"^(ERROR|FAIL): (\S+) \((.+)\)$")
EXC_RE = re.compile(r"^([A-Za-z_][\w.]*(?:Error|Exception|Rejected|NotEvaluated|Failure)):?\s*(.*)$")
FRAME_RE = re.compile(r'File "([^"]+)", line (\d+), in (\S+)')


def parse_blocks(text: str) -> list[dict]:
    blocks: list[dict] = []
    current: dict | None = None
    for line in text.splitlines():
        match = BLOCK_RE.match(line)
        if match:
            if current:
                blocks.append(current)
            current = {"kind": match.group(1), "test": match.group(2),
                       "qualname": match.group(3), "trace": []}
            continue
        if current is None:
            continue
        if line.startswith("----------------------------------------------------------------------") and current["trace"]:
            blocks.append(current)
            current = None
            continue
        current["trace"].append(line)
    if current:
        blocks.append(current)
    return blocks


def _frames(block: dict) -> list[dict]:
    return [{"file": m.group(1), "line": int(m.group(2)), "function": m.group(3)}
            for line in block["trace"] for m in [FRAME_RE.search(line)] if m]


def _exception(block: dict) -> tuple[str, str]:
    for line in reversed(block["trace"]):
        match = EXC_RE.match(line.strip())
        if match:
            return match.group(1), match.group(2).strip()
    return "", ""


def classify(block: dict) -> dict:
    exc, message = _exception(block)
    frames = _frames(block)
    blob = "\n".join(block["trace"])
    last_file = frames[-1]["file"] if frames else ""
    low = f"{exc} {message}".lower()
    blob_low = blob.lower()

    normalized = last_file.replace("\\", "/")
    binary_error = exc in ("FileNotFoundError", "CalledProcessError", "OSError")

    if "no module named 'fcntl'" in low or "no module named 'msvcrt'" in low:
        category = "env:platform"
    elif "no module named" in low:
        category = "env:dependency"
    elif "notverified" in low or "notevaluated" in low:
        category = "gate:not-evaluated"
    elif "sandbox-exec" in low or (
            "not verified" in low
            and ("sandbox" in block["qualname"].lower() or "sandbox" in normalized.lower())):
        category = "env:sandbox"
    elif exc == "AssertionError":
        # Assertion text is not evidence of an environment fault: a frame in
        # product code is a code candidate even if the message mentions docker/git.
        if "/scripts/" in normalized:
            category = "code-candidate"
        elif "/tests/" in normalized:
            category = "test-candidate"
        else:
            category = "assertion"
    elif exc == "PermissionError" or "operation not permitted" in low:
        category = "env:permission"
    elif binary_error and any(f"'{name}'" in low for name in ("bash", "sh", "zsh")):
        category = "env:shell"
    elif binary_error and "docker" in low:
        category = "env:docker"
    elif binary_error and ("git" in low or "fatal:" in low):
        category = "env:git"
    elif binary_error and "codegraph" in low:
        category = "env:codegraph"
    elif "git" in blob_low and ("fatal:" in blob_low or "'git'" in blob_low
                                or '"git"' in blob_low):
        category = "env:git"
    elif "codegraph" in blob_low and "filenotfounderror" in blob_low:
        category = "env:codegraph"
    elif "/scripts/" in normalized:
        category = "code-candidate"
    elif "/tests/" in normalized:
        category = "test-candidate"
    else:
        category = "unknown"

    action = {
        "env:git": "install git and use a git clone; do not count as product defect",
        "env:docker": "install/start Docker and set OPENSPEC_DOCKER_TESTS=1",
        "env:codegraph": "install/consent CodeGraph or record NOT_EVALUATED",
        "env:sandbox": "run on a host with sandbox-exec/bwrap; otherwise NOT_EVALUATED",
        "env:shell": "install a POSIX shell (bash/sh) or mark the shell-dependent test NOT_EVALUATED",
        "env:platform": "unsupported platform import; use Python 3.13 on macOS/Linux",
        "env:permission": "fix filesystem permissions; do not weaken assertions",
        "env:dependency": "install the declared dependency; record NOT_EVALUATED without it",
        "gate:not-evaluated": "provide the missing evidence/approval/environment",
        "assertion": "triage manually: check the assertion and the last frame",
        "code-candidate": "reproduce; if deterministic, fix product code and add a regression test",
        "test-candidate": "fix the test/fixture; do not delete the failing assertion",
        "unknown": "inspect the full traceback; classification lacks evidence",
    }[category]
    return {"kind": block["kind"], "test": block["test"], "qualname": block["qualname"],
            "exception": exc, "message": message, "last_frame": frames[-1] if frames else None,
            "category": category, "action": action}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="classify unittest ERROR/FAIL blocks")
    ap.add_argument("--log", required=True)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    path = Path(args.log)
    if not path.is_file():
        print(f"FAIL: log not found: {path}", file=sys.stderr)
        return 2
    rows = [classify(block) for block in parse_blocks(path.read_text(encoding="utf-8", errors="replace"))]
    if args.json:
        print(json.dumps({"log": str(path), "total": len(rows), "rows": rows},
                         ensure_ascii=False, indent=2))
        return 0
    print(f"log={path} blocks={len(rows)}")
    for row in rows:
        frame = row["last_frame"] or {}
        where = f'{frame.get("file", "?")}:{frame.get("line", "?")}'
        print(f'{row["kind"]:5} {row["test"]:55} {row["category"]:18} {row["exception"] or "?":24} {where}')
    return 0


if __name__ == "__main__":
    sys.exit(main())
