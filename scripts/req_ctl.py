#!/usr/bin/env python3
"""Requirement interview CLI (host-neutral).

Exit codes: 0 ok; 1 invalid/rejected; 2 pending/blocked (never success).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
from wf import requirements as R  # noqa: E402


def _load(args):
    change = Path(args.change_dir).absolute()
    return change, R.load(change)


def _emit(payload, as_json):
    print(json.dumps(payload, ensure_ascii=False, indent=2) if as_json else payload)


def cmd_init(args):
    change, data = _load(args)
    R.save(change, data)
    _emit({"status": "OK", "change": change.name, "state": data["state"]}, args.json)
    return 0


def cmd_ask(args):
    change, data = _load(args)
    q = R.add_question(data, text=args.text, klass=args.klass,
                       evidence=args.evidence or "", answer=args.answer or "",
                       source=args.source or "")
    if not args.answer:
        data["state"] = "awaiting_clarification" if args.klass in ("C", "D") else data["state"]
    R.save(change, data)
    _emit({"status": "OK", "question": q, "state": data["state"]}, args.json)
    return 0


def cmd_answer(args):
    change, data = _load(args)
    try:
        q = R.answer_question(data, args.id, args.answer, source=args.source)
    except (KeyError, ValueError) as exc:
        _emit({"status": "REJECTED", "error": str(exc)}, args.json)
        return 1
    R.save(change, data)
    _emit({"status": "OK", "question": q}, args.json)
    return 0


def cmd_assume(args):
    change, data = _load(args)
    try:
        row = R.add_assumption(data, statement=args.text, source=args.source,
                               verification=args.verification or "", risk=args.risk)
    except ValueError as exc:
        _emit({"status": "REJECTED", "error": str(exc)}, args.json)
        return 1
    R.save(change, data)
    _emit({"status": "OK", "assumption": row}, args.json)
    return 0


def cmd_pause(args):
    change, data = _load(args)
    R.pause(data, args.reason or "user paused")
    R.save(change, data)
    _emit({"status": "OK", "paused": True}, args.json)
    return 0


def cmd_resume(args):
    change, data = _load(args)
    R.resume(data)
    R.save(change, data)
    _emit({"status": "OK", "paused": False, "state": data["state"]}, args.json)
    return 0


def cmd_require(args):
    change, data = _load(args)
    try:
        row = R.add_requirement(data, statement=args.text, source=args.source,
                                evidence=args.evidence or "", acceptance=args.acceptance or "",
                                priority=args.priority, kind=args.kind)
    except ValueError as exc:
        _emit({"status": "REJECTED", "error": str(exc)}, args.json)
        return 1
    R.save(change, data)
    _emit({"status": "OK", "requirement": row}, args.json)
    return 0


def cmd_adversarial(args):
    change, data = _load(args)
    row = R.add_adversarial(data, text=args.text, blocking=not args.non_blocking,
                            role=args.role or "", independent=args.independent)
    data["state"] = "adversarial"
    R.save(change, data)
    _emit({"status": "OK", "finding": row}, args.json)
    return 0


def cmd_close(args):
    change, data = _load(args)
    try:
        row = R.close_adversarial(data, args.id, args.resolution)
    except (KeyError, ValueError) as exc:
        _emit({"status": "REJECTED", "error": str(exc)}, args.json)
        return 1
    R.save(change, data)
    _emit({"status": "OK", "finding": row}, args.json)
    return 0


def cmd_baseline(args):
    change, data = _load(args)
    try:
        baseline = R.build_baseline(data, decision_id=args.decision, confirmed_by=args.confirmed_by)
    except ValueError as exc:
        _emit({"status": "REJECTED", "error": str(exc)}, args.json)
        return 1
    R.save(change, data)
    path = R.write_evidence_copy(change, data)
    _emit({"status": "OK", "baseline": baseline, "evidence": str(path)}, args.json)
    return 0


def cmd_invalidate(args):
    change, data = _load(args)
    R.invalidate(data, args.reason)
    R.save(change, data)
    _emit({"status": "OK", "state": data["state"]}, args.json)
    return 0


def cmd_context(args):
    change, data = _load(args)
    target = Path(args.target).absolute()
    try:
        from wf import project_discovery as PD
        from wf import architecture_profiler as AP
        from wf import code_assets as CA
        from wf import context as CTX
        prof = PD.write_profile(target, Path(__file__).resolve().parent.parent)
        AP.write_profile(target, Path(__file__).resolve().parent.parent)
        assets = CA.discover(target, Path(__file__).resolve().parent.parent)
        hit = CTX.codegraph_impact(target, args.query, Path(__file__).resolve().parent.parent)
        payload = {"target": str(target), "fingerprint": prof.get("fingerprint", ""),
                   "languages": prof.get("languages", {}),
                   "project_style": json.loads((target / ".openspec" / "architecture-profile.json")
                                              .read_text(encoding="utf-8")).get("project_style")
                   if (target / ".openspec" / "architecture-profile.json").is_file() else None,
                   "asset_count": len(assets.get("assets", [])),
                   "codegraph": hit,
                   "at": R._now()}
        R.set_project_context(data, payload)
        R.save(change, data)
    except Exception as exc:  # noqa: BLE001
        _emit({"status": "REJECTED", "error": f"{type(exc).__name__}: {exc}"}, args.json)
        return 1
    _emit({"status": "OK", "context": payload}, args.json)
    return 0


def cmd_status(args):
    change, data = _load(args)
    problems = R.verify(data)
    payload = {"change": change.name, "state": data["state"],
               "baseline": data.get("baseline"), "problems": problems,
               "blocking_questions": len(R.blocking_questions(data)),
               "blocking_findings": len(R.blocking_findings(data))}
    _emit(payload, args.json)
    return 0 if not problems else 2


def main(argv=None):
    ap = argparse.ArgumentParser(description="Requirement interview ledger")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init"); p.add_argument("--change-dir", required=True); p.add_argument("--json", action="store_true")
    p = sub.add_parser("ask"); p.add_argument("--change-dir", required=True); p.add_argument("--class", dest="klass", required=True); p.add_argument("--text", required=True); p.add_argument("--evidence"); p.add_argument("--answer"); p.add_argument("--source"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("answer"); p.add_argument("--change-dir", required=True); p.add_argument("--id", required=True); p.add_argument("--answer", required=True); p.add_argument("--source", default="user_answer"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("assume"); p.add_argument("--change-dir", required=True); p.add_argument("--text", required=True); p.add_argument("--source", default="agent_inference"); p.add_argument("--verification"); p.add_argument("--risk", default="medium"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("require"); p.add_argument("--change-dir", required=True); p.add_argument("--text", required=True); p.add_argument("--source", required=True); p.add_argument("--evidence"); p.add_argument("--acceptance"); p.add_argument("--priority", default="P0"); p.add_argument("--kind", default="goal", choices=["goal","solution","constraint","fact"]); p.add_argument("--json", action="store_true")
    p = sub.add_parser("adversarial"); p.add_argument("--change-dir", required=True); p.add_argument("--text", required=True); p.add_argument("--non-blocking", action="store_true"); p.add_argument("--role"); p.add_argument("--independent", action="store_true"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("close"); p.add_argument("--change-dir", required=True); p.add_argument("--id", required=True); p.add_argument("--resolution", required=True); p.add_argument("--json", action="store_true")
    p = sub.add_parser("baseline"); p.add_argument("--change-dir", required=True); p.add_argument("--decision", required=True); p.add_argument("--confirmed-by", required=True); p.add_argument("--json", action="store_true")
    p = sub.add_parser("invalidate"); p.add_argument("--change-dir", required=True); p.add_argument("--reason", required=True); p.add_argument("--json", action="store_true")
    p = sub.add_parser("pause"); p.add_argument("--change-dir", required=True); p.add_argument("--reason"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("resume"); p.add_argument("--change-dir", required=True); p.add_argument("--json", action="store_true")
    p = sub.add_parser("context"); p.add_argument("--change-dir", required=True); p.add_argument("--target", required=True); p.add_argument("--query", default="requirements interview project knowledge"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("status"); p.add_argument("--change-dir", required=True); p.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    return {"init": cmd_init, "ask": cmd_ask, "answer": cmd_answer, "assume": cmd_assume,
            "require": cmd_require, "adversarial": cmd_adversarial, "close": cmd_close,
            "baseline": cmd_baseline, "invalidate": cmd_invalidate,
            "context": cmd_context, "pause": cmd_pause, "resume": cmd_resume,
            "status": cmd_status}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
