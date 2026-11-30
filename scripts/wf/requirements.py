"""Requirement interview state machine, ledgers, baseline and change impact.

Single store per change: ``<change>/.flow/requirements.json``. The baseline is a
hash over the requirements/assumptions/questions/adversarial findings and is
bound to a real decision id. A tampered store cannot verify.
"""

from __future__ import annotations

import json
import os
import re
import tempfile
import time
from pathlib import Path

STORE_REL = Path(".flow") / "requirements.json"
STATE_REL = Path(".flow") / "requirement-state.json"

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


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _hash(payload: dict) -> str:
    import hashlib
    body = {k: v for k, v in payload.items() if k not in ("baseline", "history", "state", "updated_at")}
    return hashlib.sha256(json.dumps(body, ensure_ascii=False, sort_keys=True,
                                    separators=(",", ":")).encode()).hexdigest()[:16]


def store_path(change: Path | str) -> Path:
    return Path(change) / STORE_REL


def empty(change: Path | str) -> dict:
    return {
        "version": 1,
        "change_id": Path(change).name,
        "state": "exploring",
        "updated_at": _now(),
        "questions": [],
        "assumptions": [],
        "requirements": [],
        "adversarial": [],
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
    return data


def save(change: Path | str, data: dict) -> None:
    baseline = data.get("baseline")
    if baseline and baseline.get("status") == "confirmed" and baseline.get("hash") != _hash(data):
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
    row = {"id": rid or f"REQ-{len(data['requirements']) + 1}", "statement": statement,
           "kind": kind, "source": source, "evidence": evidence, "acceptance": acceptance,
           "priority": priority, "status": "open", "at": _now()}
    data["requirements"].append(row)
    return row


def add_adversarial(data: dict, *, text: str, blocking: bool = True,
                    fid: str = "", role: str = "", independent: bool = False) -> dict:
    row = {"id": fid or f"F{len(data['adversarial']) + 1}", "text": text,
           "role": role, "independent": bool(independent),
           "blocking": bool(blocking), "status": "open", "at": _now()}
    data["adversarial"].append(row)
    return row


def close_adversarial(data: dict, fid: str, resolution: str) -> dict:
    if not resolution.strip():
        raise ValueError("resolution must be non-empty")
    for row in data["adversarial"]:
        if row["id"] == fid:
            row["status"] = "closed"
            row["resolution"] = resolution
            return row
    raise KeyError(fid)


def blocking_questions(data: dict) -> list[dict]:
    return [q for q in data["questions"]
            if q["class"] in ("A", "C", "D") and q["status"] != "answered"]


def blocking_findings(data: dict) -> list[dict]:
    return [f for f in data["adversarial"] if f["blocking"] and f["status"] != "closed"]


def set_project_context(data: dict, payload: dict) -> dict:
    if not payload.get("fingerprint"):
        raise ValueError("project context needs a fingerprint")
    data["project_context"] = payload
    return payload


def build_baseline(data: dict, *, decision_id: str, confirmed_by: str) -> dict:
    if not decision_id.strip() or not confirmed_by.strip():
        raise ValueError("baseline needs a real decision id and confirmer")
    if blocking_questions(data) or blocking_findings(data):
        raise ValueError("blocking questions/findings must be closed before baseline")
    if not data["requirements"]:
        raise ValueError("baseline needs at least one requirement")
    if not any(r.get("kind", "goal") == "goal" for r in data["requirements"]):
        raise ValueError("baseline needs at least one business goal requirement")
    version = 1 if not data["baseline"] else int(data["baseline"].get("version", 0)) + 1
    payload = {
        "version": version,
        "change_id": data["change_id"],
        "hash": _hash(data),
        "requirements": [r["id"] for r in data["requirements"]],
        "decision_id": decision_id,
        "confirmed_by": confirmed_by,
        "confirmed_at": _now(),
        "status": "confirmed",
    }
    data["baseline"] = payload
    data["state"] = "confirmed"
    data["history"].append({"at": _now(), "event": "baseline_confirmed",
                            "version": version, "decision_id": decision_id})
    return payload


def verify(data: dict) -> list[str]:
    problems = []
    baseline = data.get("baseline")
    if not baseline:
        return ["no confirmed requirement baseline"]
    if baseline.get("status") != "confirmed":
        problems.append(f"baseline status={baseline.get('status')!r}")
    if baseline.get("hash") != _hash(data):
        problems.append("baseline hash drifted (store changed after confirmation)")
    if blocking_questions(data):
        problems.append(f"{len(blocking_questions(data))} blocking question(s) open")
    if blocking_findings(data):
        problems.append(f"{len(blocking_findings(data))} blocking adversarial finding(s) open")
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
               "adversarial": data["adversarial"]}
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path
