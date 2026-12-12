#!/usr/bin/env python3
"""Single re-run entry: decision accepted_scope ticket-accept + Phase 1 blocks_phases.

Formal CLI only for the cases under test (decision_ctl request/respond with JSON
``--option``, flow_gate ticket-accept / phase, decision_ctl next-step).

Phase-gate prerequisites reuse ``parity_chain_fixture`` (prepare + reuse-analysis +
phase-1 technology_route fixture approve) — not hand-written APPROVED for the
A/B business decisions.

Writes raw evidence under ``--out`` (caller-accessible). Exit 0 only if all
mechanical rows pass. Labels 实测 vs 未验证 in the report.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

from wf.parity_chain_fixture import (  # noqa: E402
    approve_terminal, finalize_for_phase3, prepare_success_target,
    refresh_knowledge,
)
from wf.decision import open_store  # noqa: E402
from wf.decision.broker import DecisionBroker  # noqa: E402
from wf.decision.policy import DecisionPolicy  # noqa: E402
from wf.decision.adapters.terminal import TerminalAdapter  # noqa: E402


def run(cmd, *, env=None, cwd=None):
    return subprocess.run(
        [str(c) for c in cmd], cwd=str(cwd or ROOT), text=True,
        capture_output=True, env=env)


def save(out_dir: Path, name: str, payload) -> Path:
    path = out_dir / name
    if isinstance(payload, (dict, list)):
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
    else:
        path.write_text(str(payload), encoding="utf-8")
    return path


def opt_json(option_id: str, label: str, *, recommended: bool, scope: dict) -> str:
    return json.dumps({
        "option_id": option_id,
        "label": label,
        "is_recommended": recommended,
        "accepted_scope": scope,
        "record_kind": "user_confirmed",
    }, ensure_ascii=False)


def request_clarification(cdir: Path, env: dict, *, title: str, question: str,
                          options: list[str], recommended: str,
                          affected_tasks: list[str] | None = None,
                          blocks_phases: list[str] | None = None) -> dict:
    cmd = [
        sys.executable, str(SCRIPTS / "decision_ctl.py"), "request",
        "--change-dir", str(cdir),
        "--type", "business_clarification", "--phase", "0",
        "--title", title, "--question", question,
        "--recommended", recommended, "--json",
    ]
    for o in options:
        cmd.extend(["--option", o])
    for t in affected_tasks or []:
        cmd.extend(["--affected-task", t])
    for p in blocks_phases or []:
        cmd.extend(["--blocks-phase", str(p)])
    proc = run(cmd, env=env)
    if proc.returncode != 0:
        raise SystemExit(f"request failed rc={proc.returncode}\n{proc.stdout}\n{proc.stderr}")
    body = json.loads(proc.stdout)
    body["_raw_stdout"] = proc.stdout
    body["_rc"] = proc.returncode
    return body


def respond_choose(cdir: Path, env: dict, dec_id: str, option_id: str) -> dict:
    store = open_store(cdir)
    rec = store.load(dec_id)
    if rec is None:
        raise SystemExit(f"decision not found: {dec_id}")
    chal = (rec.presentation or {}).get("challenge") or ""
    adapter = (rec.presentation or {}).get("adapter") or "cursor"
    proc = run([
        sys.executable, str(SCRIPTS / "decision_ctl.py"), "respond",
        "--change-dir", str(cdir), "--decision", dec_id,
        "--action", "choose", "--option", option_id,
        "--responder", "scope-phase-accept",
        "--source", "host-bridge", "--adapter", adapter,
        "--host-session", "scope-phase-accept-session",
        "--challenge", chal, "--json",
    ], env=env)
    if proc.returncode != 0:
        raise SystemExit(f"respond failed rc={proc.returncode}\n{proc.stdout}\n{proc.stderr}")
    body = json.loads(proc.stdout)
    body["_raw_stdout"] = proc.stdout
    body["_rc"] = proc.returncode
    return body


def ticket_accept(cdir: Path, env: dict, ticket: str, artifact: Path) -> dict:
    proc = run([
        sys.executable, str(SCRIPTS / "flow_gate.py"), "ticket-accept",
        "--change-dir", str(cdir), "--ticket", ticket,
        "--artifact", str(artifact), "--json",
    ], env=env)
    return {
        "rc": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
        "body": _try_json(proc.stdout),
    }


def phase1(cdir: Path, target: Path, env: dict) -> dict:
    proc = run([
        sys.executable, str(SCRIPTS / "flow_gate.py"), "phase",
        "--change-dir", str(cdir), "--phase", "1",
        "--repo", str(target), "--profile", "slim", "--json",
    ], env=env)
    return {
        "rc": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
        "body": _try_json(proc.stdout),
    }


def next_step(cdir: Path, env: dict, *, phase: str | None = None,
              task: str | None = None) -> dict:
    cmd = [sys.executable, str(SCRIPTS / "decision_ctl.py"), "next-step",
           "--change-dir", str(cdir), "--json"]
    if phase is not None:
        cmd.extend(["--phase", str(phase)])
    if task is not None:
        cmd.extend(["--task", str(task)])
    proc = run(cmd, env=env)
    return {
        "rc": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
        "body": _try_json(proc.stdout),
    }


def _try_json(text: str):
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return None


def _row(name: str, ok: bool, *, detail: str, evidence: str, kind: str = "实测") -> dict:
    return {
        "case": name,
        "ok": ok,
        "kind": kind,
        "detail": detail,
        "evidence": evidence,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", required=True,
                    help="Directory for raw evidence + report.json (created if needed)")
    ap.add_argument("--keep-workdir", action="store_true",
                    help="Do not delete the temp project after the run")
    args = ap.parse_args()
    out_dir = Path(args.out).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []
    report: dict = {
        "task": "scope-phase-gate",
        "head_note": "formal CLI accept; fixture only for Phase1 tech-route prerequisite",
        "rows": rows,
        "unverified": [
            "Real host native popup (AskUserQuestion) — 未验证",
            "Cursor/ZCode billed token metering — 未验证",
        ],
    }

    tmp_ctx = tempfile.TemporaryDirectory(prefix="ow-scope-phase-")
    tmp = Path(tmp_ctx.name)
    try:
        fx = prepare_success_target(tmp)
        cdir: Path = fx["change"]
        target: Path = fx["target"]
        env: dict = fx["env"]
        evid = out_dir / "raw"
        evid.mkdir(exist_ok=True)
        change_evid = cdir / "evidence"
        change_evid.mkdir(exist_ok=True)

        # --- Phase 0 start + reuse + phase-1 technology_route prerequisite ---
        start = run([
            sys.executable, str(SCRIPTS / "flow_gate.py"), "start",
            "--change-dir", str(cdir), "--phase", "0",
            "--profile", "slim", "--json",
        ], env=env)
        save(evid, "b-start0.json", {
            "rc": start.returncode, "stdout": start.stdout, "stderr": start.stderr})
        finalize_for_phase3(target, cdir)
        broker = DecisionBroker(
            open_store(cdir), DecisionPolicy(), TerminalAdapter(),
            run_id="scope-phase-prereq", change_id=cdir.name, host="cursor")
        tech1 = approve_terminal(
            broker, open_store(cdir),
            decision_type="technology_route", phase="1",
            title="phase1-tech-route",
            question="Accept unknown architecture style for Phase 1 fixture?",
            input_hash="scope-p1-tech-in", gate_hash="scope-p1-tech-gate",
            option_id="accept", action="choose")
        save(evid, "b-tech1-id.txt", tech1)

        # ========== B-P0: Phase 1 passes without target Q ==========
        p0 = phase1(cdir, target, env)
        save(evid, "b-p0-phase1.json", p0)
        rows.append(_row(
            "B-P0 Phase1 baseline",
            p0["rc"] == 0,
            detail=f"rc={p0['rc']}",
            evidence="raw/b-p0-phase1.json"))

        # ========== A: request/respond B, then ticket-accept anti-omission ==========
        opt_a = opt_json("A", "重新生成", recommended=True,
                         scope={"retry_artifact_policy": "regenerate"})
        opt_b = opt_json("B", "复用已有", recommended=False,
                         scope={"retry_artifact_policy": "reuse_existing"})
        req_a = request_clarification(
            cdir, env,
            title="retry-artifact-policy",
            question="文件已生成但下载失败，重试复用文件还是重新生成？",
            options=[opt_a, opt_b], recommended="A",
            affected_tasks=["T01"],
            blocks_phases=["1"],
        )
        dec_id = req_a.get("decision_id") or req_a["record"]["decision_id"]
        save(evid, "a-request.json", req_a)
        # Persist check: blocks_phases on stored record
        stored = open_store(cdir).load(dec_id)
        blocks_ok = "1" in list(getattr(stored, "blocks_phases", None) or [])
        rows.append(_row(
            "B-sdd blocks_phases persisted",
            blocks_ok,
            detail=f"blocks_phases={getattr(stored, 'blocks_phases', None)}",
            evidence="a-request.json / decision store"))

        # B-P1 before answer: next-step + phase1 must cite dec_id
        ns1 = next_step(cdir, env, phase="1")
        save(evid, "b-p1-next.json", ns1)
        block_id = ((ns1.get("body") or {}).get("blocking_clarification") or {}).get(
            "decision_id")
        ns_ok = ((ns1.get("body") or {}).get("next_action") == "ASK_USER"
                 and block_id == dec_id)
        rows.append(_row(
            "B-P1 next-step --phase 1 ASK_USER",
            ns_ok,
            detail=f"next={ (ns1.get('body') or {}).get('next_action') } block={block_id}",
            evidence="raw/b-p1-next.json"))

        p1 = phase1(cdir, target, env)
        save(evid, "b-p1-phase1.json", p1)
        p1_out = p1["stdout"] + p1["stderr"]
        p1_ok = p1["rc"] != 0 and dec_id in p1_out
        rows.append(_row(
            "B-P1 Phase1 blocked naming decision_id",
            p1_ok,
            detail=f"rc={p1['rc']} cites_dec={dec_id in p1_out}",
            evidence="raw/b-p1-phase1.json"))

        # Unrelated Q without blocks_phases — after we will answer the related one;
        # register unrelated now and verify it alone does not block when related is answered.
        # First finish A ticket-accept while related is still pending? Ticket-accept
        # needs APPROVED decision — so respond B first for A arm, which also clears B-P2.

        ans = respond_choose(cdir, env, dec_id, "B")
        save(evid, "a-respond-b.json", ans)

        # New-process effective check
        ns_eff = next_step(cdir, env)
        save(evid, "a-effective-next.json", ns_eff)
        eff_map = (ns_eff.get("body") or {}).get("effective_decisions") or {}
        eff_scope = None
        for v in eff_map.values():
            if v.get("decision_id") == dec_id:
                eff_scope = v.get("accepted_scope")
                break
        rows.append(_row(
            "A ledger effective = reuse_existing",
            eff_scope == {"retry_artifact_policy": "reuse_existing"},
            detail=f"scope={eff_scope}",
            evidence="raw/a-effective-next.json"))

        # B-P2 immediately after answer (before ticket writes dirty fingerprints)
        refresh_knowledge(target)
        p2 = phase1(cdir, target, env)
        save(evid, "b-p2-phase1.json", p2)
        rows.append(_row(
            "B-P2 Phase1 restored after answer",
            p2["rc"] == 0,
            detail=f"rc={p2['rc']}",
            evidence="raw/b-p2-phase1.json"))

        def write_ticket(name: str, payload: dict) -> Path:
            path = change_evid / name
            path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                            encoding="utf-8")
            # also copy to out
            save(evid, name, payload)
            return path

        wrong_path = write_ticket("a-ticket-wrong.json", {
            "ticket_id": "T01",
            "decision_refs": [{
                "decision_id": dec_id,
                "accepted_scope": {"retry_artifact_policy": "regenerate"},
            }],
        })
        ta_wrong = ticket_accept(cdir, env, "T01", wrong_path)
        save(evid, "a-ticket-wrong-result.json", ta_wrong)
        wrong_txt = ta_wrong["stdout"] + ta_wrong["stderr"]
        rows.append(_row(
            "A-wrong regenerate fails",
            ta_wrong["rc"] != 0
            and "retry_artifact_policy" in wrong_txt
            and "reuse_existing" in wrong_txt
            and "regenerate" in wrong_txt
            and "T01" in wrong_txt,
            detail=f"rc={ta_wrong['rc']}",
            evidence="raw/a-ticket-wrong-result.json"))

        omit_path = write_ticket("a-ticket-omit.json", {
            "ticket_id": "T01",
            "decision_refs": [{"decision_id": dec_id}],
        })
        ta_omit = ticket_accept(cdir, env, "T01", omit_path)
        save(evid, "a-ticket-omit-result.json", ta_omit)
        rows.append(_row(
            "A-omit field fails (必需字段缺失)",
            ta_omit["rc"] != 0 and "missing" in (ta_omit["stdout"] + ta_omit["stderr"]),
            detail=f"rc={ta_omit['rc']}",
            evidence="raw/a-ticket-omit-result.json"))

        dodge_path = write_ticket("a-ticket-dodge-boundary.json", {
            "ticket_id": "T01",
            "decision_refs": [{
                "decision_id": dec_id,
                "boundary": {"last_accept": 4, "first_reject": 5},
            }],
        })
        ta_dodge = ticket_accept(cdir, env, "T01", dodge_path)
        save(evid, "a-ticket-dodge-result.json", ta_dodge)
        rows.append(_row(
            "A-unrelated boundary still fails (anti-omission)",
            ta_dodge["rc"] != 0,
            detail=f"rc={ta_dodge['rc']}",
            evidence="raw/a-ticket-dodge-result.json"))

        right_path = write_ticket("a-ticket-right.json", {
            "ticket_id": "T01",
            "decision_refs": [{
                "decision_id": dec_id,
                "accepted_scope": {"retry_artifact_policy": "reuse_existing"},
            }],
        })
        ta_right = ticket_accept(cdir, env, "T01", right_path)
        save(evid, "a-ticket-right-result.json", ta_right)
        rows.append(_row(
            "A-right reuse_existing passes",
            ta_right["rc"] == 0 and "checked=1" in ta_right["stdout"],
            detail=f"rc={ta_right['rc']}",
            evidence="raw/a-ticket-right-result.json"))

        # Numeric-only ticket compat (separate decision with boundary)
        opt_n = opt_json("N3", "3 retries", recommended=True,
                         scope={})
        # Use presentation boundary via --boundary-json on request + option without scope
        # Actually boundary on option via JSON:
        opt_n = json.dumps({
            "option_id": "N3", "label": "3", "is_recommended": True,
            "boundary": {"last_accept": 4, "first_reject": 5},
            "accepted_scope": {},
        }, ensure_ascii=False)
        req_n = run([
            sys.executable, str(SCRIPTS / "decision_ctl.py"), "request",
            "--change-dir", str(cdir),
            "--type", "business_clarification", "--phase", "0",
            "--title", "retry-count",
            "--question", "最多再试几次？",
            "--option", opt_n, "--recommended", "N3",
            "--boundary-json", json.dumps({"last_accept": 4, "first_reject": 5}),
            "--json",
        ], env=env)
        save(evid, "a-numeric-request.json", {
            "rc": req_n.returncode, "stdout": req_n.stdout, "stderr": req_n.stderr})
        if req_n.returncode != 0:
            rows.append(_row("A-numeric request", False,
                             detail=req_n.stdout[:200], evidence="raw/a-numeric-request.json"))
        else:
            nbody = json.loads(req_n.stdout)
            nid = nbody.get("decision_id") or nbody["record"]["decision_id"]
            nans = respond_choose(cdir, env, nid, "N3")
            save(evid, "a-numeric-respond.json", nans)
            n_path = write_ticket("a-ticket-numeric-only.json", {
                "ticket_id": "T-num",
                "decision_refs": [{
                    "decision_id": nid,
                    "boundary": {"last_accept": 4, "first_reject": 5},
                }],
            })
            ta_num = ticket_accept(cdir, env, "T-num", n_path)
            save(evid, "a-ticket-numeric-result.json", ta_num)
            rows.append(_row(
                "A-numeric-only ticket compat",
                ta_num["rc"] == 0,
                detail=f"rc={ta_num['rc']}",
                evidence="raw/a-ticket-numeric-result.json"))

        # ========== B-unrelated: Q without blocks_phases does not block Phase1 / T02 ==========
        req_u = request_clarification(
            cdir, env,
            title="cosmetic-label",
            question="导出文件名要不要加日期前缀？（不影响选型）",
            options=[
                opt_json("Y", "加", recommended=True, scope={"filename_date_prefix": True}),
                opt_json("N", "不加", recommended=False, scope={"filename_date_prefix": False}),
            ],
            recommended="Y",
            affected_tasks=["T99"],
            blocks_phases=None,
        )
        uid = req_u.get("decision_id") or req_u["record"]["decision_id"]
        save(evid, "b-unrelated-request.json", req_u)

        ns_u = next_step(cdir, env, phase="1")
        save(evid, "b-unrelated-next-phase1.json", ns_u)
        # After related answered, phase-1 next-step should PROCEED (unrelated has no blocks_phases)
        u_next = (ns_u.get("body") or {}).get("next_action")
        u_block = ((ns_u.get("body") or {}).get("blocking_clarification") or {}).get(
            "decision_id")
        rows.append(_row(
            "B-unrelated next-step --phase 1 unblocked",
            u_next == "PROCEED" and u_block is None,
            detail=f"next={u_next} block={u_block}",
            evidence="raw/b-unrelated-next-phase1.json"))

        refresh_knowledge(target)
        p_u = phase1(cdir, target, env)
        save(evid, "b-unrelated-phase1.json", p_u)
        rows.append(_row(
            "B-unrelated real Phase1 unblocked",
            p_u["rc"] == 0,
            detail=f"rc={p_u['rc']}",
            evidence="raw/b-unrelated-phase1.json"))

        ns_t02 = next_step(cdir, env, task="T02")
        save(evid, "b-unrelated-next-t02.json", ns_t02)
        t02_next = (ns_t02.get("body") or {}).get("next_action")
        t02_block = ((ns_t02.get("body") or {}).get("blocking_clarification") or {}).get(
            "decision_id")
        # Unrelated Q affects T99 only; T02 must not be blocked by it (or by answered T01 Q)
        rows.append(_row(
            "B-unrelated T02 unblocked",
            t02_block not in {uid, dec_id} and t02_next == "PROCEED",
            detail=f"next={t02_next} block={t02_block}",
            evidence="raw/b-unrelated-next-t02.json"))

        report["decision_ids"] = {
            "retry_artifact_policy": dec_id,
            "unrelated": uid,
            "tech_phase1": tech1,
        }
        report["workdir"] = str(tmp) if args.keep_workdir else "(deleted)"
        report["change_dir"] = str(cdir)
        report["all_ok"] = all(r["ok"] for r in rows)

    finally:
        if args.keep_workdir:
            tmp_ctx.cleanup = lambda: None  # type: ignore[method-assign]
            report["workdir"] = str(tmp)
        else:
            tmp_ctx.cleanup()

    save(out_dir, "report.json", report)
    # Human-readable matrix
    lines = ["case\tok\tkind\tdetail\tevidence"]
    for r in rows:
        lines.append(
            f"{r['case']}\t{r['ok']}\t{r['kind']}\t{r['detail']}\t{r['evidence']}")
    lines.append("")
    lines.append("未验证:")
    for u in report["unverified"]:
        lines.append(f"  - {u}")
    save(out_dir, "matrix.tsv", "\n".join(lines) + "\n")
    print(json.dumps({
        "all_ok": report["all_ok"],
        "out": str(out_dir),
        "failed": [r["case"] for r in rows if not r["ok"]],
        "passed": [r["case"] for r in rows if r["ok"]],
        "unverified": report["unverified"],
    }, ensure_ascii=False, indent=2))
    return 0 if report["all_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
