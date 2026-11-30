"""Path and write-set policy for the candidate execution plane.

This is the authoritative business policy (tighter than the worker's defense in
depth). It is deliberately independent of the SDK so it can be tested without
Node or a model.
"""

from __future__ import annotations

from pathlib import Path, PurePosixPath

import _ext_common as C

from .errors import Rejected

MAX_FILE = 256 * 1024

# Top-level directories of a target business repo that the execution plane must
# never modify: they carry workflow governance, not product code.
PROTECTED = {
    "openspec", "runtime", "scripts", "standards", "templates", "agents",
    "runtime-skills", "eval",
}
PROTECTED_FILES = {
    "AGENTS.md", "WORKFLOW.md", "CONTEXT.md", "CURSOR.md", "workpad.md",
    "task-graph.json", "risk-profile.md", "execution-contract.md",
}


def canonical(value: str) -> str:
    if not isinstance(value, str) or not value or "\\" in value or "\x00" in value or ":" in value:
        raise Rejected("invalid relative path")
    p = PurePosixPath(value)
    if p.is_absolute() or any(part in ("", ".", "..") for part in value.split("/")) or str(p) != value:
        raise Rejected(f"non-canonical relative path: {value!r}")
    if any(part.startswith(".") for part in p.parts):
        raise Rejected(f"hidden path prohibited: {value!r}")
    return value


def protected(value: str) -> bool:
    p = PurePosixPath(value)
    return p.parts[0] in PROTECTED or p.name in PROTECTED_FILES


def write_allowed(path: str, patterns: list[str]) -> bool:
    return not protected(path) and any(
        path.startswith(p) if p.endswith("/") else C.path_matches(p, path)
        for p in patterns if isinstance(p, str) and p
    )


def path_at(root: Path, value: str) -> Path:
    canonical(value)
    p = root
    for part in PurePosixPath(value).parts:
        p = p / part
        if p.is_symlink():
            raise Rejected(f"symlink prohibited: {value!r}")
    if not p.resolve().is_relative_to(root.resolve()):
        raise Rejected("path escapes root")
    return p


def read_file(root: Path, path: str, allow_missing: bool = False):
    p = path_at(root, path)
    if not p.exists() and allow_missing:
        return None
    if not p.is_file() or p.stat().st_size > MAX_FILE:
        raise Rejected(f"not a bounded regular file: {path}")
    raw = p.read_bytes()
    if len(raw) > MAX_FILE or b"\0" in raw:
        raise Rejected(f"not bounded UTF-8 text: {path}")
    try:
        return raw.decode("utf-8")
    except UnicodeError as exc:
        raise Rejected(f"not UTF-8 text: {path}") from exc


def check_manifest(target: Path, reads: list[str], writes: list[str], task: dict) -> None:
    if task.get("collaboration") == "read_only_parallel" and writes:
        raise Rejected("read-only task cannot write")
    if len(reads) + len(writes) > 200 or len(set(writes)) != len(writes):
        raise Rejected("manifest too large or duplicate write paths")
    for path in reads + writes:
        canonical(path)
        if protected(path):
            raise Rejected(f"protected business path: {path}")
    for path in writes:
        if not write_allowed(path, task.get("write_set", [])):
            raise Rejected(f"outside task write_set: {path}")
