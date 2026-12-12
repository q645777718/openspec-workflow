#!/usr/bin/env python3
"""Unified human-decision CLI.

This is the host-neutral entry point.  Host agents (ZCode, Cursor, Claude Code,
Codex, Cline, ...) present the envelope with their native mechanism and then
record the real user's answer here.  The workflow gate reads the same store.

Exit codes: 0 ok / approved; 1 rejected/invalid; 2 pending / blocked / not
evaluated (never treat as success).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import uuid
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

from wf import errors as ERR  # noqa: E402
from wf.decision import (  # noqa: E402
    DecisionBroker, DecisionGate, DecisionPolicy, DecisionStore, HostAdapterRegistry,
    default_registry, load_config, open_policy, open_store, probe, resume_plan,
    store_root, write_config,
)
from wf.decision import handoff as HANDOFF  # noqa: E402
from wf.decision.model import (  # noqa: E402
    DecisionRequest, TrustLevel, UNRESOLVED_STATUSES, new_id, now_iso, sha256_canon,
)
from wf.decision.resume import ResumePlanner  # noqa: E402
from wf.decision.store import _atomic_write  # noqa: E402

SOURCE_TO_TRUST = {
    "native-tool": TrustLevel.HOST_NATIVE.value,
    "host-bridge": TrustLevel.HOST_NATIVE.value,
    "host-mediated": TrustLevel.HOST_MEDIATED.value,
    "terminal": TrustLevel.TERMINAL.value,
    "agent-mediated": TrustLevel.AGENT.value,
}


def emit(payload, as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2, default=str))
    else:
        print(payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False, indent=2))


def _ctx(values) -> dict:
    out = {}
    for item in values or []:
        if "=" in item:
            key, value = item.split("=", 1)
            low = value.strip().lower()
            out[key.strip()] = low in ("1", "true", "yes", "y")
        else:
            out[item.strip()] = True
    return out


def _options(values) -> list[dict]:
    out = []
    for item in values or []:
        if item.startswith("{"):
            out.append(json.loads(item))
            continue
        parts = item.split(":", 2)
        row = {"option_id": parts[0], "label": parts[1] if len(parts) > 1 else parts[0]}
        if len(parts) > 2:
            row["description"] = parts[2]
        out.append(row)
    return out


def _broker(args, change: Path):
    config = load_config(change)
    store = open_store(change, config)
    policy = open_policy(config)
    registry = default_registry()
    host = getattr(args, "host", None) or probe().host
    adapter = registry.route(host)
    broker = DecisionBroker(store, policy, adapter,
                            run_id=getattr(args, "run_id", None) or f"run-{uuid.uuid4().hex[:12]}",
                            change_id=change.name, host=host)
    return broker, config, store, policy, registry


# --------------------------------------------------------------------- commands
def cmd_probe(args) -> int:
    registry = default_registry()
    detected = probe().to_dict()
    payload = {"detected": detected, "adapters": registry.matrix()}
    emit(payload, args.json)
    return 0


def cmd_matrix(args) -> int:
    policy = DecisionPolicy()
    emit({"types": policy.describe(),
          "phase_requirements": policy.phase_requirements,
          "trust": policy.trust}, args.json)
    return 0


def cmd_init(args) -> int:
    change = Path(args.change_dir).absolute()
    if not change.is_dir():
        print(f"change dir not found: {change}", file=sys.stderr)
        return 1
    applicable: dict[str, list[str]] = {}
    for item in args.applicable or []:
        phase, _, name = item.partition(":")
        if not name:
            phase, name = "3", phase
        applicable.setdefault(phase, []).append(name)
    config = write_config(change, enabled=not args.disable,
                          phase_requirements_mode=("all" if args.all_phase else "declared"),
                          applicable_types=applicable, host=args.host)
    store = open_store(change, config)
    payload = {"status": "OK", "config": config, "store": store.summary()}
    emit(payload, args.json)
    return 0


def cmd_request(args) -> int:
    change = Path(args.change_dir).absolute()
    broker, config, store, policy, _ = _broker(args, change)
    presentation = {}
    if getattr(args, "save_for_approval", False):
        presentation["saved_for_approval"] = True
    if getattr(args, "record_kind", None):
        presentation["record_kind"] = args.record_kind
    if getattr(args, "accepted_scope_json", None):
        presentation["accepted_scope"] = json.loads(args.accepted_scope_json)
    if getattr(args, "boundary_json", None):
        presentation["boundary"] = json.loads(args.boundary_json)
    spec = {
        "decision_type": args.type,
        "phase": args.phase,
        "task_id": args.task or "",
        "expert_role": args.expert or "",
        "title": args.title or "",
        "question": args.question,
        "options": _options(args.option),
        "recommended_option": args.recommended or "",
        "recommendation_reason": args.reason or "",
        "tradeoffs": args.tradeoff or [],
        "risks": args.risk or [],
        "evidence_refs": args.evidence or [],
        "affected_tasks": args.affected_task or [],
        "blocks_phases": [str(x) for x in (args.blocks_phase or [])],
        "input_hash": args.input_hash or "",
        "gate_hash": args.gate_hash or "",
        "depends_on": args.depends_on or [],
        "expires_in_seconds": args.expires,
        "presentation": presentation,
    }
    try:
        result = broker.submit(spec, context=_ctx(args.context))
    except ERR.Rejected as exc:
        emit({"status": "REJECTED", "error": str(exc)}, args.json)
        return 1
    # Attach presentation flags onto the stored record when submit created/deduped.
    dec_id = (result.get("record") or {}).get("decision_id") or result.get("decision_id")
    if dec_id and presentation:
        record = store.load(dec_id)
        if record is not None:
            record.presentation = {**(record.presentation or {}), **presentation}
            store.save(record, event="decision-presentation")
            result["record"] = record.to_dict()
    emit(result, args.json)
    return 0 if result["status"] in ("AUTO", "PRESENTED", "DEDUPED",
                                     "DEDUPED_APPROVED") else 2


def _verify_identity(args, change: Path, attestation: dict) -> tuple[bool, str]:
    """Only a token verified by hmac/command can set identity_verified."""
    if not (args.identity_token or args.identity_verifier):
        if args.identity_verified:
            return False, ("--identity-verified requires --identity-token and "
                           "--identity-verifier (self-asserted identity is rejected)")
        return False, ""
    if not (args.identity_token and args.identity_verifier):
        return False, "identity verification requires both token and verifier"
    runner_dir = SCRIPTS.parent / "eval" / "intent" / "runner"
    if str(runner_dir) not in sys.path:
        sys.path.insert(0, str(runner_dir))
    import identity_verifier as IV  # noqa: PLC0415
    subject = f"{args.decision}|{args.challenge or ''}|{args.action}|{args.responder}"
    result = IV.verify(args.identity_verifier, args.identity_token, subject,
                       "decision", args.action, args.responder,
                       str(change / ".decisions" / "nonces"),
                       args.identity_cmd or "")
    if not result.get("verified"):
        return False, "identity verification failed: " + "; ".join(
            result.get("problems") or ["unknown"])
    attestation["identity"] = result.get("identity") or {}
    return True, ""


def cmd_respond(args) -> int:
    change = Path(args.change_dir).absolute()
    broker, config, store, policy, _ = _broker(args, change)
    if args.source in ("native-tool", "host-bridge", "host-mediated") and not args.host_session:
        emit({"status": "REJECTED",
              "error": "host-sourced response requires --host-session"}, args.json)
        return 1
    if args.source == "terminal" and not sys.stdin.isatty():
        emit({"status": "REJECTED",
              "error": "terminal source requires an interactive TTY; "
                       "non-interactive callers must use a host bridge"}, args.json)
        return 1
    trust = SOURCE_TO_TRUST[args.source]
    capability = probe().level
    attestation = {
        "trust": trust,
        "channel": args.source,
        "adapter": args.adapter or probe().host,
        "host_session": args.host_session or "",
        "capability": capability,
        "degraded": bool(trust != TrustLevel.HOST_NATIVE.value
                         and capability in ("H0", "H1")),
        "local_user": os.environ.get("USER") or os.environ.get("USERNAME") or "",
    }
    identity_verified, identity_error = _verify_identity(args, change, attestation)
    if identity_error:
        emit({"status": "REJECTED", "error": identity_error}, args.json)
        return 1
    try:
        result = broker.respond(
            args.decision, action=args.action, responder=args.responder,
            source=args.source, option_id=args.option or "", comment=args.comment or "",
            reason=args.reason or "", challenge=args.challenge or "",
            identity_verified=identity_verified, attestation=attestation)
    except ERR.Rejected as exc:
        emit({"status": "REJECTED", "error": str(exc)}, args.json)
        return 1
    emit(result, args.json)
    return 0 if result["status"] in ("APPROVED", "IDEMPOTENT") else (
        2 if result["status"] == "COMMENTED" else 1)


def cmd_status(args) -> int:
    change = Path(args.change_dir).absolute()
    gate = DecisionGate(change)
    verdict = gate.evaluate(phase=args.phase, task_id=args.task)
    payload = {
        "change_id": change.name,
        "gate": verdict.to_dict(),
        "summary": gate.summary(),
        "pending": [r.to_dict() for r in gate.store.find(change_id=change.name)
                    if r.is_unresolved()],
    }
    emit(payload, args.json)
    if not verdict.ok:
        return 2
    return 0


def cmd_present(args) -> int:
    """Return the exact host-popup payload for unresolved decisions.

    A script cannot call a host tool (AskUserQuestion); it can only make the
    next action unambiguous. Exit 2 means: a real user response is required
    before any downstream step.
    """
    change = Path(args.change_dir).absolute()
    config = load_config(change)
    if not config or not config.get("enabled", True):
        init_cmd = (f"python3 {SCRIPTS / 'decision_ctl.py'} init --change-dir {change} "
                    f"--host {probe().host} --all-phase")
        emit({"change_id": change.name, "status": "NEEDS_INIT", "mode": "unconfigured",
              "init_command": init_cmd,
              "next_action": "run init_command, then decision_ctl request/present; "
                             "do not advance the phase"}, args.json)
        return 2
    store = open_store(change, config)
    rows = []
    for record in store.list():
        if record.status not in UNRESOLVED_STATUSES:
            continue
        if args.decision and record.decision_id != args.decision:
            continue
        presentation = record.presentation or {}
        challenge = presentation.get("challenge") or ""
        options = [{"option_id": o.option_id, "label": o.label,
                    "description": o.description, "is_recommended": o.is_recommended}
                   for o in record.options]
        rows.append({
            "decision_id": record.decision_id,
            "decision_type": record.decision_type,
            "decision_level": record.decision_level,
            "title": record.title,
            "question": record.question,
            "why_human": record.why_human,
            "recommended_option": record.recommended_option,
            "options": options,
            "input_hash": record.input_hash,
            "gate_hash": record.gate_hash,
            "run_id": record.run_id,
            "host": presentation.get("host") or record.host,
            "adapter": presentation.get("adapter") or record.adapter,
            "challenge": challenge,
            "host_session": "<host-session>",
            "respond_command": (
                f"python3 {SCRIPTS / 'decision_ctl.py'} respond --change-dir {change} "
                f"--decision {record.decision_id} --action accept --option '<option>' "
                f"--responder '<human-id>' --source native-tool --adapter "
                f"{presentation.get('adapter') or record.adapter or '<adapter>'} "
                f"--challenge {challenge or '<challenge>'} "
                f"--host-session <host-session> --run-id {record.run_id}"
            ),
        })
    status = "NEEDS_DECISION" if rows else "READY"
    if getattr(args, "format", "json") == "zcode":
        # Exact AskUserQuestion arguments. The host model must call the tool;
        # a Python process cannot. Fail closed rather than silently dropping
        # options when the host tool cannot represent the decision.
        if len(rows) > 4:
            emit({"change_id": change.name, "status": "UNSUPPORTED",
                  "reason": "AskUserQuestion supports at most 4 questions; "
                            "split or merge the pending decisions",
                  "pending": rows}, True)
            return 2
        for row in rows:
            if not (2 <= len(row["options"]) <= 4):
                emit({"change_id": change.name, "status": "UNSUPPORTED",
                      "reason": "AskUserQuestion supports 2-4 options per question",
                      "decision_id": row["decision_id"],
                      "option_count": len(row["options"])}, True)
                return 2
        questions = [{
            "question": row["question"],
            "header": (row["title"] or row["decision_id"])[:12],
            "multiSelect": False,
            "options": [{"label": o["label"],
                         "description": o["description"] or o["label"]}
                        for o in row["options"]],
        } for row in rows]
        emit({"change_id": change.name, "status": status, "mode": "enforced",
              "tool": "AskUserQuestion",
              "tool_args": {"questions": questions},
              "decision_ids": [r["decision_id"] for r in rows],
              "challenges": [r["challenge"] for r in rows],
              "respond_commands": [r["respond_command"] for r in rows],
              "pending": rows,
              "next_action": ("call AskUserQuestion with tool_args; for each answer "
                              "run the matching respond_command with --source native-tool "
                              "--adapter zcode and the current host-session; do not advance "
                              "until APPROVED" if rows else "no unresolved decisions")}, True)
        return 2 if rows else 0
    emit({"change_id": change.name, "status": status, "mode": "enforced",
          "pending": rows,
          "next_action": ("present each row with the host's native popup "
                          "(AskUserQuestion), then run its respond_command; "
                          "do not advance the phase until APPROVED"
                          if rows else "no unresolved decisions")}, args.json)
    return 2 if rows else 0


def cmd_list(args) -> int:
    change = Path(args.change_dir).absolute()
    store = open_store(change, load_config(change))
    rows = [r.to_dict() for r in store.find(change_id=change.name)]
    if args.status:
        rows = [r for r in rows if r["status"] == args.status]
    emit({"change_id": change.name, "control": "workpad", "decisions": rows}, args.json)
    return 0


def cmd_verify(args) -> int:
    change = Path(args.change_dir).absolute()
    store = open_store(change, load_config(change))
    ok, problems = store.verify()
    emit({"verified": ok, "problems": problems, "store": store.summary()}, args.json)
    return 0 if ok else 1


def cmd_expire(args) -> int:
    change = Path(args.change_dir).absolute()
    broker, _, _, _, _ = _broker(args, change)
    expired = broker.expire_due()
    emit({"status": "OK", "expired": expired}, args.json)
    return 0


def cmd_invalidate(args) -> int:
    change = Path(args.change_dir).absolute()
    broker, _, _, _, _ = _broker(args, change)
    try:
        record = broker.invalidate(args.decision, args.reason or "manual invalidation")
    except ERR.Rejected as exc:
        emit({"status": "REJECTED", "error": str(exc)}, args.json)
        return 1
    emit({"status": record["status"], "decision": record}, args.json)
    return 0


def cmd_cancel(args) -> int:
    change = Path(args.change_dir).absolute()
    broker, _, _, _, _ = _broker(args, change)
    try:
        record = broker.cancel(args.decision, args.reason or "cancelled")
    except ERR.Rejected as exc:
        emit({"status": "REJECTED", "error": str(exc)}, args.json)
        return 1
    emit({"status": record["status"], "decision": record}, args.json)
    return 0


def cmd_merge(args) -> int:
    change = Path(args.change_dir).absolute()
    broker, _, _, _, _ = _broker(args, change)
    try:
        record = broker.merge(args.parent, args.child)
    except ERR.Rejected as exc:
        emit({"status": "REJECTED", "error": str(exc)}, args.json)
        return 1
    emit({"status": "MERGED", "parent": record}, args.json)
    return 0


def cmd_resume_check(args) -> int:
    change = Path(args.change_dir).absolute()
    planner = ResumePlanner(change, current_host=args.host)
    plan = planner.plan()
    payload = {"plan": plan}
    if args.restore:
        payload["restore"] = planner.restore(args.host)
    emit(payload, args.json)
    return 0 if plan["can_resume"] else 2


def cmd_next_step(args) -> int:
    """Public dispatch next-step (host/model agnostic)."""
    from wf.decision import dispatch as D
    change = Path(args.change_dir).absolute()
    gate = DecisionGate(change)
    records = list(gate.store.find(change_id=change.name))
    unanswered = D.unanswered_clarifications(records)
    pending = D.pick_blocking_clarification(
        unanswered,
        phase=str(getattr(args, "phase", None) or ""),
        task_id=str(getattr(args, "task", None) or ""),
    )
    result = D.next_action(
        repo_answerable=bool(args.repo_answerable),
        needs_user_choice=bool(args.needs_user_choice),
        acceptance_affecting=bool(args.acceptance_affecting),
        approval_required_first=bool(args.approval_required_first),
        info_sufficient=bool(args.info_sufficient),
        pending_approval_cleared=bool(args.pending_approval_cleared),
        unanswered_clarification=pending,
    )
    result["effective_decisions"] = D.latest_effective_decisions(records)
    result["unanswered"] = unanswered
    result["blocking_clarification"] = pending
    emit(result, args.json)
    return 0


def cmd_revise(args) -> int:
    """User changed a prior answer: invalidate old, submit superseding question."""
    change = Path(args.change_dir).absolute()
    broker, config, store, policy, _ = _broker(args, change)
    spec = {
        "decision_type": args.type,
        "phase": args.phase,
        "task_id": args.task or "",
        "expert_role": args.expert or "",
        "title": args.title or "",
        "question": args.question,
        "options": _options(args.option),
        "recommended_option": args.recommended or "",
        "recommendation_reason": args.reason or "",
        "input_hash": args.input_hash or "",
        "gate_hash": args.gate_hash or "",
    }
    try:
        result = broker.revise_answer(
            args.decision, spec, context=_ctx(args.context),
            reason=args.revise_reason or "user revised answer")
    except ERR.Rejected as exc:
        emit({"status": "REJECTED", "error": str(exc)}, args.json)
        return 1
    emit(result, args.json)
    return 0


def cmd_handoff(args) -> int:
    change = Path(args.change_dir).absolute()
    rows = HANDOFF.collect(change, phase=args.phase, task_id=args.task)
    emit({"decisions": rows, "text": HANDOFF.as_text(rows)}, args.json)
    return 0


def cmd_selfcheck(args) -> int:
    """Recompute policy + store + adapters and report NOT_EVALUATED honestly."""
    change = Path(args.change_dir).absolute()
    gate = DecisionGate(change)
    store = gate.store
    ok, problems = store.verify()
    matrix = DecisionPolicy()
    payload = {
        "store_verified": ok,
        "problems": problems,
        "mode": gate.mode,
        "policy_types": len(matrix.types),
        "phase_requirements": matrix.phase_requirements,
        "capability": probe().to_dict(),
        "adapters": default_registry().hosts(),
    }
    emit(payload, args.json)
    return 0 if ok else 1


def cmd_resign(args) -> int:
    """Sign an existing unsigned decision store without re-approving decisions."""
    change = Path(args.change_dir).absolute()
    key_path = Path(args.key_file)
    if not key_path.is_file():
        emit({"status": "REJECTED", "error": f"key file missing: {key_path}"}, args.json)
        return 1
    key = key_path.read_bytes()
    store = DecisionStore(store_root(change), hmac_key=key, require_signature=True)
    rows, problems = [], []
    for path in sorted(store.records_dir.glob("dec-*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        request = DecisionRequest.from_dict(raw)
        want = sha256_canon(request.payload())
        if request.record_sha256 != want:
            problems.append(f"{request.decision_id}: record_sha256 mismatch")
            continue
        before = request.record_sha256
        expected = (request.presentation or {}).get("challenge")
        backfilled = 0
        for response in request.responses:
            recorded = str(response.get("challenge") or "")
            if expected and not recorded:
                response["challenge"] = expected
                backfilled += 1
            elif expected and recorded != expected:
                problems.append(f"{request.decision_id}: response challenge mismatch")
        after = sha256_canon(request.payload())
        signature = store._sign(request.payload())
        if not args.dry_run:
            request.record_sha256 = after
            request.signature = signature
            _atomic_write(path, request.to_dict())
            store.event("decision-resigned", {
                "decision_id": request.decision_id,
                "before_sha256": before,
                "after_sha256": after,
                "challenges_backfilled": backfilled,
                "key_id": store.key_id(),
            })
        rows.append({
            "decision_id": request.decision_id,
            "before_sha256": before,
            "after_sha256": after,
            "challenges_backfilled": backfilled,
            "signed": bool(signature),
        })
    if not rows:
        problems.append(
            "no decision records found in store; nothing to resign "
            "(refusing to create a phantom store.json)")
    if args.dry_run:
        ok = not problems
    elif problems:
        # fail-closed：有问题时不写 store.json，避免"已签名"假象
        ok = False
    else:
        meta = json.loads(store.meta_path.read_text(encoding="utf-8"))
        meta["signed"] = True
        meta["key_id"] = store.key_id()
        meta["resigned_at"] = now_iso()
        _atomic_write(store.meta_path, meta)
        ok, verify_problems = store.verify()
        problems.extend(verify_problems)
    payload = {
        "status": "PASS" if ok and not problems else "FAIL",
        "dry_run": bool(args.dry_run),
        "key_id": store.key_id(),
        "records": rows,
        "problems": problems,
    }
    emit(payload, args.json)
    return 0 if ok and not problems else 1


# ----------------------------------------------------------------------- parser
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, func):
        sp = sub.add_parser(name)
        sp.set_defaults(func=func)
        return sp

    sp = add("present", cmd_present)
    sp.add_argument("--change-dir", required=True)
    sp.add_argument("--decision")
    sp.add_argument("--format", choices=["json", "zcode"], default="json",
                    help="zcode: emit exact AskUserQuestion tool_args")
    sp.add_argument("--json", action="store_true")

    sp = add("probe", cmd_probe); sp.add_argument("--host"); sp.add_argument("--json", action="store_true")
    sp = add("matrix", cmd_matrix); sp.add_argument("--json", action="store_true")
    sp = add("init", cmd_init)
    sp.add_argument("--change-dir", required=True)
    sp.add_argument("--host")
    sp.add_argument("--disable", action="store_true")
    sp.add_argument("--all-phase", action="store_true",
                    help="enforce every matrix phase requirement (verification mode)")
    sp.add_argument("--applicable", action="append",
                    help="PHASE:TYPE or TYPE (default phase 3) declared applicable")
    sp.add_argument("--json", action="store_true")

    sp = add("request", cmd_request)
    sp.add_argument("--change-dir", required=True)
    sp.add_argument("--type", required=True)
    sp.add_argument("--question", required=True)
    sp.add_argument("--title")
    sp.add_argument("--phase", default="3")
    sp.add_argument("--task", default="")
    sp.add_argument("--expert", default="")
    sp.add_argument("--option", action="append")
    sp.add_argument("--recommended")
    sp.add_argument("--reason")
    sp.add_argument("--tradeoff", action="append")
    sp.add_argument("--risk", action="append")
    sp.add_argument("--evidence", action="append")
    sp.add_argument("--affected-task", action="append")
    sp.add_argument("--blocks-phase", action="append",
                    help="Phase this clarification blocks until answered "
                         "(repeatable; e.g. --blocks-phase 1). Opt-in; "
                         "without it, Phase 0 Qs do not freeze Phase 1.")
    sp.add_argument("--input-hash", default="")
    sp.add_argument("--gate-hash", default="")
    sp.add_argument("--depends-on", action="append")
    sp.add_argument("--context", action="append")
    sp.add_argument("--expires", type=int)
    sp.add_argument("--run-id")
    sp.add_argument("--host")
    sp.add_argument("--save-for-approval", action="store_true",
                    help="mark clarification saved until plan_start_approval clears")
    sp.add_argument("--record-kind",
                    choices=["user_confirmed", "keep_status_quo", "impl_suggestion"])
    sp.add_argument("--accepted-scope-json", dest="accepted_scope_json",
                    help='JSON object for accepted_scope, e.g. {"reuse_filter":true}')
    sp.add_argument("--boundary-json", dest="boundary_json",
                    help='JSON object for boundary, e.g. {"last_accept":4,"first_reject":5}')
    sp.add_argument("--json", action="store_true")

    sp = add("respond", cmd_respond)
    sp.add_argument("--change-dir", required=True)
    sp.add_argument("--decision", required=True)
    sp.add_argument("--action", required=True,
                    choices=["accept", "choose", "reject", "research", "comment"])
    sp.add_argument("--option")
    sp.add_argument("--responder", required=True)
    sp.add_argument("--source", required=True,
                    choices=["native-tool", "host-bridge", "host-mediated", "terminal",
                             "agent-mediated"])
    sp.add_argument("--adapter")
    sp.add_argument("--host-session")
    sp.add_argument("--challenge")
    sp.add_argument("--comment")
    sp.add_argument("--reason")
    sp.add_argument("--identity-verified", action="store_true",
                    help="request identity verification; requires token+verifier")
    sp.add_argument("--identity-token")
    sp.add_argument("--identity-verifier", choices=["none", "hmac", "command", "oidc", "github"])
    sp.add_argument("--identity-cmd")
    sp.add_argument("--run-id")
    sp.add_argument("--host")
    sp.add_argument("--json", action="store_true")

    for name, func in (("status", cmd_status), ("list", cmd_list), ("verify", cmd_verify),
                       ("expire", cmd_expire), ("selfcheck", cmd_selfcheck)):
        sp = add(name, func)
        sp.add_argument("--change-dir", required=True)
        sp.add_argument("--json", action="store_true")
        if name == "status":
            sp.add_argument("--phase")
            sp.add_argument("--task")
        if name == "list":
            sp.add_argument("--status")

    sp = add("invalidate", cmd_invalidate)
    sp.add_argument("--change-dir", required=True)
    sp.add_argument("--decision", required=True)
    sp.add_argument("--reason")
    sp.add_argument("--json", action="store_true")

    sp = add("cancel", cmd_cancel)
    sp.add_argument("--change-dir", required=True)
    sp.add_argument("--decision", required=True)
    sp.add_argument("--reason")
    sp.add_argument("--json", action="store_true")

    sp = add("merge", cmd_merge)
    sp.add_argument("--change-dir", required=True)
    sp.add_argument("--parent", required=True)
    sp.add_argument("--child", action="append", required=True)
    sp.add_argument("--json", action="store_true")

    sp = add("resume-check", cmd_resume_check)
    sp.add_argument("--change-dir", required=True)
    sp.add_argument("--host")
    sp.add_argument("--restore", action="store_true")
    sp.add_argument("--json", action="store_true")

    sp = add("next-step", cmd_next_step)
    sp.add_argument("--change-dir", required=True)
    sp.add_argument("--repo-answerable", action="store_true")
    sp.add_argument("--needs-user-choice", action="store_true")
    sp.add_argument("--acceptance-affecting", action="store_true")
    sp.add_argument("--approval-required-first", action="store_true")
    sp.add_argument("--info-sufficient", action="store_true")
    sp.add_argument("--pending-approval-cleared", action="store_true")
    sp.add_argument("--phase", default="",
                    help="prefer unanswered clarifications for this phase")
    sp.add_argument("--task", default="",
                    help="only block when clarification affects this task_id")
    sp.add_argument("--json", action="store_true")

    sp = add("revise", cmd_revise)
    sp.add_argument("--change-dir", required=True)
    sp.add_argument("--decision", required=True)
    sp.add_argument("--type", required=True)
    sp.add_argument("--question", required=True)
    sp.add_argument("--title")
    sp.add_argument("--phase", default="0")
    sp.add_argument("--task", default="")
    sp.add_argument("--expert", default="")
    sp.add_argument("--option", action="append")
    sp.add_argument("--recommended")
    sp.add_argument("--reason")
    sp.add_argument("--revise-reason", default="user revised answer")
    sp.add_argument("--input-hash", default="")
    sp.add_argument("--gate-hash", default="")
    sp.add_argument("--context", action="append")
    sp.add_argument("--run-id")
    sp.add_argument("--host")
    sp.add_argument("--json", action="store_true")

    sp = add("handoff", cmd_handoff)
    sp.add_argument("--change-dir", required=True)
    sp.add_argument("--phase")
    sp.add_argument("--task")
    sp.add_argument("--json", action="store_true")

    sp = add("resign", cmd_resign)
    sp.add_argument("--change-dir", required=True)
    sp.add_argument("--key-file", required=True)
    sp.add_argument("--dry-run", action="store_true")
    sp.add_argument("--json", action="store_true")
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except ERR.Blocked as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2
    except ERR.Rejected as exc:
        print(f"REJECTED: {exc}", file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError) as exc:
        print(f"NOT_EVALUATED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
