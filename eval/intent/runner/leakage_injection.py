#!/usr/bin/env python3
"""Reproducible B-sample for IBE-R1-1: inject an answer-key token into a blind
input and assert the leakage check fails. Creates a temp blind dir; no repo
files are modified."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
RUNNER = os.path.join(ROOT, "eval", "intent", "runner", "intent_eval.py")
BLIND = os.path.join(ROOT, "eval", "intent", "blind")
KEY = os.path.join(ROOT, "eval", "intent", "key", "answer-key.json")


def main() -> int:
    with open(KEY, encoding="utf-8") as fh:
        key = json.load(fh)
    token = key["cases"]["B01"]["hidden_tokens"][0]
    with tempfile.TemporaryDirectory() as tmp:
        for fn in os.listdir(BLIND):
            shutil.copy2(os.path.join(BLIND, fn), os.path.join(tmp, fn))
        with open(os.path.join(tmp, "B01.md"), "a", encoding="utf-8") as fh:
            fh.write("\n" + token + "\n")
        proc = subprocess.run([sys.executable, RUNNER, "check-leakage"],
                              env={**os.environ, "INTENT_BLIND_DIR": tmp},
                              capture_output=True, text=True)
        print(f"$ INTENT_BLIND_DIR=<tmp> python3 {os.path.relpath(RUNNER, ROOT)} check-leakage")
        print(proc.stdout + proc.stderr)
        print(f"exit={proc.returncode}")
        return 0 if proc.returncode != 0 and "答案泄漏" in proc.stderr else 1


if __name__ == "__main__":
    sys.exit(main())
