#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Trusted legacy-capability registry administration.

The registry is the only source that may narrow mandatory workflow capabilities
for a historical change. It lives at ``<repo>/openspec/legacy-registry.json`` and
is HMAC-signed with a controller key (``.flow/legacy/registry.key`` or
``OPENSPEC_LEGACY_HMAC_KEY`` / ``OPENSPEC_LEGACY_HMAC_KEY_FILE``).

A plain HMAC signature proves controlled-key issuance and integrity, not a
human identity. Use a protected key location when identity matters.

Usage:
    python3 scripts/legacy_ctl.py list   --repo .
    python3 scripts/legacy_ctl.py verify --repo .
    python3 scripts/legacy_ctl.py add    --repo . --change <id> --source <path> \
        --caps requirement_hardening --reason "..." --approved-by "human:name" \
        [--expires-at 2026-12-31T00:00:00Z]
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from wf import capabilities as CAP  # noqa: E402


def cmd_list(args) -> int:
    registry, problem = CAP._read_registry(os.path.abspath(args.repo))
    if registry is None:
        print(f"FAIL: {problem}")
        return 1
    for entry in registry.get("entries", []):
        print(f"{entry.get('change')}\tcaps={','.join(entry.get('caps') or [])}"
              f"\tsource={entry.get('source')}\treason={entry.get('reason')}")
    print(f"entries={len(registry.get('entries', []))}")
    return 0


def cmd_verify(args) -> int:
    result = CAP.verify_registry(os.path.abspath(args.repo))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


def cmd_add(args) -> int:
    caps = [c.strip() for c in (args.caps or "").split(",") if c.strip()]
    try:
        entry = CAP.register_legacy(
            os.path.abspath(args.repo), change=args.change, source=args.source,
            caps=caps, reason=args.reason, approved_by=args.approved_by,
            expires_at=args.expires_at)
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    print(json.dumps(entry, ensure_ascii=False, indent=2))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="legacy capability registry")
    sub = ap.add_subparsers(dest="command", required=True)
    for name in ("list", "verify"):
        p = sub.add_parser(name)
        p.add_argument("--repo", default=".")
    p = sub.add_parser("add")
    p.add_argument("--repo", default=".")
    p.add_argument("--change", required=True)
    p.add_argument("--source", required=True)
    p.add_argument("--caps", required=True)
    p.add_argument("--reason", required=True)
    p.add_argument("--approved-by", required=True)
    p.add_argument("--expires-at", default=None)
    args = ap.parse_args(argv)
    return {"list": cmd_list, "verify": cmd_verify, "add": cmd_add}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
