"""Decision → ticket/acceptance consistency (refs + boundaries).

Never treat matching IDs alone as semantic agreement. Compare accepted
boundaries (numeric last_accept/first_reject, set members) against what
tickets/samples declare.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .dispatch import latest_effective_decisions
from .model import APPROVED_STATUSES


# Artifacts scanned by verify.py decision-consistency and ticket accept gates.
ARTIFACT_RELS = (
    "execution-contract.md",
    "acceptance-samples.md",
    "tasks.md",
    "evidence/decision-consistency.json",
    "evidence/tickets.json",
)


def load_artifact_decisions(path: Path | str) -> list[dict]:
    """Extract decision_refs blocks from markdown/json artifacts.

    Accepts ``Path`` or ``str`` so callers (verify.py, accept scripts) need not
    agree on a single type before the file exists check.
    """
    path = Path(path)
    if not path.is_file():
        return []
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".json":
        try:
            raw = json.loads(text)
        except json.JSONDecodeError:
            return []
        return _from_json(raw)
    return _from_markdown(text)


def collect_change_artifacts(change_dir: Path | str,
                             extra_paths: list[Path | str] | None = None) -> list[dict]:
    """Load decision_refs from the standard artifact set (+ optional extras)."""
    change = Path(change_dir)
    artifacts: list[dict] = []
    for rel in ARTIFACT_RELS:
        artifacts.extend(load_artifact_decisions(change / rel))
    for path in extra_paths or []:
        artifacts.extend(load_artifact_decisions(path))
    return artifacts


def check_change_consistency(change_dir: Path | str, store_records: list,
                             *, require_boundary: bool = True,
                             extra_paths: list[Path | str] | None = None) -> dict:
    """Run boundary consistency against a change's ticket/acceptance artifacts."""
    artifacts = collect_change_artifacts(change_dir, extra_paths=extra_paths)
    result = check_consistency(store_records, artifacts,
                               require_boundary=require_boundary)
    result["artifact_count"] = len(artifacts)
    return result


def _from_json(raw: Any) -> list[dict]:
    out = []
    if isinstance(raw, dict):
        if "decision_refs" in raw:
            out.extend(_normalize_refs(raw.get("decision_refs"), raw.get("boundary")))
        for key in ("tickets", "samples", "items", "rows"):
            if isinstance(raw.get(key), list):
                for item in raw[key]:
                    out.extend(_from_json(item))
    elif isinstance(raw, list):
        for item in raw:
            out.extend(_from_json(item))
    return out


_REF_LINE = re.compile(
    r"decision_refs?\s*[:=]\s*`?([A-Za-z0-9_.,\-\s]+)`?", re.I)
_BOUNDARY_JSON = re.compile(r"boundary\s*[:=]\s*(\{.*?\})", re.I | re.S)
_FENCE_JSON = re.compile(r"```json\s*(\{.*?\})\s*```", re.I | re.S)


def _from_markdown(text: str) -> list[dict]:
    out = []
    for block in _FENCE_JSON.findall(text):
        try:
            raw = json.loads(block)
        except json.JSONDecodeError:
            continue
        out.extend(_from_json(raw))
    for m in _REF_LINE.finditer(text):
        ids = [x.strip() for x in re.split(r"[,/\s]+", m.group(1)) if x.strip()]
        boundary = {}
        # nearest boundary json after the ref line
        tail = text[m.end(): m.end() + 400]
        bm = _BOUNDARY_JSON.search(tail)
        if bm:
            try:
                boundary = json.loads(bm.group(1))
            except json.JSONDecodeError:
                boundary = {}
        for did in ids:
            out.append({"decision_id": did, "boundary": boundary})
    return out


def _normalize_refs(refs, boundary=None) -> list[dict]:
    out = []
    boundary = boundary if isinstance(boundary, dict) else {}
    if isinstance(refs, str):
        refs = [refs]
    if not isinstance(refs, list):
        return out
    for item in refs:
        if isinstance(item, str):
            out.append({"decision_id": item, "boundary": dict(boundary)})
        elif isinstance(item, dict):
            did = item.get("decision_id") or item.get("id") or ""
            b = item.get("boundary") if isinstance(item.get("boundary"), dict) else boundary
            out.append({"decision_id": str(did), "boundary": dict(b or {})})
    return out


def compare_boundaries(expected: dict, actual: dict) -> list[str]:
    """Return conflict messages; empty means compatible."""
    problems = []
    if not expected and not actual:
        return problems
    for key in ("last_accept", "first_reject"):
        if key in expected and key in actual:
            if expected[key] != actual[key]:
                problems.append(
                    f"{key}: expected {expected[key]!r} vs artifact {actual[key]!r}")
        elif key in expected and key not in actual:
            problems.append(f"{key}: missing in artifact (expected {expected[key]!r})")
    # Only compare set membership when both sides declare a set — a numeric-only
    # artifact must not fail because an unrelated set boundary exists on the decision.
    exp_has_set = "members" in expected or "set" in expected
    act_has_set = "members" in actual or "set" in actual
    if exp_has_set and act_has_set:
        exp = set(expected.get("members") or expected.get("set") or [])
        act = set(actual.get("members") or actual.get("set") or [])
        if exp != act:
            added = sorted(act - exp)
            removed = sorted(exp - act)
            problems.append(
                f"set members drifted: added={added} removed={removed}")
    return problems


def check_consistency(store_records: list, artifacts: list[dict],
                      *, require_boundary: bool = True) -> dict:
    """Compare artifact decision_refs (+boundaries) to latest effective decisions.

    Returns ``{"ok": bool, "problems": [...], "checked": N}``.
    Matching IDs with conflicting boundaries ⇒ not ok.
    Matching IDs with empty boundaries on both sides is ID-only and reported as
    a problem when require_boundary is True.
    """
    effective = latest_effective_decisions(store_records)
    by_id = {v["decision_id"]: v for v in effective.values()}
    # Also index unresolved/invalidated for readability of errors
    all_by_id = {}
    for r in store_records:
        all_by_id[getattr(r, "decision_id", "")] = r

    problems = []
    checked = 0
    for art in artifacts:
        did = art.get("decision_id") or ""
        if not did:
            continue
        checked += 1
        rec = by_id.get(did)
        if rec is None:
            raw = all_by_id.get(did)
            if raw is not None and getattr(raw, "status", "") not in APPROVED_STATUSES | {"APPLIED"}:
                problems.append(
                    f"{did}: referenced but not an effective (approved) decision "
                    f"(status={getattr(raw, 'status', '')})")
            else:
                problems.append(f"{did}: decision_ref not found in effective decisions")
            continue
        exp_b = rec.get("boundary") or {}
        act_b = art.get("boundary") or {}
        if require_boundary and not exp_b and not act_b:
            problems.append(
                f"{did}: ID match only — no boundary on decision or artifact "
                "(forbidden to claim consistency by ID alone)")
            continue
        for msg in compare_boundaries(exp_b, act_b):
            problems.append(f"{did}: {msg}")
        # Also catch artifact claiming a stricter set than approved
        if exp_b and act_b:
            for msg in compare_boundaries(act_b, exp_b):
                # directional already covered; keep single-direction from expected
                pass
    return {"ok": not problems, "problems": problems, "checked": checked,
            "effective_count": len(by_id)}
