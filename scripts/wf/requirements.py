"""Requirement interview state machine, ledgers, baseline and change impact.

Single store per change: ``<change>/.flow/requirements.json``. The baseline is a
semantic hash over requirements/assumptions/questions/adversarial findings and
independent reviews, bound to a real decision id and (when an external key is
configured) signed with HMAC-SHA256 over the full digest plus change/version/
decision identity. A tampered store cannot verify.

``semantic-v2`` excludes volatile fields (``project_context.at``/``target``,
``paused``, ``budget``) so the same requirement content produces the same
baseline hash across directories and runs. Legacy stores without ``hash_algo``
keep the original blacklist algorithm and remain verifiable.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import tempfile
import time
from pathlib import Path

STORE_REL = Path(".flow") / "requirements.json"
STATE_REL = Path(".flow") / "requirement-state.json"

HASH_ALGO = "semantic-v2"
LEGACY_HASH_ALGO = "legacy-v1"
SIGNATURE_ALG = "hmac-sha256"
SIGNATURE_VERSION = 2
KEY_ENV_RAW = "OPENSPEC_REQUIREMENT_HMAC_KEY"
KEY_ENV_FILES = ("OPENSPEC_REQUIREMENT_HMAC_KEY_FILE",
                 "OPENSPEC_DECISION_HMAC_KEY_FILE")

STATES = (
    "exploring", "analyzing", "identifying_gaps", "awaiting_clarification",
    "awaiting_decision", "adversarial", "blocked", "ready", "confirmed",
    "invalidated", "cancelled",
)
QUESTION_CLASSES = ("A", "B", "C", "D")
SOURCES = (
    "user_input", "user_answer", "user_decision", "source_fact", "doc_fact",
    "config_test_fact", "agent_inference", "unverified_assumption", "cancelled",
)
SEVERITIES = ("low", "medium", "high", "critical")
SEV_RANK = {name: rank for rank, name in enumerate(SEVERITIES)}
LEGACY_EXCLUDE = ("baseline", "history", "state", "updated_at", "hash_algo", "reviews")


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _canon(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"))


def _hash_body(data: dict, algo: str) -> dict:
    if algo == LEGACY_HASH_ALGO:
        # Exact blacklist of the original algorithm. New top-level keys
        # (hash_algo, reviews) must not change old hashes, but any other extra
        # key keeps behaving exactly as before.
        return {k: v for k, v in data.items() if k not in LEGACY_EXCLUDE}
    return {
        "change_id": data.get("change_id"),
        "requirements": data.get("requirements", []),
        "assumptions": data.get("assumptions", []),
        "questions": data.get("questions", []),
        "adversarial": data.get("adversarial", []),
        "reviews": data.get("reviews", []),
        # Project context is evidence, not requirement content: it is checked by
        # the gate and stored in the evidence copy, but excluded from the hash so
        # a later knowledge refresh cannot invalidate a confirmed baseline.
    }


def _resolve_algo(data: dict, algo: str | None = None) -> str:
    if algo:
        return algo
    algo = (data.get("baseline") or {}).get("hash_algo")
    if algo:
        return algo
    return data.get("hash_algo") or (
        LEGACY_HASH_ALGO if data.get("baseline") else HASH_ALGO)


def compute_hash_full(data: dict, algo: str | None = None) -> str:
    algo = _resolve_algo(data, algo)
    return hashlib.sha256(_canon(_hash_body(data, algo)).encode()).hexdigest()


def compute_hash(data: dict, algo: str | None = None) -> str:
    """Short (display) digest; verification also compares the full digest."""
    return compute_hash_full(data, algo)[:16]


# Kept for callers/tests that used the private helper.
def _hash(payload: dict) -> str:
    return compute_hash(payload)


def key_id(key: bytes) -> str:
    return hashlib.sha256(key).hexdigest()[:16]


def sign_value(key: bytes, value: str) -> str:
    return hmac.new(key, value.encode("utf-8"), hashlib.sha256).hexdigest()


def _signed_message(baseline: dict) -> str:
    return _canon({
        "change_id": baseline.get("change_id") or "",
        "version": baseline.get("version"),
        "decision_id": baseline.get("decision_id") or "",
        "hash_full": baseline.get("hash_full") or "",
    })


def key_from_env(env=None) -> bytes | None:
    """External key discovery. Never reads a key from inside the change dir."""
    env = os.environ if env is None else env
    raw = env.get(KEY_ENV_RAW)
    if raw:
        return raw.encode("utf-8")
    for name in KEY_ENV_FILES:
        path = env.get(name)
        if not path:
            continue
        candidate = Path(path)
        if not candidate.is_file():
            raise ValueError(f"{name} points to a missing key file: {path}")
        return candidate.read_bytes()
    return None


def is_opted_in(change: Path | str) -> bool:
    try:
        text = (Path(change) / ".openspec.yaml").read_text(encoding="utf-8")
    except OSError:
        return False
    return bool(re.search(r"(?m)^\s*requirement_hardening\s*:\s*true\s*(?:#.*)?$", text))


def sign_baseline(data: dict, key: bytes) -> dict:
    if not data.get("baseline"):
        raise ValueError("no baseline to sign")
    if not key:
        raise ValueError("signing requires a non-empty key")
    baseline = data["baseline"]
    full = compute_hash_full(data)
    baseline["hash"] = full[:16]
    baseline["hash_full"] = full
    value = sign_value(key, _signed_message(baseline))
    baseline["signature"] = {"alg": SIGNATURE_ALG, "v": SIGNATURE_VERSION,
                             "key_id": key_id(key), "value": value}
    baseline["signed_by_key_id"] = key_id(key)
    return baseline["signature"]


def signature_state(data: dict, key: bytes | None) -> str:
    """Return valid | unsigned | unverifiable | tampered.

    ``unverifiable`` means the baseline is signed but no external key is
    available; callers must not treat that as a pass when signatures are
    required.
    """
    baseline = data.get("baseline") or {}
    signature = baseline.get("signature") or {}
    if not signature:
        return "unsigned"
    if not key:
        return "unverifiable"
    if signature.get("alg") != SIGNATURE_ALG:
        return "tampered"
    if signature.get("key_id") != key_id(key):
        return "tampered"
    if signature.get("v") == SIGNATURE_VERSION:
        if baseline.get("hash_full") != compute_hash_full(data):
            return "tampered"
        message = _signed_message(baseline)
    else:
        message = str(baseline.get("hash") or "")
    want = sign_value(key, message)
    if not hmac.compare_digest(str(signature.get("value") or ""), want):
        return "tampered"
    return "valid"


def store_path(change: Path | str) -> Path:
    return Path(change) / STORE_REL


def empty(change: Path | str) -> dict:
    return {
        "version": 1,
        "change_id": Path(change).name,
        "hash_algo": HASH_ALGO,
        "state": "exploring",
        "updated_at": _now(),
        "questions": [],
        "assumptions": [],
        "requirements": [],
        "adversarial": [],
        "reviews": [],
        "project_context": None,
        "budget": 10,
        "paused": False,
        "baseline": None,
        "history": [],
    }


def load(change: Path | str) -> dict:
    path = store_path(change)
    if not path.is_file():
        return empty(change)
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("requirements store has unsupported shape")
    data.setdefault("reviews", [])
    return data


def _baseline_drifted(data: dict) -> bool:
    baseline = data.get("baseline") or {}
    if baseline.get("hash") != compute_hash(data):
        return True
    if baseline.get("hash_full") and baseline["hash_full"] != compute_hash_full(data):
        return True
    return False


def save(change: Path | str, data: dict) -> None:
    baseline = data.get("baseline")
    if baseline and baseline.get("status") == "confirmed" and _baseline_drifted(data):
        baseline["status"] = "invalidated"
        baseline["invalidated_at"] = _now()
        baseline["invalidate_reason"] = "store changed after confirmation"
        data["state"] = "invalidated"
        data.setdefault("history", []).append(
            {"at": _now(), "event": "baseline_auto_invalidated"})
    path = store_path(change)
    path.parent.mkdir(parents=True, exist_ok=True)
    data["updated_at"] = _now()
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".req-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2, sort_keys=True)
            fh.write("\n")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def add_question(data: dict, *, text: str, klass: str, evidence: str = "",
                 answer: str = "", source: str = "", question_id: str = "") -> dict:
    if klass not in QUESTION_CLASSES:
        raise ValueError(f"question class must be one of {QUESTION_CLASSES}")
    if klass == "A" and not evidence:
        raise ValueError("A-class questions need engineering evidence before asking a human")
    if klass == "B" and not answer:
        raise ValueError("B-class is expert-decided; record the decision as answer")
    budget = int(data.get("budget") or 0)
    if budget and len(data["questions"]) >= budget:
        raise ValueError(f"question budget exceeded ({budget})")
    key = _norm(text)
    for q in data["questions"]:
        if q.get("key") == key:
            return q
    qid = question_id or f"Q{len(data['questions']) + 1}"
    row = {"id": qid, "key": key, "text": text, "class": klass,
           "evidence": evidence, "answer": answer, "source": source,
           "status": "answered" if answer else "open", "at": _now()}
    data["questions"].append(row)
    return row


def answer_question(data: dict, qid: str, answer: str, source: str = "user_answer") -> dict:
    if source not in SOURCES:
        raise ValueError(f"unknown source {source!r}")
    for q in data["questions"]:
        if q["id"] == qid:
            if not answer.strip():
                raise ValueError("answer must be non-empty")
            q["answer"] = answer
            q["source"] = source
            q["status"] = "answered"
            return q
    raise KeyError(qid)


def add_assumption(data: dict, *, statement: str, source: str = "agent_inference",
                   verification: str = "", risk: str = "medium", aid: str = "") -> dict:
    if source not in SOURCES:
        raise ValueError(f"unknown source {source!r}")
    if source == "agent_inference" and not verification:
        raise ValueError("agent inference needs a verification path")
    if aid and any(a.get("id") == aid for a in data["assumptions"]):
        raise ValueError(f"duplicate assumption id {aid!r}")
    row = {"id": aid or f"A{len(data['assumptions']) + 1}", "statement": statement,
           "source": source, "verification": verification, "risk": risk,
           "status": "open", "at": _now()}
    data["assumptions"].append(row)
    return row


def add_requirement(data: dict, *, statement: str, source: str, evidence: str = "",
                    acceptance: str = "", priority: str = "P0", rid: str = "",
                    kind: str = "goal") -> dict:
    if source not in SOURCES:
        raise ValueError(f"unknown source {source!r}")
    if kind not in ("goal", "solution", "constraint", "fact"):
        raise ValueError(f"unknown requirement kind {kind!r}")
    if source == "agent_inference" and not evidence:
        raise ValueError("agent inference requirements need evidence or an assumption id")
    row_id = rid or f"REQ-{len(data['requirements']) + 1}"
    if any(r.get("id") == row_id for r in data["requirements"]):
        raise ValueError(f"duplicate requirement id {row_id!r}")
    row = {"id": row_id, "statement": statement,
           "kind": kind, "source": source, "evidence": evidence, "acceptance": acceptance,
           "priority": priority, "status": "open", "at": _now()}
    data["requirements"].append(row)
    return row


def add_review(data: dict, *, role: str, independent: bool, scope: str = "",
               method: str = "independent-review", evidence: str = "",
               review_id: str = "") -> dict:
    """Record an adversarial review *session* (the container for findings)."""
    if independent and not role.strip():
        raise ValueError("an independent review needs a role")
    if not role.strip():
        raise ValueError("review needs a role")
    rid = review_id or f"RV{len(data['reviews']) + 1}"
    for row in data["reviews"]:
        if row.get("id") == rid:
            return row
    row = {"id": rid, "role": role, "independent": bool(independent),
           "scope": scope, "method": method, "evidence": evidence, "at": _now()}
    data["reviews"].append(row)
    return row


def add_adversarial(data: dict, *, text: str, blocking: bool = True,
                    fid: str = "", role: str = "", independent: bool = False,
                    severity: str = "medium", evidence: str = "",
                    review_id: str = "", closed_by: str = "") -> dict:
    if severity not in SEVERITIES:
        raise ValueError(f"severity must be one of {SEVERITIES}")
    if independent and not role.strip():
        raise ValueError("independent findings need a role")
    if review_id and not any(r.get("id") == review_id for r in data.get("reviews", [])):
        raise ValueError(f"unknown review id {review_id!r}")
    row_id = fid or f"F{len(data['adversarial']) + 1}"
    if any(f.get("id") == row_id for f in data["adversarial"]):
        raise ValueError(f"duplicate finding id {row_id!r}")
    row = {"id": row_id, "text": text,
           "role": role, "independent": bool(independent),
           "severity": severity, "evidence": evidence, "review_id": review_id,
           "blocking": bool(blocking), "status": "open", "at": _now()}
    if closed_by:
        row["closed_by"] = closed_by
    data["adversarial"].append(row)
    return row


def import_findings(data: dict, findings: list[dict]) -> dict:
    """Import a batch of findings so they are covered by the baseline hash.

    Every imported finding lands in ``data['adversarial']``; the baseline hash
    (``semantic-v2``) covers that list in full. Idempotent by normalized text.
    Safety rules: ``blocking`` defaults to True; a blocking finding may only be
    imported as closed when it names an attributed closer; re-importing a
    stronger variant upgrades the stored row instead of dropping it.
    """
    if not isinstance(findings, list):
        raise ValueError("findings must be a list")
    imported, duplicates, upgraded = [], [], []
    for raw in findings:
        if not isinstance(raw, dict):
            raise ValueError("each finding must be an object")
        text = str(raw.get("text") or raw.get("finding") or "").strip()
        if not text:
            raise ValueError("finding needs non-empty text")
        blocking = bool(raw.get("blocking", True))
        severity = str(raw.get("severity") or "medium")
        role = str(raw.get("role") or "")
        review_id = str(raw.get("review_id") or "")
        key = _norm(text)
        existing = next((f for f in data["adversarial"] if _norm(f.get("text", "")) == key),
                        None)
        if existing is not None:
            changed = False
            if blocking and not existing.get("blocking"):
                existing["blocking"] = True
                changed = True
            if SEV_RANK.get(severity, -1) > SEV_RANK.get(existing.get("severity", "low"), -1):
                existing["severity"] = severity
                changed = True
            if role and not existing.get("role"):
                existing["role"] = role
                changed = True
            if review_id and not existing.get("review_id"):
                existing["review_id"] = review_id
                changed = True
            (upgraded if changed else duplicates).append(
                {"id": existing["id"], "text": text})
            continue
        row = add_adversarial(
            data, text=text, blocking=blocking,
            fid=str(raw.get("id") or ""), role=role,
            independent=bool(raw.get("independent", False)),
            severity=severity, evidence=str(raw.get("evidence") or ""),
            review_id=review_id, closed_by=str(raw.get("closed_by") or ""))
        resolution = str(raw.get("resolution") or "").strip()
        if raw.get("status") == "closed" or resolution:
            if row["blocking"] and not str(raw.get("closed_by") or raw.get("reviewer") or "").strip():
                raise ValueError(
                    f"blocking finding {row['id']} cannot be imported closed "
                    "without closed_by/reviewer attribution")
            close_adversarial(data, row["id"], resolution or "imported as closed",
                              closed_by=str(raw.get("closed_by") or raw.get("reviewer") or ""))
        imported.append(row)
    data.setdefault("history", []).append(
        {"at": _now(), "event": "findings_imported", "count": len(imported),
         "duplicates": len(duplicates), "upgraded": len(upgraded)})
    return {"imported": imported, "duplicates": duplicates, "upgraded": upgraded,
            "summary": findings_summary(data)}


def close_adversarial(data: dict, fid: str, resolution: str,
                      closed_by: str = "") -> dict:
    if not resolution.strip():
        raise ValueError("resolution must be non-empty")
    for row in data["adversarial"]:
        if row["id"] == fid:
            if row.get("blocking") and not (closed_by or row.get("closed_by")):
                raise ValueError(
                    f"blocking finding {fid} needs a closed_by attribution")
            row["status"] = "closed"
            row["resolution"] = resolution
            if closed_by:
                row["closed_by"] = closed_by
            return row
    raise KeyError(fid)


def findings_digest(data: dict) -> str:
    return hashlib.sha256(_canon(data.get("adversarial", [])).encode()).hexdigest()[:16]


def findings_summary(data: dict) -> dict:
    rows = data.get("adversarial", [])
    return {
        "total": len(rows),
        "closed": sum(1 for f in rows if f.get("status") == "closed"),
        "open": sum(1 for f in rows if f.get("status") != "closed"),
        "blocking_open": len(blocking_findings(data)),
        "independent": sum(1 for f in rows if f.get("independent")),
        "reviews": len(data.get("reviews", [])),
        "independent_reviews": sum(1 for r in data.get("reviews", [])
                                   if r.get("independent")),
        "digest": findings_digest(data),
    }


def blocking_questions(data: dict) -> list[dict]:
    return [q for q in data["questions"]
            if q["class"] in ("A", "C", "D") and q["status"] != "answered"]


def blocking_findings(data: dict) -> list[dict]:
    return [f for f in data["adversarial"] if f["blocking"] and f["status"] != "closed"]


def _independent_review_problems(data: dict) -> list[str]:
    problems = []
    reviews = {r.get("id"): r for r in data.get("reviews", [])}
    if not any(r.get("independent") for r in reviews.values()):
        problems.append("no independent adversarial review recorded")
    if not data.get("adversarial"):
        problems.append("no adversarial findings recorded in the store")
    for finding in data.get("adversarial", []):
        fid = finding.get("id")
        if not finding.get("role"):
            problems.append(f"finding {fid} has no role provenance")
        review_id = finding.get("review_id")
        if not review_id:
            problems.append(f"finding {fid} is not linked to a review")
            continue
        review = reviews.get(review_id)
        if review is None:
            problems.append(f"finding {fid} references unknown review {review_id!r}")
        elif not review.get("independent"):
            problems.append(f"finding {fid} references non-independent review {review_id}")
        elif finding.get("role") != review.get("role"):
            problems.append(f"finding {fid} role {finding.get('role')!r} "
                            f"!= review {review_id} role {review.get('role')!r}")
    return problems


def set_project_context(data: dict, payload: dict) -> dict:
    if not payload.get("fingerprint"):
        raise ValueError("project context needs a fingerprint")
    data["project_context"] = payload
    return payload


def build_baseline(data: dict, *, decision_id: str, confirmed_by: str,
                   hmac_key: bytes | None = None,
                   require_independent_review: bool = False,
                   algo: str = HASH_ALGO) -> dict:
    if not decision_id.strip() or not confirmed_by.strip():
        raise ValueError("baseline needs a real decision id and confirmer")
    if blocking_questions(data) or blocking_findings(data):
        raise ValueError("blocking questions/findings must be closed before baseline")
    if not data["requirements"]:
        raise ValueError("baseline needs at least one requirement")
    if not any(r.get("kind", "goal") == "goal" for r in data["requirements"]):
        raise ValueError("baseline needs at least one business goal requirement")
    if require_independent_review:
        problems = _independent_review_problems(data)
        if problems:
            raise ValueError("；".join(problems))
    version = 1 if not data["baseline"] else int(data["baseline"].get("version", 0)) + 1
    full = compute_hash_full(data, algo)
    payload = {
        "version": version,
        "change_id": data["change_id"],
        "hash": full[:16],
        "hash_full": full,
        "hash_algo": algo,
        "requirements": [r["id"] for r in data["requirements"]],
        "finding_ids": [f["id"] for f in data["adversarial"]],
        "review_ids": [r["id"] for r in data.get("reviews", [])],
        "findings_digest": findings_digest(data),
        "decision_id": decision_id,
        "confirmed_by": confirmed_by,
        "confirmed_at": _now(),
        "status": "confirmed",
    }
    data["baseline"] = payload
    if hmac_key:
        sign_baseline(data, hmac_key)
    data["state"] = "confirmed"
    data["history"].append({"at": _now(), "event": "baseline_confirmed",
                            "version": version, "decision_id": decision_id,
                            "signed": bool(hmac_key)})
    return payload


def verify(data: dict, *, hmac_key: bytes | None = None,
           require_signature: bool = False,
           require_independent_review: bool = False) -> list[str]:
    problems = []
    baseline = data.get("baseline")
    if not baseline:
        return ["no confirmed requirement baseline"]
    if baseline.get("status") != "confirmed":
        problems.append(f"baseline status={baseline.get('status')!r}")
    if _baseline_drifted(data):
        problems.append("baseline hash drifted (store changed after confirmation)")
    if blocking_questions(data):
        problems.append(f"{len(blocking_questions(data))} blocking question(s) open")
    if blocking_findings(data):
        problems.append(f"{len(blocking_findings(data))} blocking adversarial finding(s) open")
    state = signature_state(data, hmac_key)
    if state == "unverifiable":
        problems.append("baseline is signed but no external key is configured")
    elif state == "tampered":
        problems.append("baseline signature does not match (tampered)")
    elif state == "unsigned" and require_signature:
        problems.append("baseline is unsigned; an external HMAC key is required")
    if require_independent_review:
        problems.extend(_independent_review_problems(data))
    if data.get("state") in ("invalidated", "cancelled"):
        problems.append(f"state={data.get('state')}")
    return problems


def pause(data: dict, reason: str = "user paused") -> None:
    data["paused"] = True
    data["paused_reason"] = reason
    data["history"].append({"at": _now(), "event": "interview_paused", "reason": reason})


def resume(data: dict) -> None:
    data["paused"] = False
    data["history"].append({"at": _now(), "event": "interview_resumed"})


def invalidate(data: dict, reason: str) -> None:
    if not reason.strip():
        raise ValueError("reason required")
    if data.get("baseline"):
        data["baseline"]["status"] = "invalidated"
        data["baseline"]["invalidated_at"] = _now()
        data["baseline"]["invalidate_reason"] = reason
    data["state"] = "invalidated"
    data["history"].append({"at": _now(), "event": "baseline_invalidated", "reason": reason})


def change_impact(old: dict, new: dict) -> dict:
    old_reqs = {r["id"]: r.get("statement") for r in old.get("requirements", [])}
    new_reqs = {r["id"]: r.get("statement") for r in new.get("requirements", [])}
    changed = sorted(i for i in set(old_reqs) & set(new_reqs) if old_reqs[i] != new_reqs[i])
    removed = sorted(set(old_reqs) - set(new_reqs))
    added = sorted(set(new_reqs) - set(old_reqs))
    return {"changed": changed, "removed": removed, "added": added,
            "old_version": (old.get("baseline") or {}).get("version"),
            "new_version": (new.get("baseline") or {}).get("version"),
            "invalidate": bool(changed or removed)}


def write_evidence_copy(change: Path | str, data: dict) -> Path:
    path = Path(change) / "evidence" / "requirement-baseline.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"baseline": data.get("baseline"),
               "requirements": data["requirements"],
               "assumptions": data["assumptions"],
               "questions": data["questions"],
               "adversarial": data["adversarial"],
               "reviews": data.get("reviews", []),
               "findings_summary": findings_summary(data)}
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path
