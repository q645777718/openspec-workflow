"""Decision → ticket/acceptance consistency (refs + boundaries).

Never treat matching IDs alone as semantic agreement. Compare accepted
boundaries (numeric last_accept/first_reject, set members) against what
tickets/samples declare.

Ticket contract (selective inheritance): recognized keys on the artifact
boundary declare which dimensions that ticket inherits. A multi-dimension
decision does not force every related ticket to copy every boundary key.
An empty / unrecognized-only boundary that still refs a constrained
decision is treated as claiming all of that decision's dimensions — so
``boundary={}`` cannot sneak past a set-only decision by ID alone.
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

_NUMERIC_KEYS = ("last_accept", "first_reject")
_SET_KEYS = ("members", "set")


def load_artifact_decisions(path: Path | str,
                            *, ticket_id: str | None = None) -> list[dict]:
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
        return _from_json(raw, ticket_id=ticket_id, source=str(path))
    return _from_markdown(text, ticket_id=ticket_id, source=str(path))


def collect_change_artifacts(change_dir: Path | str,
                             extra_paths: list[Path | str] | None = None,
                             *, ticket_id: str | None = None) -> list[dict]:
    """Load decision_refs from the standard artifact set (+ optional extras).

    When ``ticket_id`` is set, extras are tagged with that ticket so serial
    ``ticket-accept --artifact`` scopes correctly.
    """
    change = Path(change_dir)
    artifacts: list[dict] = []
    for rel in ARTIFACT_RELS:
        artifacts.extend(load_artifact_decisions(change / rel))
    for path in extra_paths or []:
        artifacts.extend(load_artifact_decisions(path, ticket_id=ticket_id))
    return artifacts


def filter_artifacts_for_ticket(artifacts: list[dict], ticket_id: str) -> list[dict]:
    """Keep only artifacts that belong to ``ticket_id``.

    Change-level shared files without a ticket tag are excluded from single-ticket
    acceptance so an unrelated ticket's bad boundary cannot fail this ticket.
    """
    tid = str(ticket_id)
    return [a for a in artifacts if str(a.get("ticket_id") or "") == tid]


def check_change_consistency(change_dir: Path | str, store_records: list,
                             *, require_boundary: bool = True,
                             extra_paths: list[Path | str] | None = None,
                             ticket_id: str | None = None) -> dict:
    """Run boundary consistency against a change's ticket/acceptance artifacts.

    ``ticket_id`` scopes the scan to that ticket's artifacts (serial accept /
    task-done). Omit it for change-level ``verify.py decision-consistency``.
    """
    artifacts = collect_change_artifacts(
        change_dir, extra_paths=extra_paths, ticket_id=ticket_id)
    if ticket_id is not None:
        artifacts = filter_artifacts_for_ticket(artifacts, ticket_id)
    result = check_consistency(store_records, artifacts,
                               require_boundary=require_boundary)
    result["artifact_count"] = len(artifacts)
    if ticket_id is not None:
        result["ticket_id"] = str(ticket_id)
    return result


def _ticket_id_of(raw: dict, fallback: str | None = None) -> str | None:
    for key in ("ticket_id", "ticket", "task_id"):
        val = raw.get(key)
        if val is not None and str(val).strip():
            return str(val).strip()
    # Ticket row shape: ``{"id": "T-A", "decision_refs": [...]}``. Never treat a
    # decision-ref object's ``id`` (decision id) as a ticket tag.
    if "decision_refs" in raw and raw.get("id") is not None and str(raw.get("id")).strip():
        return str(raw["id"]).strip()
    return fallback


def _from_json(raw: Any, *, ticket_id: str | None = None,
               source: str | None = None) -> list[dict]:
    out = []
    if isinstance(raw, dict):
        here = _ticket_id_of(raw, ticket_id)
        if "decision_refs" in raw:
            for item in _normalize_refs(raw.get("decision_refs"), raw.get("boundary")):
                if here:
                    item["ticket_id"] = here
                if source:
                    item["source"] = source
                out.append(item)
        for key in ("tickets", "samples", "items", "rows"):
            if isinstance(raw.get(key), list):
                for item in raw[key]:
                    child_tid = here
                    if isinstance(item, dict):
                        child_tid = _ticket_id_of(item, here)
                    out.extend(_from_json(item, ticket_id=child_tid, source=source))
    elif isinstance(raw, list):
        for item in raw:
            out.extend(_from_json(item, ticket_id=ticket_id, source=source))
    return out


_REF_LINE = re.compile(
    r"decision_refs?\s*[:=]\s*`?([A-Za-z0-9_.,\-\s]+)`?", re.I)
_BOUNDARY_JSON = re.compile(r"boundary\s*[:=]\s*(\{.*?\})", re.I | re.S)
_FENCE_JSON = re.compile(r"```json\s*(\{.*?\})\s*```", re.I | re.S)
_TICKET_LINE = re.compile(
    r"(?:ticket|task)(?:_id)?\s*[:=]\s*`?([A-Za-z0-9_.\-]+)`?", re.I)


def _from_markdown(text: str, *, ticket_id: str | None = None,
                   source: str | None = None) -> list[dict]:
    out = []
    for block in _FENCE_JSON.findall(text):
        try:
            raw = json.loads(block)
        except json.JSONDecodeError:
            continue
        out.extend(_from_json(raw, ticket_id=ticket_id, source=source))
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
        head = text[max(0, m.start() - 200): m.start()]
        tm = _TICKET_LINE.search(head) or _TICKET_LINE.search(tail)
        here = tm.group(1) if tm else ticket_id
        for did in ids:
            item = {"decision_id": did, "boundary": boundary}
            if here:
                item["ticket_id"] = here
            if source:
                item["source"] = source
            out.append(item)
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
            row = {"decision_id": str(did), "boundary": dict(b or {})}
            tid = _ticket_id_of(item)
            if tid:
                row["ticket_id"] = tid
            out.append(row)
    return out


def _has_set(boundary: dict) -> bool:
    return any(k in boundary for k in _SET_KEYS)


def _set_values(boundary: dict) -> set:
    if "members" in boundary:
        raw = boundary.get("members")
    else:
        raw = boundary.get("set")
    if raw is None:
        return set()
    return {str(x) for x in raw}


def compare_boundaries(expected: dict, actual: dict) -> list[str]:
    """Return conflict messages; empty means compatible.

    Distinguishes:
      * missing set field (key absent while this ticket inherits set)
      * explicit empty set ``members: []`` vs non-empty decision
      * member set drift

    Selective inheritance: if the artifact declares recognized boundary keys,
    only those dimension families are checked. If it declares none (e.g.
    ``boundary={}``), all dimensions present on the decision are required —
    ID-only inheritance of a set decision is a missing-set failure.
    """
    problems = []
    if not expected and not actual:
        return problems

    recognized = any(k in actual for k in (*_NUMERIC_KEYS, *_SET_KEYS))
    check_numeric = (
        any(k in actual for k in _NUMERIC_KEYS) if recognized
        else any(k in expected for k in _NUMERIC_KEYS))
    check_set = _has_set(actual) if recognized else _has_set(expected)

    if check_numeric:
        for key in _NUMERIC_KEYS:
            if key not in expected:
                continue
            if key in actual:
                if expected[key] != actual[key]:
                    problems.append(
                        f"{key}: expected {expected[key]!r} vs artifact {actual[key]!r}")
            else:
                problems.append(
                    f"{key}: missing in artifact (expected {expected[key]!r})")

    if check_set:
        if not _has_set(actual):
            problems.append(
                f"members: missing in artifact "
                f"(expected {sorted(_set_values(expected))!r})")
        elif _has_set(expected):
            exp = _set_values(expected)
            act = _set_values(actual)
            if exp != act:
                added = sorted(act - exp)
                removed = sorted(exp - act)
                problems.append(
                    f"set members drifted: added={added} removed={removed}")
        # actual claims a set while decision has none → no conflict (superset-ish)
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
            prefix = f"{did}"
            src = art.get("ticket_id") or art.get("source")
            if src:
                problems.append(f"{prefix} (ticket/artifact={src}): {msg}")
            else:
                problems.append(f"{prefix}: {msg}")
    return {"ok": not problems, "problems": problems, "checked": checked,
            "effective_count": len(by_id)}
