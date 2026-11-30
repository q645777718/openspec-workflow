#!/usr/bin/env python3
"""Real multi-agent context-governance E2E.

Fixtures:
  T01 (completed upstream, owner architect) carries a structured handoff with a
      decision, basis, constraints, dependencies, acceptance and risks.
  T00 (backend implementer) runs with the real model twice: first to
      capture a real session, second with SESSION_RESUME to restore it.
  T02 (frontend implementer, different role) runs with the real model using ARTIFACT_ONLY and
      must see T01's decision but never T01's private session marker.
  T03 (independent reviewer) runs with the real model using FRESH_CONTEXT and
      must see neither the upstream handoff decision nor any session marker.

Negative: after T00's session exists, editing its input invalidates the input
hash and SESSION_RESUME must be rejected before any worker call.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import workflow_run as W  # noqa: E402
import verify as V  # noqa: E402
from wf import audit as AUDIT  # noqa: E402
from wf import provider as PROVIDER  # noqa: E402
from wf import session as SESSION  # noqa: E402

PRIVATE = "[[IMPLEMENTER-PRIVATE]]"


def git(repo: Path, *args: str):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True)


def handoff():
    return {
        "artifacts": [{"path": "design.md", "version": "rev:abc123",
                       "sha256": "a" * 64, "summary": "design decision record"}],
        "decisions": [{"id": "D1", "statement": "Use REST instead of gRPC",
                       "basis": "team expertise and a 200ms latency budget",
                       "status": "accepted"}],
        "decision_basis": ["latency budget 200ms from design.md"],
        "constraints": ["No new external runtime dependency"],
        "dependencies": [],
        "acceptance": ["API returns 200 within 200ms"],
        "risks": [{"id": "R1", "statement": "Provider outage",
                   "mitigation": "retry with bounded backoff"}],
    }


def build_repo(base: Path) -> Path:
    target = base / "repo"
    (target / "src").mkdir(parents=True)
    (target / "src/a.py").write_text("A=1\n")
    (target / "src/b.py").write_text("B=1\n")
    (target / "src/c.py").write_text("C=1\n")
    git(target, "init")
    git(target, "config", "user.name", "ctx-e2e")
    git(target, "config", "user.email", "ctx@local.invalid")
    git(target, "add", "-A")
    git(target, "commit", "-m", "base")
    return target


def task(tid, owner, outputs, deps=(), status="pending", with_handoff=False):
    data = {
        "task_id": tid, "title": f"task {tid}", "goal": "deliver a governed slice",
        "scope": "only the assigned file",
        "inputs": [{"artifact": "execution-contract.md", "version": "revision:abcdef123456"}],
        "outputs": outputs, "acceptance": ["the declared value becomes 2"],
        "owner": owner, "depends_on": list(deps), "write_set": ["src/"] if outputs else [],
        "test_command": "python3 -c \"print('ok')\"",
        "expected_evidence": [f"evidence/{tid}.md"],
        "collaboration": "serial", "status": status,
        "status_log": (
            [{"at": "2026-01-01T00:00:00Z", "from": "", "to": "pending", "reason": "fixture"},
             {"at": "2026-01-01T00:00:01Z", "from": "pending", "to": "ready", "reason": "fixture"},
             {"at": "2026-01-01T00:00:02Z", "from": "ready", "to": "running", "reason": "fixture"},
             {"at": "2026-01-01T00:00:03Z", "from": "running", "to": "review", "reason": "fixture"},
             {"at": "2026-01-01T00:00:04Z", "from": "review", "to": "done", "reason": "fixture"}]
            if status == "done" else
            [{"at": "2026-01-01T00:00:00Z", "from": "", "to": "pending", "reason": "fixture"}]
        ),
    }
    if with_handoff:
        data["handoff"] = {"artifact": "evidence/T01.md", "open_items": [], "blockers": [],
                           "context": handoff()}
    return data


def build_change(target: Path) -> Path:
    change = target / "openspec" / "changes" / "context-e2e"
    shutil.copytree(ROOT / "docs/testing/evidence/risk-profile-demo", change)
    (change / "evidence").mkdir(exist_ok=True)
    (change / "evidence/T01.md").write_text("T01 handoff evidence\n")
    (change / "specs").mkdir(exist_ok=True)
    (change / "specs/spec.md").write_text("# Spec\n\nREQ: export uses REST.\n")
    graph = {
        "version": 1, "change": "context-e2e", "authority": "workpad",
        "context_governance": {"enabled": True},
        "collaboration": {"mode": "serial", "rationale": "serial governance fixture",
                          "platform_supports_parallel": False},
        "tasks": [
            task("T01", "engineering-backend-architect", ["src/a.py"], status="done",
                 with_handoff=True),
            {**task("T00", "engineering-backend-architect", ["src/c.py"]),
             "goal": "change the file content to C=2",
             "acceptance": ["src/c.py contains C=2"]},
            {**task("T02", "engineering-frontend-developer", ["src/b.py"], deps=("T00", "T01")),
             "goal": "change the file content to B=2",
             "acceptance": ["src/b.py contains B=2"]},
            {**task("T03", "engineering-code-reviewer", ["evidence/T03-review.md"], deps=("T00", "T01")),
             "owner": "engineering-code-reviewer", "write_set": ["evidence/T03-review.md"]},
            {**task("T04", "engineering-backend-architect", ["src/d.py"]),
             "goal": "change the file content to D=2", "acceptance": ["src/d.py contains D=2"]},
        ],
    }
    (change / "task-graph.json").write_text(json.dumps(graph, ensure_ascii=False, indent=2) + "\n")
    workpad = change / "workpad.md"
    lines = workpad.read_text().splitlines()
    paths = V.load_gate_paths(str(ROOT))
    for i, line in enumerate(lines):
        if line.startswith(("| G0 ", "| G2 ")):
            cells = line.split("|")
            gid = cells[1].strip()
            rels = V.gate_files(paths, gid, change.name, str(target))
            cells[3] = " " + V.aggregate(rels, str(target)) + " "
            lines[i] = "|".join(cells)
    workpad.write_text("\n".join(lines) + "\n")
    return change


def mark_done(change: Path, task_id: str, evidence: str):
    graph = json.loads((change / "task-graph.json").read_text())
    task = next(t for t in graph["tasks"] if t["task_id"] == task_id)
    task["status"] = "done"
    task["status_log"] = [
        {"at": "2026-01-01T00:00:00Z", "from": "", "to": "pending", "reason": "fixture"},
        {"at": "2026-01-01T00:00:01Z", "from": "pending", "to": "ready", "reason": "fixture"},
        {"at": "2026-01-01T00:00:02Z", "from": "ready", "to": "running", "reason": "fixture"},
        {"at": "2026-01-01T00:00:03Z", "from": "running", "to": "review", "reason": "fixture"},
        {"at": "2026-01-01T00:00:04Z", "from": "review", "to": "done", "reason": "fixture"},
    ]
    task["handoff"] = {"artifact": evidence, "open_items": [], "blockers": [],
                       "context": handoff()}
    (change / "task-graph.json").write_text(json.dumps(graph, ensure_ascii=False, indent=2) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--from-zcode", default="deepseek")
    ap.add_argument("--model")
    ap.add_argument("--tokens", type=int, default=1000000)
    ap.add_argument("--evidence-dir")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    provider = PROVIDER.resolve(from_zcode=args.from_zcode, model=args.model)
    evidence = Path(args.evidence_dir).resolve() if args.evidence_dir else None
    tmp = None if evidence else tempfile.TemporaryDirectory()
    base = evidence if evidence else Path(tmp.name).resolve()
    started = time.time()
    try:
        for stale in ("repo", "run"):
            shutil.rmtree(base / stale, ignore_errors=True)
        for stale_file in base.glob("c*.json"):
            stale_file.unlink()
        target = build_repo(base)
        change = build_change(target)
        run_dir = base / "run"
        requests: list[dict] = []
        real_call = W.call_worker

        def recorder(request, timeout, **kwargs):
            requests.append(json.loads(json.dumps(request)))
            return real_call(request, timeout, **kwargs)

        def ns(task_id, out, retry=False, write=None):
            return argparse.Namespace(
                target=str(target), change_dir=str(change), task=task_id, read=[],
                write=(write if write is not None else []),
                provider=provider.provider, model=provider.model,
                provider_config=None, from_zcode=args.from_zcode, base_url=provider.base_url,
                out=str(base / out), run_dir=str(run_dir), sandbox="docker",
                codegraph_query=None, timeout=300, tokens=args.tokens, tool_calls=8,
                budget_tokens=10_000_000, budget_cost=0.0, quiet=True, skip_gates=False,
                context_strategy=None, context_token_budget=None,
                retry_session=retry, diff_file=None,
            )

        results = {}
        with patch.object(W, "call_worker", side_effect=recorder):
            results["T00_first"] = W.execute(ns("T00", "c00-1.json", write=["src/c.py"]))
            # Plant a private marker in T01's own session; cross-expert contexts
            # must never see it.
            SESSION.SessionStore(run_dir).save(
                task_id="T01", owner="engineering-backend-architect", session_id="t01-private",
                task_version="v", input_hash="i", gate_hash="g",
                messages=[{"role": "user", "content": PRIVATE}])
            results["T00_resume"] = W.execute(ns("T00", "c00-2.json", retry=True,
                                                 write=["src/c.py"]))
            (change / "evidence/T00.md").write_text("T00 done\n")
            mark_done(change, "T00", "evidence/T00.md")
            results["T02"] = W.execute(ns("T02", "c02.json", write=["src/b.py"]))
            (change / "evidence/T02.md").write_text("T02 done\n")
            mark_done(change, "T02", "evidence/T02.md")
            results["T03"] = W.execute(ns("T03", "c03.json", write=["evidence/T03-review.md"]))
            (change / "evidence/T03-review.md").write_text("T03 review done\n")
            mark_done(change, "T03", "evidence/T03-review.md")

        t00_first = next(r for r in requests if r["taskId"] == "T00" and not r["context"].get("messages"))
        t00_resume = next(r for r in requests if r["taskId"] == "T00" and r["context"].get("messages"))
        t02 = next(r for r in requests if r["taskId"] == "T02")
        t03 = next(r for r in requests if r["taskId"] == "T03")
        c02 = json.loads((base / "c02.json").read_text())
        c03 = json.loads((base / "c03.json").read_text())
        session_files = list((run_dir / "sessions").glob("*.json"))

        # Negative: a session with a mismatched input hash must be rejected before
        # the worker, even for the same owner/task.
        graph_now = json.loads((change / "task-graph.json").read_text())
        t04 = next(t for t in graph_now["tasks"] if t["task_id"] == "T04")
        SESSION.SessionStore(run_dir).save(
            task_id="T04", owner="engineering-backend-architect", session_id="t04-bad",
            task_version=W.task_version(t04), input_hash="WRONG", gate_hash=W.gate_state_hash(change),
            messages=[{"role": "user", "content": "should not be reused"}])
        before = len(requests)
        rejected = False
        try:
            with patch.object(W, "call_worker", side_effect=recorder):
                W.execute(ns("T04", "c04.json", retry=True, write=["src/d.py"]))
        except W.Rejected:
            rejected = True
        no_worker = len(requests) == before

        checks = {
            "strategies": {
                "T00_first": t00_first["context"]["strategy"],
                "T00_resume": t00_resume["context"]["strategy"],
                "T02": t02["context"]["strategy"],
                "T03": t03["context"]["strategy"],
            },
            "decision_crossed_experts": "Use REST instead of gRPC" in t02["prompt"],
            "constraints_crossed_experts": "No new external runtime dependency" in t02["prompt"],
            "acceptance_crossed_experts": "API returns 200 within 200ms" in t02["prompt"],
            "private_not_in_T02": PRIVATE not in t02["prompt"],
            "decision_not_in_fresh_review": "Use REST instead of gRPC" not in t03["prompt"],
            "private_not_in_fresh_review": PRIVATE not in t03["prompt"],
            "fresh_review_has_specs": "REQ: export uses REST" in t03["prompt"],
            "resume_carried_messages": bool(t00_resume["context"].get("messages")),
            "resume_session_id": t00_resume["context"].get("sessionId"),
            "session_captured": bool(session_files),
            "provenance_T02": c02["context"]["provenance"],
            "provenance_T03": c03["context"]["provenance"],
            "candidate_has_no_session_messages": "messages" not in c02.get("context", {}) and "messages" not in c03.get("context", {}),
            "input_drift_rejected": rejected,
            "no_worker_after_drift": no_worker,
        }
        ok = (
            checks["strategies"] == {"T00_first": "ARTIFACT_ONLY", "T00_resume": "SESSION_RESUME",
                                      "T02": "ARTIFACT_ONLY", "T03": "FRESH_CONTEXT"}
            and checks["decision_crossed_experts"]
            and checks["constraints_crossed_experts"]
            and checks["acceptance_crossed_experts"]
            and checks["private_not_in_T02"]
            and checks["decision_not_in_fresh_review"]
            and checks["private_not_in_fresh_review"]
            and checks["fresh_review_has_specs"]
            and checks["resume_carried_messages"]
            and checks["session_captured"]
            and checks["candidate_has_no_session_messages"]
            and checks["input_drift_rejected"]
            and checks["no_worker_after_drift"]
        )
        report = {"ok": ok, "checks": checks,
                  "results": results,
                  "model": provider.safe(),
                  "usage": {k: c02.get("usage") for k in ("usage",)},
                  "duration_s": round(time.time() - started, 2)}
        if evidence:
            (evidence / "summary.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2, default=str) + "\n")
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2, default=str))
        else:
            print(f"CONTEXT E2E {'PASS' if ok else 'FAIL'}")
            for key, value in checks.items():
                print(f"  {key}: {value}")
        return 0 if ok else 1
    finally:
        if tmp is not None:
            tmp.cleanup()


if __name__ == "__main__":
    sys.exit(main())
