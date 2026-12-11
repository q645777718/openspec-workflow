"""Acceptance coverage closure: confirm criteria × evidence before \"done\".

Loads user-confirmed acceptance criteria (Validation Matrix rows and/or an
explicit machine ledger), evaluates each against recorded evidence, and
emits idempotent gap-rework tickets for only what still needs work.

Status vocabulary (reuse existing meanings):
  pass            — evidence proves the criterion
  fail            — evidence proves the criterion failed
  not_evaluated   — missing / insufficient / wrong-entry evidence
  na              — approved not-applicable (must carry rationale)

Does not invent new hard gates from model suggestions; does not drop
confirmed criteria when evidence rows are deleted.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from pathlib import Path
from typing import Any

STORE_REL = Path(".flow") / "acceptance-closure.json"
CRITERIA_REL = Path(".flow") / "acceptance-criteria.json"
EVIDENCE_REL = Path(".flow") / "acceptance-evidence.json"
REWORK_REL = Path(".flow") / "acceptance-rework.json"
# Current vs last-success formal matrix bind attempt (R1/R2). Persisted on the
# change so a new process reading accept-coverage/done sees R2 failure without
# needing --run-id. Not under evidence/** (outside G3 cover).
BIND_ATTEMPT_REL = Path(".flow") / "acceptance-bind-attempt.json"
MATRIX_HEAD = re.compile(r"^## Validation Matrix$", re.M)
DOD_HEAD = re.compile(r"^## Definition of Done$", re.M)

# Criteria published by the final-round PostCollector (this RUN_ID bind).
BIND_MATRIX_CRITERIA = ("V-R3-1", "V-R4-1", "V-R4-2", "V-R5-1")
_BIND_CRIT_RE = re.compile(r"\b(V-R[345]-[12])\b")

STATUS_PASS = "pass"
STATUS_FAIL = "fail"
STATUS_NE = "not_evaluated"
STATUS_NA = "na"
STATUSES = (STATUS_PASS, STATUS_FAIL, STATUS_NE, STATUS_NA)

ENTRY_CLI = "cli"
ENTRY_LIBRARY = "library"
ENTRY_REVIEW = "review"
ENTRY_ANY = "any"

GAP_REVERIFY = "reverify"
GAP_FIX = "fix"
GAP_CLARIFY = "clarify"


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _canon(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _read_json(path: Path) -> Any:
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")


def parse_validation_matrix(spec_text: str, *, source: str) -> list[dict]:
    """Parse Validation Matrix rows into criterion dicts (compatible read)."""
    m = MATRIX_HEAD.search(spec_text)
    if not m:
        return []
    d = DOD_HEAD.search(spec_text)
    section = spec_text[m.end(): d.start() if d else len(spec_text)]
    out: list[dict] = []
    for line in section.splitlines():
        if not line.startswith("|") or re.match(r"^\|\s*[-:|\s]+\|$", line):
            continue
        if "验证项 ID" in line or "验证项ID" in line:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 5:
            continue
        vid, scenario, expect, method, evidence = cells[:5]
        grade = cells[5].strip("`") if len(cells) > 5 else "fatal"
        if not vid or vid.lower() in ("id", "验证项 id"):
            continue
        required = grade != "advisory"
        entry = ENTRY_ANY
        method_l = method.lower()
        if "cli" in method_l or "命令" in method or "正式入口" in method:
            entry = ENTRY_CLI
        elif "库" in method or "library" in method_l or "unit" in method_l:
            entry = ENTRY_LIBRARY
        elif "review" in method_l or "评审" in method:
            entry = ENTRY_REVIEW
        expects: dict[str, Any] = {"outcome": "pass", "assertions": []}
        if any(k in expect for k in ("拒绝", "冲突", "reject", "负例")):
            expects["outcome"] = "reject_boundary"
        if "连续" in expect or "成功链" in expect or "chain" in expect.lower():
            expects["chain"] = True
        out.append({
            "id": vid,
            "text": f"{scenario} → {expect}",
            "source": f"{source}#{vid}",
            "source_excerpt": line.strip(),
            "required": required,
            "entry": entry,
            "expects": expects,
            "method": method,
            "evidence_hint": evidence,
            "grade": grade,
            "na_reason": None,
            "depends_on": [],
        })
    return out


def load_matrix_criteria(change_dir: Path | str) -> list[dict]:
    change = Path(change_dir)
    specs = change / "specs"
    rows: list[dict] = []
    if specs.is_dir():
        for path in sorted(specs.rglob("spec.md")):
            rel = str(path.relative_to(change))
            rows.extend(parse_validation_matrix(
                path.read_text(encoding="utf-8"), source=rel))
    return rows


def load_explicit_criteria(change_dir: Path | str) -> list[dict]:
    """Machine ledger (fixtures / overlays). Does not replace matrix rows."""
    raw = _read_json(Path(change_dir) / CRITERIA_REL)
    if raw is None:
        return []
    items = raw if isinstance(raw, list) else raw.get("criteria") or []
    out = []
    for item in items:
        cid = str(item.get("id") or "").strip()
        if not cid:
            continue
        out.append({
            "id": cid,
            "text": item.get("text") or item.get("statement") or cid,
            "source": item.get("source") or str(CRITERIA_REL),
            "source_excerpt": item.get("source_excerpt") or item.get("text") or "",
            "required": bool(item.get("required", True)),
            "entry": item.get("entry") or ENTRY_ANY,
            "expects": dict(item.get("expects") or {"outcome": "pass"}),
            "method": item.get("method") or "",
            "evidence_hint": item.get("evidence_hint") or "",
            "grade": item.get("grade") or ("fatal" if item.get("required", True) else "advisory"),
            "na_reason": item.get("na_reason"),
            "depends_on": list(item.get("depends_on") or []),
        })
    return out


def merge_criteria(matrix: list[dict], explicit: list[dict]) -> list[dict]:
    """Union by id; explicit may enrich/override machine fields, never drop ids."""
    by_id: dict[str, dict] = {}
    for row in matrix:
        by_id[row["id"]] = dict(row)
    for row in explicit:
        cur = by_id.get(row["id"])
        if cur is None:
            by_id[row["id"]] = dict(row)
            continue
        merged = dict(cur)
        for key in ("text", "source", "source_excerpt", "entry", "method",
                    "evidence_hint", "grade", "na_reason"):
            if row.get(key) not in (None, ""):
                merged[key] = row[key]
        if row.get("expects"):
            expects = dict(merged.get("expects") or {})
            expects.update(row["expects"])
            merged["expects"] = expects
        if "required" in row:
            merged["required"] = bool(row["required"])
        deps = list(merged.get("depends_on") or [])
        for d in row.get("depends_on") or []:
            if d not in deps:
                deps.append(d)
        merged["depends_on"] = deps
        by_id[row["id"]] = merged
    return [by_id[k] for k in sorted(by_id)]


def load_criteria(change_dir: Path | str) -> list[dict]:
    return merge_criteria(load_matrix_criteria(change_dir),
                          load_explicit_criteria(change_dir))


def load_evidence(change_dir: Path | str) -> list[dict]:
    raw = _read_json(Path(change_dir) / EVIDENCE_REL)
    if raw is None:
        return []
    items = raw if isinstance(raw, list) else raw.get("evidence") or []
    out = []
    for item in items:
        if not item.get("criterion_id"):
            continue
        out.append(dict(item))
    return out


def load_rework(change_dir: Path | str) -> dict:
    raw = _read_json(Path(change_dir) / REWORK_REL)
    if not isinstance(raw, dict):
        return {"tickets": [], "history": []}
    raw.setdefault("tickets", [])
    raw.setdefault("history", [])
    return raw


def save_evidence(change_dir: Path | str, evidence: list[dict]) -> None:
    _write_json(Path(change_dir) / EVIDENCE_REL, {"evidence": evidence})


def save_criteria(change_dir: Path | str, criteria: list[dict]) -> None:
    _write_json(Path(change_dir) / CRITERIA_REL, {"criteria": criteria})


def save_rework(change_dir: Path | str, store: dict) -> None:
    _write_json(Path(change_dir) / REWORK_REL, store)


def _evidence_for(criterion_id: str, evidence: list[dict]) -> list[dict]:
    return [e for e in evidence if e.get("criterion_id") == criterion_id]


def _needs_run_binding(criterion: dict) -> bool:
    """CLI / reject_boundary / continuous-chain claims require a bound run log."""
    entry = criterion.get("entry") or ENTRY_ANY
    expects = dict(criterion.get("expects") or {})
    if entry == ENTRY_CLI:
        return True
    if expects.get("outcome") == "reject_boundary":
        return True
    if expects.get("chain"):
        return True
    return False


def _resolve_log_path(change_dir: Path, log_path: str) -> Path | None:
    raw = Path(log_path)
    if raw.is_absolute():
        return raw if raw.is_file() else None
    for base in (change_dir, change_dir.parent.parent.parent, Path.cwd()):
        cand = (base / raw).resolve()
        if cand.is_file():
            return cand
    return None


def _load_run_record(change_dir: Path, ev: dict) -> tuple[dict | None, str]:
    """Load and verify the bound business-CLI run record.

    Evidence must point at a warehouse log via ``log_path``. The file sha (or
    stdout sha) must match what the evidence declares. Returns (record, err).
    """
    log_path = ev.get("log_path")
    if not log_path:
        return None, "missing log_path for provenance-bound evidence"
    path = _resolve_log_path(change_dir, str(log_path))
    if path is None:
        return None, f"log_path not found: {log_path}"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return None, f"cannot read log_path: {exc}"

    file_sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    declared_file = ev.get("log_sha256") or ev.get("file_sha256")
    if declared_file and declared_file != file_sha:
        return None, "log_sha256 mismatch (stale or tampered run log)"

    # Prefer last JSONL run event; fall back to whole-file stdout binding.
    record: dict | None = None
    run_id_want = ev.get("run_id")
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if obj.get("event") not in (None, "run"):
            continue
        if run_id_want and obj.get("run_id") != run_id_want:
            continue
        record = obj
    if record is None and run_id_want:
        return None, f"run_id {run_id_want!r} not found in log"
    if record is None:
        # Plain text log: synthesize a record from evidence + file body.
        record = {
            "stdout": text,
            "stderr": "",
            "rc": ev.get("rc"),
            "command": ev.get("command"),
            "run_id": ev.get("run_id") or _sha(text),
            "stdout_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "conflict_code": None,
            "crash": False,
            "complete": False,
            "change": None,
            "decision_id": None,
            "ticket": None,
            "synthetic": True,
        }

    stdout = str(record.get("stdout") or "")
    stdout_sha = record.get("stdout_sha256") or hashlib.sha256(
        stdout.encode("utf-8")).hexdigest()
    declared_out = ev.get("stdout_sha256")
    if declared_out and declared_out != stdout_sha:
        return None, "stdout_sha256 mismatch (evidence not bound to this run)"

    # rc in evidence must match the run record when both present.
    if "rc" in ev and ev.get("rc") is not None and record.get("rc") is not None:
        if str(ev.get("rc")) != str(record.get("rc")):
            return None, f"rc mismatch evidence={ev.get('rc')} log={record.get('rc')}"

    record = dict(record)
    record["_log_path"] = str(path)
    record["_file_sha256"] = file_sha
    record["_stdout_sha256"] = stdout_sha
    record["_stdout"] = stdout
    record["_stderr"] = str(record.get("stderr") or "")
    return record, ""


def _log_conflict_code(record: dict) -> str | None:
    """Extract boundary conflict from run log body — never from hand-filled fields alone."""
    if record.get("conflict_code"):
        # Only trust conflict_code when it also appears in stdout/stderr.
        code = str(record["conflict_code"])
        body = record.get("_stdout", "") + "\n" + record.get("_stderr", "")
        if f"CONFLICT:{code}" in body or code in body.split():
            return code
        # Structured field present but not in body → ignore (hand-filled).
    body = record.get("_stdout", "") + "\n" + record.get("_stderr", "")
    m = re.search(r"CONFLICT:([A-Za-z0-9_.-]+)", body)
    if m:
        return m.group(1)
    return None


def _assertions_in_log(expects: dict, record: dict) -> bool:
    needed = list(expects.get("assertions") or [])
    if not needed:
        return True
    body = record.get("_stdout", "") + "\n" + record.get("_stderr", "")
    for a in needed:
        if a not in body:
            return False
    return True


def _assertions_ok(expects: dict, ev: dict, record: dict | None = None) -> bool:
    needed = list(expects.get("assertions") or [])
    if not needed:
        return True
    if record is not None:
        # Provenance path: ignore self-reported assertions_found.
        return _assertions_in_log(expects, record)
    found = set(ev.get("assertions_found") or [])
    log = str(ev.get("log") or ev.get("stdout") or "")
    for a in needed:
        if a in found or a in log:
            continue
        return False
    return True


def _chain_ok(expects: dict, ev: dict, record: dict | None = None) -> tuple[bool, str]:
    if not expects.get("chain"):
        return True, ""
    if ev.get("fragmented"):
        return False, "fragmented runs cannot prove continuous path"
    if record is None:
        return False, "chain requires bound run log (cannot trust hand-filled complete)"

    # Continuous path must be proven by ONE run_id carrying change/decision/ticket
    # and a successful complete outcome. Cross-ticket stitch (claiming complete
    # while log shows different ticket / incomplete) ⇒ not_evaluated even when
    # fragmented is omitted.
    change = record.get("change")
    decision_id = record.get("decision_id")
    ticket = record.get("ticket")
    claimed = dict(ev.get("chain") or {})
    for key, got in (("change", change), ("decision_id", decision_id), ("ticket", ticket)):
        want = claimed.get(key)
        if want and got and want != got:
            return False, f"chain stitch detected: claimed {key}={want!r} log={got!r}"
        if not (want or got):
            return False, f"chain missing {key} in bound run"
    if claimed.get("ticket") and ticket and claimed.get("ticket") != ticket:
        return False, "cross-ticket stitch cannot prove continuous path"
    if not record.get("complete"):
        return False, "chain incomplete (dispatch/result not both proven on same run_id)"
    if str(record.get("rc")) not in ("0",):
        return False, "chain dispatch/result failed in bound run"
    # Final assertion (if required) must appear in the SAME run stdout.
    return True, ""


def _entry_ok(need: str, ev: dict, record: dict | None = None) -> tuple[bool, str]:
    got = ev.get("entry") or ENTRY_ANY
    if need in (None, "", ENTRY_ANY):
        return True, ""
    if need == ENTRY_CLI:
        if got == ENTRY_LIBRARY and record is None:
            return False, "entry_mismatch: library evidence cannot satisfy formal CLI"
        if record is None and got == ENTRY_CLI:
            return False, "entry_mismatch: cli claim without bound run log"
        if record is not None:
            cmd = record.get("command") or ev.get("command")
            if not cmd:
                return False, "entry_mismatch: bound run missing command argv"
            return True, ""
        if got != ENTRY_CLI:
            return False, f"entry_mismatch: need cli, got {got}"
    if got == need:
        return True, ""
    if need == ENTRY_CLI and got == ENTRY_LIBRARY:
        return False, "entry_mismatch: library evidence cannot satisfy formal CLI"
    if need == ENTRY_LIBRARY and got == ENTRY_CLI:
        return True, ""  # CLI is stronger than library for library-level claims
    if need == ENTRY_REVIEW and got != ENTRY_REVIEW:
        return False, f"entry_mismatch: need review, got {got}"
    return False, f"entry_mismatch: need {need}, got {got}"


def _reject_boundary_ok(expects: dict, ev: dict,
                        record: dict | None = None) -> tuple[str, str]:
    """Return (status, reason) for negative boundary criteria.

    conflict_code must be recoverable from the bound run log. Hand-filled
    conflict_code alone, or success output that merely mentions the code,
    cannot PASS.
    """
    if record is None:
        return STATUS_NE, "reject_boundary requires bound run log"
    rc = record.get("rc")
    crash = bool(record.get("crash") or ev.get("crash") or ev.get("config_error")
                 or ev.get("failure_class") in ("crash", "config", "env")
                 or "CRASH:" in (record.get("_stderr") or "")
                 or "CRASH:" in (record.get("_stdout") or ""))
    if crash:
        return STATUS_FAIL, "non-boundary failure (crash/config/env) ≠ boundary reject"

    want = expects.get("conflict_code")
    conflict = _log_conflict_code(record)
    # Success rc cannot prove boundary reject even if conflict token appears.
    if rc in (0, "0"):
        return STATUS_FAIL, "expected boundary reject but command succeeded"

    if want:
        if conflict == want:
            return STATUS_PASS, "boundary conflict matched in bound log"
        if conflict:
            return STATUS_FAIL, f"conflict {conflict!r} ≠ required {want!r}"
        # Hand-filled evidence.conflict_code is ignored without log support.
        return STATUS_NE, "rc!=0 without identifiable boundary conflict in log"
    if conflict:
        return STATUS_PASS, "boundary conflict identified in bound log"
    if rc not in (0, "0", None):
        return STATUS_NE, "rc!=0 alone cannot prove boundary reject"
    return STATUS_FAIL, "no boundary reject evidence"


def evaluate_criterion(criterion: dict, evidence: list[dict],
                       *, live_fps: dict[str, str] | None = None,
                       change_dir: Path | str | None = None) -> dict:
    cid = criterion["id"]
    change = Path(change_dir) if change_dir else Path(".")

    def _row(status, reason, *, refs=None, gap=None):
        return {
            "id": cid,
            "status": status,
            "reason": reason,
            "required": bool(criterion.get("required", True)),
            "text": criterion.get("text"),
            "source": criterion.get("source"),
            "evidence_refs": refs or [],
            "gap": gap,
        }

    if criterion.get("na_reason"):
        return _row(STATUS_NA, f"approved N/A: {criterion['na_reason']}")

    rows = _evidence_for(cid, evidence)
    if not rows:
        return _row(STATUS_NE, "missing evidence")

    # Prefer newest matching row.
    ev = rows[-1]
    expects = dict(criterion.get("expects") or {})
    need_entry = criterion.get("entry") or ENTRY_ANY
    refs = [ev.get("id") or ev.get("path") or ev.get("log_path") or "evidence"]

    # Stale: depends_on fingerprints drifted since evidence was recorded.
    live_fps = live_fps or {}
    stale = []
    recorded = dict(ev.get("fingerprints") or {})
    for dep in criterion.get("depends_on") or []:
        if dep in live_fps and dep in recorded and live_fps[dep] != recorded[dep]:
            stale.append(dep)
        elif dep in live_fps and dep not in recorded:
            stale.append(dep)
    if stale:
        return _row(STATUS_NE, f"stale evidence; deps changed: {stale}",
                    refs=refs, gap=GAP_REVERIFY)

    record = None
    if _needs_run_binding(criterion):
        record, bind_err = _load_run_record(change, ev)
        if bind_err:
            return _row(STATUS_NE, bind_err, refs=refs, gap=GAP_REVERIFY)

    ok_entry, entry_reason = _entry_ok(need_entry, ev, record)
    if not ok_entry:
        return _row(STATUS_NE, entry_reason, refs=refs, gap=GAP_REVERIFY)

    if expects.get("outcome") == "reject_boundary":
        status, reason = _reject_boundary_ok(expects, ev, record)
        gap = None
        if status == STATUS_NE:
            gap = GAP_REVERIFY
        elif status == STATUS_FAIL:
            gap = GAP_FIX
        return _row(status, reason, refs=refs, gap=gap)

    ok_chain, chain_reason = _chain_ok(expects, ev, record)
    if not ok_chain:
        return _row(STATUS_NE, chain_reason, refs=refs, gap=GAP_REVERIFY)

    if not _assertions_ok(expects, ev, record):
        return _row(STATUS_NE, "required assertions not found in bound run log",
                    refs=refs, gap=GAP_REVERIFY)

    if ev.get("declared_fail"):
        return _row(STATUS_FAIL, ev.get("fail_reason") or "evidence declares failure",
                    refs=refs, gap=GAP_FIX)

    outcome = expects.get("outcome", "pass")
    if outcome == "pass":
        rc = record.get("rc") if record is not None else ev.get("rc")
        if rc not in (0, "0", None) and need_entry == ENTRY_CLI:
            return _row(STATUS_FAIL, f"formal entry rc={rc} (success path required)",
                        refs=refs, gap=GAP_FIX)
        if ev.get("result") == "CANDIDATE" and expects.get("require_success_result"):
            return _row(STATUS_NE,
                        "CANDIDATE/helper output ≠ successful dispatch result",
                        refs=refs, gap=GAP_REVERIFY)

    return _row(STATUS_PASS, "evidence satisfies criterion", refs=refs)


def load_bind_attempt(change_dir: Path | str) -> dict | None:
    """Load bind-attempt ledger; None if absent (legacy / unrelated changes)."""
    raw = _read_json(Path(change_dir) / BIND_ATTEMPT_REL)
    return raw if isinstance(raw, dict) else None


def save_bind_attempt(change_dir: Path | str, payload: dict) -> None:
    _write_json(Path(change_dir) / BIND_ATTEMPT_REL, payload)


def parse_failed_criteria_from_error(exc: BaseException) -> list[str]:
    """Extract V-R3-1 / V-R4-1 / … ids named in collector errors."""
    text = str(exc)
    found: list[str] = []
    for m in _BIND_CRIT_RE.finditer(text):
        cid = m.group(1)
        if cid not in found:
            found.append(cid)
    return found


def begin_bind_attempt(change_dir: Path | str, *, run_id: str,
                       pending: list[str] | None = None) -> dict:
    """Mark current bind as attempting (blocks old PASS until succeed/fail)."""
    change = Path(change_dir)
    prev = load_bind_attempt(change) or {"version": 1}
    pending_ids = list(pending or BIND_MATRIX_CRITERIA)
    current = {
        "run_id": run_id,
        "status": "attempting",
        "pending_criteria": pending_ids,
        "failed_criteria": [],
        "reason": None,
        "materials": [],
        "started_at": _now(),
    }
    payload = {
        "version": 1,
        "current": current,
        "last_success": prev.get("last_success"),
    }
    save_bind_attempt(change, payload)
    return payload


def fail_bind_attempt(change_dir: Path | str, *, run_id: str,
                      failed_criteria: list[str], reason: str,
                      materials: list[str] | None = None) -> dict:
    """Persist R2 failure on the change so new-process CLI sees NE."""
    change = Path(change_dir)
    prev = load_bind_attempt(change) or {"version": 1}
    ids = list(failed_criteria) or list(BIND_MATRIX_CRITERIA)
    current = {
        "run_id": run_id,
        "status": "failed",
        "pending_criteria": [],
        "failed_criteria": ids,
        "reason": reason,
        "materials": list(materials or []),
        "failed_at": _now(),
        "started_at": ((prev.get("current") or {}).get("started_at")),
    }
    payload = {
        "version": 1,
        "current": current,
        "last_success": prev.get("last_success"),
    }
    save_bind_attempt(change, payload)
    return payload


def succeed_bind_attempt(change_dir: Path | str, *, run_id: str,
                         bound_criteria: list[str] | None = None) -> dict:
    """Mark this RUN_ID bind as current success; clear failure overlay."""
    change = Path(change_dir)
    prev = load_bind_attempt(change) or {"version": 1}
    ids = list(bound_criteria or BIND_MATRIX_CRITERIA)
    success = {
        "run_id": run_id,
        "status": "succeeded",
        "bound_criteria": ids,
        "bound_at": _now(),
    }
    payload = {
        "version": 1,
        "current": success,
        "last_success": dict(success),
    }
    # Preserve prior last_success history pointer only via current overwrite;
    # last_success always tracks the latest successful bind.
    _ = prev  # kept for API symmetry / future history list
    save_bind_attempt(change, payload)
    return payload


def _apply_bind_attempt_overlay(change: Path, rows: list[dict]) -> dict | None:
    """Force NE for criteria blocked by a non-succeeded current bind attempt.

    Preserves R1 evidence on disk; does not shrink the denominator. Unrelated
    changes with no bind-attempt file are untouched.
    """
    attempt = load_bind_attempt(change)
    if not attempt:
        return None
    current = attempt.get("current") or {}
    status = current.get("status")
    if status == "succeeded":
        return {"bind_attempt": current, "overlaid": []}
    if status not in ("failed", "attempting"):
        return None
    if status == "failed":
        blocked = list(current.get("failed_criteria") or [])
    else:
        blocked = list(current.get("pending_criteria") or BIND_MATRIX_CRITERIA)
    if not blocked:
        blocked = list(BIND_MATRIX_CRITERIA)
    blocked_set = set(blocked)
    run_id = current.get("run_id") or "?"
    reason = current.get("reason") or (
        f"bind attempt {run_id} still in progress — prior PASS not current"
        if status == "attempting"
        else f"bind attempt {run_id} failed"
    )
    overlaid = []
    for row in rows:
        if row.get("id") not in blocked_set:
            continue
        if row.get("status") == STATUS_NA:
            continue
        row["status"] = STATUS_NE
        row["reason"] = (
            f"bind attempt {run_id} ({status}): {reason}"
        )
        row["gap"] = GAP_REVERIFY
        row["bind_attempt_run_id"] = run_id
        row["bind_attempt_status"] = status
        overlaid.append(row["id"])
    return {"bind_attempt": current, "overlaid": overlaid}


def evaluate(change_dir: Path | str,
             *, live_fps: dict[str, str] | None = None,
             criteria: list[dict] | None = None,
             evidence: list[dict] | None = None) -> dict:
    change = Path(change_dir)
    criteria = criteria if criteria is not None else load_criteria(change)
    evidence = evidence if evidence is not None else load_evidence(change)
    live_fps = live_fps if live_fps is not None else load_live_fingerprints(change)

    rows = [evaluate_criterion(c, evidence, live_fps=live_fps, change_dir=change)
            for c in criteria]
    overlay_meta = _apply_bind_attempt_overlay(change, rows)
    # Denominator integrity: criteria list is authoritative; deleting evidence
    # cannot remove a criterion from the report.
    summary = {
        "pass": sum(1 for r in rows if r["status"] == STATUS_PASS),
        "fail": sum(1 for r in rows if r["status"] == STATUS_FAIL),
        "not_evaluated": sum(1 for r in rows if r["status"] == STATUS_NE),
        "na": sum(1 for r in rows if r["status"] == STATUS_NA),
        "total": len(rows),
        "required_total": sum(1 for r in rows if r.get("required")),
    }
    blockers = [
        r for r in rows
        if r.get("required") and r["status"] in (STATUS_FAIL, STATUS_NE)
    ]
    overall = STATUS_PASS if not blockers else (
        STATUS_FAIL if any(r["status"] == STATUS_FAIL for r in blockers)
        else STATUS_NE
    )
    out = {
        "change": change.name,
        "overall": overall,
        "summary": summary,
        "rows": rows,
        "blockers": [r["id"] for r in blockers],
        "generated_at": _now(),
    }
    if overlay_meta is not None:
        out["bind_attempt"] = overlay_meta.get("bind_attempt")
        out["bind_attempt_overlaid"] = overlay_meta.get("overlaid")
    return out


def load_live_fingerprints(change_dir: Path | str) -> dict[str, str]:
    """Optional live fingerprint map from .flow/acceptance-fingerprints.json."""
    raw = _read_json(Path(change_dir) / ".flow" / "acceptance-fingerprints.json")
    if isinstance(raw, dict):
        return {str(k): str(v) for k, v in raw.items()}
    return {}


def save_live_fingerprints(change_dir: Path | str, fps: dict[str, str]) -> None:
    _write_json(Path(change_dir) / ".flow" / "acceptance-fingerprints.json", fps)


def evidence_from_run(
    change_dir: Path | str,
    *,
    criterion_id: str,
    log_path: str,
    run_id: str | None = None,
    entry: str = ENTRY_CLI,
    evidence_id: str | None = None,
    chain: dict | None = None,
    fragmented: bool | None = None,
) -> dict:
    """Build an evidence row bound to a fixture/business CLI run log.

    Reads the log, picks the matching run record, and fills command/rc/sha
    fields from that record — callers must not invent assertions or conflicts.
    """
    change = Path(change_dir)
    stub = {"log_path": log_path, "run_id": run_id}
    record, err = _load_run_record(change, stub)
    if err or record is None:
        raise ValueError(f"cannot bind evidence: {err or 'no record'}")
    row = {
        "criterion_id": criterion_id,
        "entry": entry,
        "id": evidence_id or f"ev-{criterion_id}-{record.get('run_id')}",
        "log_path": log_path,
        "run_id": record.get("run_id"),
        "command": record.get("command"),
        "rc": record.get("rc"),
        "stdout_sha256": record.get("_stdout_sha256") or record.get("stdout_sha256"),
        "log_sha256": record.get("_file_sha256"),
    }
    if chain is not None:
        row["chain"] = chain
    elif any(record.get(k) for k in ("change", "decision_id", "ticket")):
        row["chain"] = {
            "change": record.get("change"),
            "decision_id": record.get("decision_id"),
            "ticket": record.get("ticket"),
            "complete": bool(record.get("complete")),
        }
    if fragmented is not None:
        row["fragmented"] = bool(fragmented)
    return row


def gap_ticket_id(criterion_id: str, gap_kind: str) -> str:
    return f"ACC-{gap_kind.upper()}-{criterion_id}"


def dispatch_gaps(evaluation: dict, change_dir: Path | str | None = None) -> dict:
    """Create/update rework tickets only for gaps; idempotent by ticket id.

    Returns materials for the next dispatch: only gap criteria, not full context
    of already-passing items.
    """
    store = load_rework(change_dir) if change_dir else {"tickets": [], "history": []}
    existing = {t["id"]: t for t in store.get("tickets") or []}
    created = []
    materials = []
    for row in evaluation.get("rows") or []:
        if row["status"] in (STATUS_PASS, STATUS_NA):
            # Close any open ticket for this criterion.
            for tid, ticket in list(existing.items()):
                if ticket.get("criterion_id") == row["id"] and ticket.get("status") == "open":
                    ticket["status"] = "closed"
                    ticket["closed_at"] = _now()
                    ticket["close_reason"] = f"criterion now {row['status']}"
            continue
        gap = row.get("gap") or (
            GAP_FIX if row["status"] == STATUS_FAIL else GAP_REVERIFY
        )
        if row["status"] == STATUS_NE and "boundary" in (row.get("reason") or "").lower():
            # Insufficient proof of reject → reverify; implementation wrong → fix already set.
            pass
        tid = gap_ticket_id(row["id"], gap)
        payload = {
            "id": tid,
            "criterion_id": row["id"],
            "gap": gap,
            "status": "open",
            "reason": row.get("reason"),
            "text": row.get("text"),
            "source": row.get("source"),
            "materials": {
                "criterion_id": row["id"],
                "source": row.get("source"),
                "reason": row.get("reason"),
                # Explicitly omit passing siblings' full context.
                "include_passing_context": False,
            },
        }
        materials.append(payload["materials"])
        if tid in existing and existing[tid].get("status") == "open":
            # Idempotent: refresh reason, do not duplicate.
            existing[tid]["reason"] = payload["reason"]
            existing[tid]["materials"] = payload["materials"]
            existing[tid]["updated_at"] = _now()
            continue
        if tid in existing and existing[tid].get("status") == "closed":
            # Re-open if the criterion regressed.
            existing[tid] = {**payload, "reopened_at": _now(),
                             "prior_closed_at": existing[tid].get("closed_at")}
            created.append(tid)
            continue
        existing[tid] = {**payload, "created_at": _now()}
        created.append(tid)

    store["tickets"] = list(existing.values())
    store["history"] = list(store.get("history") or [])
    store["history"].append({
        "at": _now(),
        "overall": evaluation.get("overall"),
        "created": created,
        "open_count": sum(1 for t in store["tickets"] if t.get("status") == "open"),
    })
    if change_dir is not None:
        save_rework(change_dir, store)
    open_tickets = [t for t in store["tickets"] if t.get("status") == "open"]
    return {
        "created": created,
        "open_tickets": open_tickets,
        "materials": materials,
        "open_count": len(open_tickets),
    }


def short_report(evaluation: dict, gaps: dict | None = None) -> str:
    """Daily short output: overall, failing/missing standards, next action."""
    lines = [
        f"acceptance-closure: overall={evaluation['overall']}",
        (
            f"summary pass={evaluation['summary']['pass']} "
            f"fail={evaluation['summary']['fail']} "
            f"not_evaluated={evaluation['summary']['not_evaluated']} "
            f"na={evaluation['summary']['na']} "
            f"total={evaluation['summary']['total']}"
        ),
    ]
    blockers = [
        r for r in evaluation.get("rows") or []
        if r["id"] in set(evaluation.get("blockers") or [])
    ]
    if blockers:
        lines.append("blockers:")
        for r in blockers:
            lines.append(f"  - {r['id']}: {r['status']} — {r.get('reason')}")
    else:
        lines.append("blockers: (none)")
    if gaps is not None:
        lines.append(f"rework_open={gaps.get('open_count', 0)}")
        if gaps.get("created"):
            lines.append("rework_created=" + ",".join(gaps["created"]))
        elif gaps.get("open_tickets"):
            lines.append(
                "rework_existing="
                + ",".join(t["id"] for t in gaps["open_tickets"])
            )
    if evaluation["overall"] == STATUS_PASS:
        lines.append("next: proceed (all required criteria satisfied)")
    elif gaps and gaps.get("open_tickets"):
        kinds = sorted({t.get("gap") for t in gaps["open_tickets"]})
        lines.append(
            "next: dispatch gap tickets only ("
            + ",".join(k for k in kinds if k)
            + ")"
        )
    else:
        lines.append("next: record evidence or fix failures for blockers")
    return "\n".join(lines)


def run_closure(change_dir: Path | str, *, persist: bool = True) -> dict:
    """Evaluate + dispatch gaps; persist matrix snapshot under .flow/."""
    change = Path(change_dir)
    evaluation = evaluate(change)
    gaps = dispatch_gaps(evaluation, change if persist else None)
    report = {
        "evaluation": evaluation,
        "gaps": {
            "created": gaps["created"],
            "open_count": gaps["open_count"],
            "open_tickets": gaps["open_tickets"],
            "materials": gaps["materials"],
        },
        "short": short_report(evaluation, gaps),
    }
    if persist:
        snap = {
            "version": 1,
            "generated_at": _now(),
            "overall": evaluation["overall"],
            "summary": evaluation["summary"],
            "rows": evaluation["rows"],
            "blockers": evaluation["blockers"],
            "rework_open": gaps["open_count"],
        }
        if evaluation.get("bind_attempt"):
            snap["bind_attempt"] = evaluation["bind_attempt"]
            snap["bind_attempt_overlaid"] = evaluation.get("bind_attempt_overlaid") or []
        _write_json(change / STORE_REL, snap)
    return report


def overall_blocks_done(evaluation: dict) -> bool:
    """True when formal completion must not claim all-pass."""
    return evaluation.get("overall") != STATUS_PASS
