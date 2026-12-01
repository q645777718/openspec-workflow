#!/usr/bin/env python3
"""Snapshot and restore ignored runtime evidence for reproducible acceptance.

The workflow keeps approvals/baselines in ``.decisions``/``.flow`` and project
knowledge in ``.openspec``/``.codegraph``. Those paths are gitignored, so a clean
worktree cannot reproduce ``verify.py all`` / ``flow_gate archived``. This tool
stores a hash-manifested copy under a tracked path and restores it explicitly.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

BUNDLE = Path("openspec") / "runtime-bundles"
MANIFEST = BUNDLE / "runtime-manifest.json"
SKIP_NAMES = {"approval-profile.json", "req-hmac.key"}
SKIP_PARTS = ("secret", "credential", "private-key")


def _bundle_rel(rel: Path) -> Path:
    """Encode ignored runtime directory names so the bundle can be committed."""
    mapping = {".flow": "__flow__", ".decisions": "__decisions__",
               ".openspec": "__openspec__", ".codegraph": "__codegraph__"}
    return Path(*[mapping.get(part, part) for part in rel.parts])


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _ignored_runtime_files(root: Path):
    roots = []
    changes = root / "openspec" / "changes"
    if changes.is_dir():
        for change in changes.rglob("*"):
            if not change.is_dir():
                continue
            for name in (".flow", ".decisions"):
                p = change / name
                if p.is_dir():
                    roots.append(p)
    consent = root / ".codegraph" / "consent.json"
    if consent.is_file():
        roots.append(consent)
    for base in roots:
        if base.is_file():
            yield base
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(root)
            if path.name in SKIP_NAMES or any(part in str(rel).lower() for part in SKIP_PARTS):
                continue
            yield path


def snapshot(root: Path, *, force: bool = False) -> dict:
    root = root.resolve()
    out = root / BUNDLE
    if out.exists():
        if not force:
            raise SystemExit(f"bundle exists: {out} (use --force)")
        shutil.rmtree(out)
    (out / "files").mkdir(parents=True)
    rows = []
    for path in _ignored_runtime_files(root):
        rel = path.relative_to(root)
        dest = out / "files" / _bundle_rel(rel)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)
        rows.append({"path": str(rel), "sha256": _sha(path), "bytes": path.stat().st_size})
    payload = {"version": 1, "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "root": str(root), "files": rows}
    (out / "runtime-manifest.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8")
    return payload


def restore(root: Path, *, force: bool = False, bootstrap: bool = False) -> dict:
    root = root.resolve()
    manifest = root / MANIFEST
    if not manifest.is_file():
        raise SystemExit(f"missing runtime bundle manifest: {manifest}")
    payload = json.loads(manifest.read_text(encoding="utf-8"))
    problems, restored = [], 0
    for row in payload.get("files", []):
        rel = Path(row["path"])
        src = root / BUNDLE / "files" / _bundle_rel(rel)
        if not src.is_file():
            problems.append(f"missing bundle file: {rel}")
            continue
        if _sha(src) != row["sha256"]:
            problems.append(f"bundle hash mismatch: {rel}")
            continue
        dest = root / rel
        if dest.exists() and not force:
            problems.append(f"target exists (use --force): {rel}")
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        restored += 1
    if problems:
        raise SystemExit("restore failed:\n- " + "\n- ".join(problems))
    if bootstrap:
        script = root / "scripts" / "flow_gate.py"
        changes = root / "openspec" / "changes"
        for change in sorted(changes.rglob("*")):
            if not change.is_dir():
                continue
            if not (change / ".flow" / "requirements.json").is_file():
                continue
            proc = subprocess.run(
                [sys.executable, str(script), "start", "--change-dir", str(change), "--phase", "0"],
                cwd=str(root), capture_output=True, text=True)
            if proc.returncode != 0:
                raise SystemExit(f"bootstrap failed for {change}: {proc.stdout}{proc.stderr}")
    return {"version": payload.get("version"), "restored": restored, "bootstrapped": bool(bootstrap)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["snapshot", "restore"])
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--bootstrap", action="store_true")
    args = ap.parse_args(argv)
    if args.action == "snapshot":
        result = snapshot(Path(args.root), force=args.force)
    else:
        result = restore(Path(args.root), force=args.force, bootstrap=args.bootstrap)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
