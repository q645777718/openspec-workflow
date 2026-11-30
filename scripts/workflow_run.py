#!/usr/bin/env python3
"""Phase-3 single-task candidate execution on the Cline SDK runtime.

The workpad and gates remain the only authority. This command produces a
*deferred* candidate: it never applies edits, never marks a task done, and never
touches the workpad. A separate, tested apply/merge step must run the project's
own gates before anything becomes real.

Exit 0 = candidate produced (NOT a business gate PASS); 1 = rejected;
2 = not evaluated / blocked / environment failure. No automatic apply, merge or
push.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import uuid

import _ext_common as C
import flow_gate as FG
import risk_profile as RP
import task_graph as TG

from wf import ApprovalRequired, Blocked, NotEvaluated, Rejected
from wf import audit as AUDIT
from wf import context as CTX
from wf import context_governance as GOV
from wf import session as SESSION
from wf import docker as DOCKER
from wf import policy as POLICY
from wf import pricing as PRICING
from wf import provider as PROVIDER
from wf import recovery as RECOVERY
from wf import decision as DECISION
from wf.decision import handoff as DECISION_HANDOFF
from wf import sandbox as SANDBOX
from wf.sandbox import Sandbox, SandboxSpec, probe as sandbox_probe

ROOT = Path(__file__).resolve().parent.parent
WORKER = ROOT / "runtime/cline/worker.mjs"
MAX_FILE = POLICY.MAX_FILE
MAX_REQUEST = 4 * 1024 * 1024
PROTECTED = POLICY.PROTECTED
PROTECTED_FILES = POLICY.PROTECTED_FILES

# Re-exported for callers/tests: one policy implementation only.
canonical = POLICY.canonical
protected = POLICY.protected
write_allowed = POLICY.write_allowed
path_at = POLICY.path_at
read_file = POLICY.read_file


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _maybe(value):
    return value if value else None


def snapshot(target: Path, reads: list[str], writes: list[str], task: dict) -> dict:
    POLICY.check_manifest(target, reads, writes, task)
    return {p: read_file(target, p, p in writes) for p in sorted(set(reads + writes))}


def run_gate(command: str, target: Path, change: Path, extra=()):
    args = [sys.executable, str(ROOT / "scripts/flow_gate.py"), command,
            "--change-dir", str(change), "--json", *extra]
    if command in ("phase", "dispatch"):
        args.extend(["--repo", str(target)])
    try:
        p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise NotEvaluated(f"gate {command} could not run") from exc
    try:
        result = json.loads(p.stdout)
    except json.JSONDecodeError as exc:
        raise NotEvaluated(f"gate {command} output invalid") from exc
    if p.returncode != 0 or result.get("status") != C.PASS:
        raise Rejected(f"gate {command} blocked: {result.get('lines', [])}")
    return result


def check_predecessors(target: Path, change: Path):
    rows = RP.parse_gates(str(change / "workpad.md"))
    for gate in ("G0", "G2"):
        row = rows.get(gate, {})
        if row.get("结论") != "pass" or row.get("verified") != "true":
            raise Rejected(f"{gate} has no verified pass")
        # Do not accept uncomputable or N/A for these two input gates.
        rels = FG.V.gate_files(FG.V.load_gate_paths(str(ROOT)), gate, change.name, str(target))
        for rel in rels or []:
            path_at(target, rel)
        if not rels or FG.V.aggregate(rels, str(target)) != row.get("baseline-hash"):
            raise Rejected(f"{gate} baseline not reproducible or stale")


def preflight(target: Path, change: Path, tid: str, skip_gates: bool = False):
    if not re.fullmatch(r"T\d{2,3}", tid):
        raise Rejected("invalid task ID")
    if change.parent != target / "openspec/changes" or not change.is_dir():
        raise Rejected("change must be an active target/openspec/changes/<name> directory")
    if any(p.is_symlink() for p in (target / "openspec", change.parent, change, change / ".flow")):
        raise Rejected("symlink change root or flow directory")
    if (change / ".flow").exists():
        for f in (change / ".flow").iterdir():
            if f.is_symlink() or not f.is_file() or f.stat().st_nlink != 1:
                raise Rejected("unsafe flow directory entry")
    graph = json.loads(read_file(change, "task-graph.json"))
    if not isinstance(graph, dict) or not isinstance(graph.get("tasks"), list) \
            or any(not isinstance(t, dict) for t in graph["tasks"]):
        raise Rejected("invalid task graph")
    task = next((t for t in graph.get("tasks", []) if t.get("task_id") == tid), None)
    if task is None:
        raise Rejected("task not found")
    # Validate shape before asking ready_tasks to traverse the graph.
    validation = TG.validate_graph(str(ROOT), graph, str(change / "workpad.md"), "plan", repo_root=str(target))
    if validation.status != C.PASS:
        raise Rejected("task graph preflight failed")
    status = task.get("status")
    if status not in ("pending", "ready", "running"):
        raise Rejected(f"task {tid} status {status!r} is not dispatchable")
    if status != "running" and tid not in {t["task_id"] for t in TG.ready_tasks(graph)}:
        raise Rejected("task not ready or blocked by serial ordering")
    if any(t.get("status") == "running" and t.get("task_id") != tid for t in graph["tasks"]):
        # The single-task runner refuses to overlap an in-flight task. Tasks in
        # review are completed candidates awaiting review, not active work.
        raise Rejected("another task is running; the single-task runner is serial")
    check_predecessors(target, change)
    if skip_gates:
        # The controller already ran start/phase/dispatch under its own lease and
        # serialized the shared .flow writes; avoid concurrent gate writes here.
        return task, []
    results = [run_gate("start", target, change, ("--phase", "0")),
               run_gate("phase", target, change, ("--phase", "3")),
               run_gate("dispatch", target, change, ("--task", tid))]
    return task, results


def compose_prompt(change: Path, task: dict, target: Path | None = None,
                   codegraph_query: str | None = None, *, graph: dict | None = None,
                   strategy: str | None = None, session_record: dict | None = None,
                   retry: bool = False, token_budget: int | None = None,
                   diff_text: str | None = None) -> dict:
    # Governance decides which sources cross this expert boundary; the model
    # never browses arbitrary paths and never receives another expert's history.
    return GOV.assemble(change, ROOT, phase=3, task=task, graph=graph, strategy=strategy,
                        target=target, codegraph_query=codegraph_query,
                        token_budget=token_budget, session_record=session_record,
                        retry=retry, diff_text=diff_text)


def task_version(task: dict) -> str:
    contract = {k: v for k, v in task.items() if k not in ("status", "status_log")}
    return sha(json.dumps(contract, ensure_ascii=False, sort_keys=True).encode())


def gate_state_hash(change: Path) -> str:
    rows = RP.parse_gates(str(change / "workpad.md"))
    state = {gid: {key: (rows.get(gid) or {}).get(key) for key in ("baseline-hash", "结论", "verified")}
             for gid in ("G0", "G2", "G3", "G4", "G5")}
    return sha(json.dumps(state, ensure_ascii=False, sort_keys=True).encode())


def _decision_broker(change: Path, run_id: str):
    """Open the decision plane for this change (unconfigured => only pending blocks)."""
    config = DECISION.load_config(change)
    store = DECISION.open_store(change, config)
    policy = DECISION.open_policy(config)
    host = DECISION.probe().host
    adapter = DECISION.default_registry().route(host)
    broker = DECISION.DecisionBroker(store, policy, adapter, run_id=run_id,
                                     change_id=change.name, host=host)
    gate = DECISION.DecisionGate(change, config=config, store=store, policy=policy)
    return broker, gate


def current_stamp(target: Path, change: Path, files: dict, task: dict):
    hashes = {}
    # task-graph.json is deliberately excluded: the controller mutates task status
    # while executing, which must not read as input drift. The task contract is
    # hashed separately without the mutable status fields.
    for path in ("workpad.md", "risk-profile.md", "execution-contract.md"):
        raw = read_file(change, path)
        hashes["change:" + path] = sha(raw.encode())
    contract = {k: v for k, v in task.items() if k not in ("status", "status_log")}
    hashes["task:contract"] = sha(json.dumps(contract, ensure_ascii=False, sort_keys=True).encode())
    for inp in task.get("inputs", []):
        path = inp["artifact"]
        hashes["change:" + path] = sha(read_file(change, path).encode())
    for path in files:
        raw = read_file(target, path, True)
        hashes["file:" + path] = None if raw is None else sha(raw.encode())
    # Include gate files (not just the workpad's claimed baseline).
    for gate in ("G0", "G2"):
        rels = FG.V.gate_files(FG.V.load_gate_paths(str(ROOT)), gate, change.name, str(target))
        if not rels:
            raise Rejected(f"{gate} files missing")
        for rel in rels:
            p = path_at(target, rel)
            hashes["gate:" + rel] = sha(p.read_bytes())
    return hashes


def validate_result(request: dict, result: dict):
    if not isinstance(result, dict) or result.get("version") != 1 \
            or any(result.get(k) != request[k] for k in ("taskId", "attemptId")):
        raise Rejected("worker identity/protocol mismatch")
    status = result.get("status")
    if status == "NOT_EVALUATED":
        raise NotEvaluated(result.get("reason") or "worker did not supply required telemetry")
    if status != "CANDIDATE":
        raise Rejected(f"worker rejected candidate: {result.get('reason') or status}")
    usage = result.get("usage")
    if not isinstance(usage, dict) or any(
            type(usage.get(k)) is not int or usage[k] < 0
            for k in ("inputTokens", "outputTokens", "usageEvents", "toolCalls")):
        raise Rejected("invalid usage telemetry")
    if usage["usageEvents"] == 0 \
            or usage["inputTokens"] + usage["outputTokens"] > request["limits"]["tokens"] \
            or usage["toolCalls"] > request["limits"]["toolCalls"]:
        raise Rejected("invalid or exceeded budget")
    model_info = result.get("modelInfo")
    if model_info is not None:
        if not isinstance(model_info, dict) \
                or model_info.get("provider") != request["provider"] \
                or model_info.get("model") != request["model"]:
            raise Rejected("worker reported a different provider/model than requested")
    events = result.get("events")
    if events is not None and not isinstance(events, list):
        raise Rejected("invalid event stream")
    edits = result.get("edits")
    if not isinstance(edits, dict):
        raise Rejected("invalid edit object")
    for path, content in edits.items():
        canonical(path)
        if path not in request["writePaths"] or protected(path):
            raise Rejected(f"worker returned unauthorized edit: {path}")
        if not isinstance(content, str) or len(content.encode()) > MAX_FILE or "\0" in content:
            raise Rejected(f"invalid edit content: {path}")
    return edits


def worker_sandbox(change: Path, target: Path, stage: Path, mode: str = "auto") -> SandboxSpec | None:
    if mode == "off":
        return None
    # The staged runtime is the only readable code; the repos themselves (gates,
    # workpad, Git internals) are denied to the worker process.
    deny = (ROOT, change, target / ".git", target / "openspec")
    return SandboxSpec(allow_network=True, write_roots=(stage, Path(tempfile.gettempdir())),
                       read_deny=deny, backend="auto" if mode == "auto" else "sandbox-exec")


def call_worker(request: dict, timeout: int, env: dict | None = None,
                sandbox: Sandbox | None = None, workdir: Path | None = None,
                worker_path: Path | None = None, docker_argv: list[str] | None = None):
    payload = json.dumps(request, ensure_ascii=False)
    if len(payload.encode()) > MAX_REQUEST:
        raise Rejected("request size limit exceeded")
    if docker_argv is not None:
        argv = docker_argv
    else:
        argv = ["node", str(worker_path or WORKER)]
        if sandbox is not None:
            argv = sandbox.argv(argv)
    try:
        proc = subprocess.run(argv, input=payload, text=True, capture_output=True,
                              cwd=str(workdir or WORKER.parent), timeout=timeout, env=env)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise NotEvaluated("worker unavailable or timed out") from exc
    if proc.returncode != 0:
        detail = (proc.stderr or "").strip()[-300:]
        raise NotEvaluated(f"worker failed (exit={proc.returncode}); check SDK install and provider auth"
                           + (f": {detail}" if detail else ""))
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise NotEvaluated("worker protocol output invalid") from exc


def write_result(out: Path, payload: dict):
    # Exclusive create: never overwrite a previous attempt's evidence.
    fd = os.open(out, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
        f.write("\n")


def _audit(run_dir: str | None, kind: str, data: dict) -> None:
    if not run_dir:
        return
    AUDIT.AuditLog(Path(run_dir) / "audit.jsonl").append(kind, data)


def execute(args):
    target = Path(args.target).absolute()
    change = Path(args.change_dir).absolute()
    out = Path(args.out).absolute()
    if target.is_symlink() or target.resolve() != target or change.resolve() != change:
        raise Rejected("canonical non-symlink target/change required")
    if out.resolve().is_relative_to(target) or out.resolve().is_relative_to(ROOT):
        raise Rejected("evidence path must be outside business and workflow repos")
    if out.exists() or out.is_symlink() or out.parent.resolve() != out.parent or not out.parent.is_dir():
        raise Rejected("fresh output file in an existing non-symlink directory required")
    if not (1 <= args.timeout <= 3600 and 1 <= args.tokens <= 1000000 and 1 <= args.tool_calls <= 1000):
        raise Rejected("budget outside permitted range")

    provider = getattr(args, "resolved_provider", None) or PROVIDER.resolve(
        provider_config=getattr(args, "provider_config", None),
        from_zcode=getattr(args, "from_zcode", None),
        provider=args.provider, model=args.model, base_url=getattr(args, "base_url", None))
    run_dir = getattr(args, "run_dir", None)
    budget = {"tokens": getattr(args, "budget_tokens", 0) or args.tokens,
              "cost": getattr(args, "budget_cost", 0.0) or 0.0}
    ledger = AUDIT.CostLedger(Path(run_dir) / "cost-ledger.json", budget) if run_dir else None
    price_table = PRICING.load(ROOT)
    price = PRICING.price_for(price_table, provider.provider, provider.model)
    cost_cap = float(getattr(args, "max_cost_per_call", 0.0) or 0.0)
    priced = bool(price or cost_cap > 0)
    cost_source = PRICING.cost_source(price_table, price) or ("cap:max-cost-per-call" if cost_cap > 0 else "")
    call_key = f"{change.name}:{args.task}:{uuid.uuid4().hex}"
    reserved_cost = cost_cap if cost_cap > 0 else (
        PRICING.cost_for_usage(price, int(args.tokens / 2), int(args.tokens / 2)) or 0.0)
    reservation = None
    committed = False
    usage_consumed = False
    if ledger is not None:
        try:
            reservation = ledger.reserve(call_key, args.tokens, reserved_cost,
                                         priced=priced, cost_source=cost_source)
        except ValueError as exc:
            raise Rejected(str(exc)) from exc

    def _settle(tokens_used: int, usage: dict) -> None:
        nonlocal reservation, committed
        if ledger is None or reservation is None:
            return
        actual_cost = PRICING.cost_for_usage(price, int(usage.get("inputTokens", 0) or 0),
                                             int(usage.get("outputTokens", 0) or 0))
        if actual_cost is None:
            actual_cost = cost_cap if cost_cap > 0 else 0.0
        ledger.commit(call_key, tokens_used, actual_cost, usage=usage,
                      priced=priced,
                      cost_source=cost_source,
                      estimate=bool(cost_cap > 0 and not price))
        reservation = None
        committed = True

    sandbox_mode = getattr(args, "sandbox", "auto")
    box = None
    worker_path = WORKER
    docker_argv = None
    isolation = {"enforced": False, "mechanism": "off" if sandbox_mode == "off" else "none",
                 "staged": False}
    if sandbox_mode == "docker":
        info = DOCKER.probe()
        if not info["available"]:
            raise Blocked(f"docker requested but unavailable: {info.get('reason')}")
        image = DOCKER.ensure_worker_image(WORKER.parent)
        docker_argv = DOCKER.worker_argv(image["image"])
        isolation = {"enforced": True, "mechanism": "docker", "image": image["image"],
                     "image_built": image.get("built"), "network": "bridge",
                     "rootfs": "read-only", "host_mounts": False,
                     "server": info.get("server")}
    elif sandbox_mode != "off":
        try:
            stage = SANDBOX.stage_runtime(WORKER.parent)
            stage_path = Path(stage["path"])
            worker_path = stage_path / "worker.mjs"
            spec = worker_sandbox(change, target, stage_path, sandbox_mode)
            probe = SANDBOX.readable_under_sandbox(
                spec, stage_path, "node",
                [stage_path / "package.json", stage_path / "node_modules/@cline/sdk/dist/index.js"])
            if probe["ok"]:
                box = Sandbox(spec, stage_path)
                box.__enter__()
                isolation = {**box.info, "staged": True, "stage_files": stage.get("files"),
                             "stage_bytes": stage.get("bytes"), "stage_reused": stage.get("reused"),
                             "read_probe": probe}
            elif sandbox_mode == "on":
                raise Blocked("sandbox requested but the sandboxed worker cannot read the runtime")
            else:
                box = None
                isolation = {"enforced": False, "mechanism": "none", "staged": True,
                             "reason": "sandboxed child cannot read runtime files "
                                       "(host security agent/DLP); isolation NOT EVALUATED",
                             "read_probe": probe}
        except NotEvaluated:
            if sandbox_mode == "on":
                raise
            box = None
            isolation = {"enforced": False, "mechanism": "none",
                         "note": "runtime staging unavailable; worker ran without OS isolation"}
    try:
        task, gates = preflight(target, change, args.task,
                                skip_gates=bool(getattr(args, "skip_gates", False)))
        files = snapshot(target, args.read, args.write, task)
        stamp = current_stamp(target, change, files, task)
        try:
            graph = json.loads(read_file(change, "task-graph.json"))
        except (OSError, ValueError, TypeError):
            graph = None
        version = task_version(task)
        gate_hash = gate_state_hash(change)
        input_hash = AUDIT.sha256_text(AUDIT.canonical(stamp))
        decision_broker, decision_gate = _decision_broker(
            change, str(getattr(args, "run_id", "") or f"run-{change.name}"))
        if decision_gate.mode == "enforced":
            decision_broker.invalidate_stale(input_hash=input_hash, gate_hash=gate_hash,
                                             phase="3", task_id=args.task)
        decision_gate.require_clear(
            phase="3", task_id=args.task,
            decision_types=task.get("decision_types") or [],
            input_hash=input_hash, gate_hash=gate_hash)
        run_dir = Path(getattr(args, "run_dir")) if getattr(args, "run_dir", None) else None
        session_store = SESSION.SessionStore(run_dir) if run_dir else None
        retry = bool(getattr(args, "retry_session", False))
        prior = session_store.load(args.task, task.get("owner", "")) if (session_store and retry) else None
        policy = GOV.load_policy(ROOT, change)
        strategy = GOV.strategy_for(3, task.get("owner", ""), task, policy,
                                    explicit=getattr(args, "context_strategy", None),
                                    retry=retry, has_session=bool(prior))
        if strategy == "SESSION_RESUME":
            if prior is None:
                raise Rejected("SESSION_RESUME requested but no prior session exists")
            ok, reasons = session_store.validate(prior, task_id=args.task,
                                                 owner=task.get("owner", ""),
                                                 task_version=version,
                                                 input_hash=input_hash, gate_hash=gate_hash)
            if not ok:
                raise Rejected("session resume rejected: " + "; ".join(reasons))
        diff_text = None
        diff_file = getattr(args, "diff_file", None)
        if diff_file:
            diff_path = Path(diff_file)
            if diff_path.is_file() and diff_path.stat().st_size <= MAX_FILE:
                diff_text = diff_path.read_text(encoding="utf-8", errors="replace")
        context = compose_prompt(change, task, target=target,
                                 codegraph_query=getattr(args, "codegraph_query", None),
                                 graph=graph, strategy=strategy,
                                 session_record=prior if strategy == "SESSION_RESUME" else None,
                                 retry=retry,
                                 token_budget=getattr(args, "context_token_budget", None),
                                 diff_text=diff_text)
        prompt = context["text"]
        decision_rows = DECISION_HANDOFF.collect(change, phase="3", task_id=args.task,
                                                  gate=decision_gate)
        if decision_rows:
            prompt = prompt + "\n\n" + DECISION_HANDOFF.as_text(decision_rows)
            context["decisions"] = decision_rows
        if stamp != current_stamp(target, change, files, task):
            raise Rejected("input drift during preparation")
        request = {
            "version": 1, "taskId": args.task, "attemptId": uuid.uuid4().hex,
            "provider": provider.provider, "model": provider.model,
            "baseUrl": _maybe(provider.base_url), "prompt": prompt, "files": files,
            "writePaths": args.write,
            "limits": {"tokens": args.tokens, "toolCalls": args.tool_calls},
        }
        if strategy != "FRESH_CONTEXT" or context.get("session"):
            request["context"] = {
                "strategy": strategy,
                "sessionId": (prior or {}).get("session_id", request["attemptId"]),
                "captureSession": strategy != "FRESH_CONTEXT",
                **({"messages": prior["messages"]} if strategy == "SESSION_RESUME" and prior else {}),
            }
        else:
            request["context"] = {"strategy": strategy, "captureSession": False}
        _audit(run_dir, "dispatch", {
            "task": args.task, "attempt": request["attemptId"],
            "provider": provider.safe(), "input_hashes": stamp,
            "sandbox": isolation,
        })
        result = call_worker(request, args.timeout, env=provider.child_env(), sandbox=box,
                             workdir=(worker_path.parent if box is not None and docker_argv is None else None),
                             worker_path=worker_path, docker_argv=docker_argv)
        if isinstance(result, dict) and result.get("status") == "DECISION_REQUIRED":
            requests_payload = result.get("decisionRequests")
            if not isinstance(requests_payload, list) or not requests_payload:
                raise Rejected("worker requested a decision without a decision request")
            persisted = []
            for item in requests_payload:
                if not isinstance(item, dict):
                    raise Rejected("invalid decision request from worker")
                spec = {
                    "decision_type": item.get("decision_type"),
                    "phase": "3", "task_id": args.task,
                    "expert_role": task.get("owner", ""),
                    "title": item.get("title") or "",
                    "question": item.get("question") or "",
                    "options": item.get("options") or [],
                    "recommended_option": item.get("recommended_option") or "",
                    "recommendation_reason": item.get("recommendation_reason") or "",
                    "tradeoffs": item.get("tradeoffs") or [],
                    "risks": item.get("risks") or [],
                    "evidence_refs": item.get("evidence_refs") or [],
                    "affected_tasks": [args.task],
                    "input_hash": input_hash, "gate_hash": gate_hash,
                }
                persisted.append(decision_broker.submit(
                    spec, context=item.get("context") or {}))
            usage = result.get("usage") or {}
            usage_consumed = True
            _settle(int(usage.get("inputTokens", 0) or 0) + int(usage.get("outputTokens", 0) or 0), usage)
            _audit(run_dir, "decision-required", {
                "task": args.task,
                "decisions": [p.get("decision_id") for p in persisted]})
            raise ApprovalRequired(
                "human decision required: "
                + ", ".join(str(p.get("decision_id")) for p in persisted))
        edits = validate_result(request, result)
        if stamp != current_stamp(target, change, files, task):
            raise Rejected("input drift during execution; candidate discarded")
        check_predecessors(target, change)
        session_snapshot = result.get("sessionSnapshot")
        if session_store and session_snapshot and request["context"].get("captureSession"):
            session_store.save(task_id=args.task, owner=task.get("owner", ""),
                               session_id=session_snapshot.get("sessionId") or request["attemptId"],
                               task_version=version, input_hash=input_hash, gate_hash=gate_hash,
                               messages=session_snapshot.get("messages") or [],
                               usage=result.get("usage"))
        changes = [
            {"path": path, "beforeSha256": stamp["file:" + path],
             "afterSha256": sha(content.encode()), "content": content}
            for path, content in sorted(edits.items()) if content != files[path]
        ]
        if args.write and not changes:
            raise Rejected("write task returned no changes")
        if isinstance(context.get("provenance"), dict):
            context["provenance"]["token_usage"] = result.get("usage", {})
        payload = {
            "version": 1, "status": "CANDIDATE", "businessGate": "NOT_EVALUATED",
            "taskId": args.task, "attemptId": request["attemptId"],
            "provider": provider.provider, "model": provider.model,
            "runtime": {"name": "cline", "sdk": (result.get("modelInfo") or {}).get("sdk"),
                        "sandbox": isolation},
            "inputHashes": stamp,
            "requestSha256": sha(json.dumps(request, ensure_ascii=False, sort_keys=True).encode()),
            "preflight": gates, "usage": result["usage"], "changes": changes,
            "analysis": str(result.get("text", ""))[:8192],
            "stateHash": result.get("stateHash", ""),
            "context": {"strategy": context.get("strategy"),
                        "provenance": context.get("provenance"),
                        "layers": context.get("layers"), "bytes": context.get("bytes"),
                        "truncated": context.get("truncated"),
                        "sensitive_skipped": context.get("sensitive_skipped"),
                        "codegraph": context.get("codegraph")},
        }
        write_result(out, payload)
        try:
            decision_broker.consume(phase="3", task_id=args.task)
        except Exception:  # noqa: BLE001 - consuming is bookkeeping, never hides a gate
            pass
        usage_consumed = True
        _settle(result["usage"]["inputTokens"] + result["usage"]["outputTokens"], result["usage"])
        _audit(run_dir, "candidate", {
            "task": args.task, "attempt": request["attemptId"], "out": str(out),
            "candidate_sha256": sha(out.read_bytes()), "usage": result["usage"],
            "changed_paths": [c["path"] for c in changes],
        })
        if not getattr(args, "quiet", False):
            print(f"CANDIDATE {out} (business gate NOT_EVALUATED)")
        return 0
    except Exception:
        if ledger is not None and reservation is not None:
            last = locals().get("result")
            usage = last.get("usage") if isinstance(last, dict) else None
            if usage_consumed and isinstance(usage, dict):
                _settle(int(usage.get("inputTokens", 0) or 0) + int(usage.get("outputTokens", 0) or 0), usage)
            else:
                ledger.release(call_key)
        raise
    finally:
        if box is not None:
            box.__exit__(None, None, None)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--runtime", choices=["cline"], default="cline")
    p.add_argument("--target", required=True)
    p.add_argument("--change-dir", required=True)
    p.add_argument("--task", required=True)
    p.add_argument("--read", action="append", default=[])
    p.add_argument("--write", action="append", default=[])
    p.add_argument("--provider")
    p.add_argument("--model")
    p.add_argument("--provider-config")
    p.add_argument("--from-zcode")
    p.add_argument("--base-url")
    p.add_argument("--out", required=True)
    p.add_argument("--run-dir")
    p.add_argument("--sandbox", choices=["auto", "on", "off", "docker"], default="auto")
    p.add_argument("--codegraph-query")
    p.add_argument("--context-strategy", choices=list(GOV.STRATEGIES))
    p.add_argument("--context-token-budget", type=int)
    p.add_argument("--retry-session", action="store_true")
    p.add_argument("--diff-file")
    p.add_argument("--timeout", type=int, default=600)
    p.add_argument("--tokens", type=int, default=50000)
    p.add_argument("--tool-calls", type=int, default=50)
    p.add_argument("--budget-tokens", type=int, default=0)
    p.add_argument("--budget-cost", type=float, default=0.0)
    p.add_argument("--max-cost-per-call", type=float, default=0.0,
                   help="explicit conservative per-call cost cap (marked as estimate)")
    try:
        return execute(p.parse_args(argv))
    except Rejected as exc:
        print(f"REJECTED: {exc}", file=sys.stderr)
        return 1
    except NotEvaluated as exc:
        print(f"NOT_EVALUATED: {exc}", file=sys.stderr)
        return 2
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"NOT_EVALUATED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
