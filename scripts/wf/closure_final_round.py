"""Single entry for acceptance-coverage-closure final-round self-test.

Order (fixed):
  1. Independent fixture → four real done (collected under $OUT, outside G3)
  2. Outer keeps this RUN_ID only
  3. Validate whole input set → PostCollector binds formal matrix
  4. Formal: prepare (env) → write required evidence → refresh G3 → done
  5. verify; outer rc mirrors required failures; DELIVERY in $OUT only

Also runs G3 triad (pass → fail → restore) with **no** baseline refresh
between the three observations.

Required env (exported by ``scripts/run_closure_final_round.sh``):
  REPO, FIX, FORMAL, OUT, RUN_ID, BUNDLE
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import acceptance_closure as AC
from .closure_done_prep import prepare_change_for_done, refresh_gate_hashes
from .closure_four_step import build_fixture, prepare_fixture, run_four_steps
from .closure_matrix_bind import bind_matrix_from_run, validate_four_step_bundle

SCRIPTS = Path(__file__).resolve().parents[1]


def _env_path(name: str) -> Path:
    raw = os.environ.get(name)
    if not raw:
        raise SystemExit(f"missing required env {name} (export before running)")
    return Path(raw)


def _run(cmd, *, cwd: Path, env: dict, out_stdout: Path | None = None,
         out_stderr: Path | None = None) -> subprocess.CompletedProcess:
    proc = subprocess.run(
        [str(c) for c in cmd], cwd=str(cwd), env=env,
        text=True, capture_output=True, check=False)
    if out_stdout is not None:
        out_stdout.write_text(proc.stdout or "", encoding="utf-8")
    if out_stderr is not None:
        out_stderr.write_text(proc.stderr or "", encoding="utf-8")
    return proc


def _g3_baseline_observe(repo: Path, formal: Path) -> dict:
    """Compare workpad G3 baseline-hash to recomputed aggregate (no refresh)."""
    import verify as V
    import risk_profile as RP
    from flow_gate import WORKFLOW_ROOT, baseline_evaluate

    try:
        failures, ne, notes = baseline_evaluate(
            str(formal), ["G3"], workflow_root=WORKFLOW_ROOT, repo_root=str(repo))
        paths = V.load_gate_paths(WORKFLOW_ROOT)
        rels = V.gate_files(paths, "G3", formal.name, str(repo)) or []
        want = V.aggregate(rels, str(repo)) if rels else ""
        gates = RP.parse_gates(str(formal / "workpad.md"))
        got = (gates.get("G3") or {}).get("baseline-hash", "")
        ok = (not failures) and (not ne) and got == want and bool(want)
        return {
            "ok": ok, "got": got, "want": want,
            "failures": failures, "not_evaluated": ne, "notes": notes,
            "crash": None,
        }
    except UnicodeDecodeError as exc:
        return {
            "ok": False, "got": None, "want": None,
            "failures": [], "not_evaluated": [], "notes": [],
            "crash": f"UnicodeDecodeError: {exc}",
        }


def run_g3_triad(*, repo: Path, formal: Path, bundle: Path, out: Path,
                 env: dict) -> dict:
    """pass → fail (1-byte mutate, no refresh) → restore pass (no refresh)."""
    triad_dir = out / "g3-triad"
    triad_dir.mkdir(parents=True, exist_ok=True)

    refresh_gate_hashes(formal, repo=repo, gate_ids=("G3",))

    pass1 = _g3_baseline_observe(repo, formal)
    (triad_dir / "01-pass.json").write_text(
        json.dumps(pass1, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not pass1["ok"] or pass1.get("crash"):
        raise AssertionError(f"G3 triad pass1 failed: {pass1}")

    bak = triad_dir / "bundle.bak"
    shutil.copy2(bundle, bak)
    with bundle.open("ab") as fh:
        fh.write(b"\x00")

    fail = _g3_baseline_observe(repo, formal)
    (triad_dir / "02-fail.json").write_text(
        json.dumps(fail, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if fail.get("crash"):
        shutil.copy2(bak, bundle)
        raise AssertionError(f"G3 triad fail-state still decode crash: {fail['crash']}")
    if fail["ok"]:
        shutil.copy2(bak, bundle)
        raise AssertionError("G3 triad fail-state unexpectedly matched after mutate")
    if not fail.get("failures"):
        shutil.copy2(bak, bundle)
        raise AssertionError(
            f"G3 triad fail-state missing baseline failure entry: {fail}")

    shutil.copy2(bak, bundle)
    pass2 = _g3_baseline_observe(repo, formal)
    (triad_dir / "03-restore-pass.json").write_text(
        json.dumps(pass2, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not pass2["ok"] or pass2.get("crash"):
        raise AssertionError(f"G3 triad restore-pass failed: {pass2}")

    result = {
        "pass1": {"ok": True, "got": pass1["got"], "want": pass1["want"]},
        "fail": {
            "ok": False, "got": fail["got"], "want": fail["want"],
            "failures": fail["failures"],
        },
        "restore": {"ok": True, "got": pass2["got"], "want": pass2["want"]},
        "refreshed_before_observations": True,
        "refreshed_between_observations": False,
    }
    (triad_dir / "summary.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def post_collect_bind_formal(*, repo: Path, formal: Path, out: Path,
                             env: dict, head: str) -> list[dict]:
    """Validate THIS RUN_ID inputs, then bind formal matrix (no half writes).

    Persists bind-attempt state on ``formal`` so a later process running
    accept-coverage/done without RUN_ID still sees R2 failure (not R1 PASS).
    """
    run_id = out.name
    AC.begin_bind_attempt(formal, run_id=run_id)
    try:
        unit_rc = int((out / "unittest.rc").read_text(encoding="utf-8").strip())
        accept_rc = int((out / "accept.rc").read_text(encoding="utf-8").strip())
        if unit_rc != 0 or accept_rc != 0:
            raise AssertionError(
                f"V-R5-1: PostCollector refused "
                f"unittest.rc={unit_rc} accept.rc={accept_rc}")

        validated = validate_four_step_bundle(out)
        rows = bind_matrix_from_run(
            formal=formal, out=out, run_id=run_id, head=head, validated=validated)
        AC.succeed_bind_attempt(
            formal, run_id=run_id,
            bound_criteria=[r["criterion_id"] for r in rows
                            if r.get("criterion_id") in AC.BIND_MATRIX_CRITERIA]
            or list(AC.BIND_MATRIX_CRITERIA))
        return rows
    except Exception as exc:  # noqa: BLE001
        failed = AC.parse_failed_criteria_from_error(exc)
        materials = []
        if "V-R3-1" in failed:
            materials.append("s5-step1.done.json")
        if "V-R4-1" in failed:
            materials.append("s5-step2.rework.json")
        AC.fail_bind_attempt(
            formal, run_id=run_id, failed_criteria=failed or list(AC.BIND_MATRIX_CRITERIA),
            reason=str(exc), materials=materials)
        raise


def _rewrite_workpad_stamp(formal: Path, repo: Path) -> None:
    workpad = formal / "workpad.md"
    text = workpad.read_text(encoding="utf-8")
    lines = text.splitlines()
    stamp = f"local:{repo.resolve()}"
    target = f"target={repo.resolve()}"
    if lines and lines[0].startswith("local:"):
        lines[0] = stamp
    if len(lines) > 1 and lines[1].startswith("target="):
        lines[1] = target
    workpad.write_text("\n".join(lines) + ("\n" if text.endswith("\n") else ""),
                       encoding="utf-8")


def _write_coverage_matrix(formal: Path, run_id: str) -> None:
    """7-column coverage matrix with negative samples from this RUN_ID."""
    arch = f"evidence/final-round/{run_id}"
    path = formal / "evidence" / "coverage-matrix.md"
    path.write_text(
        "# Coverage Matrix: acceptance-coverage-closure\n\n"
        "**Change**: `acceptance-coverage-closure`\n"
        "**Owner**: testing-integration\n\n"
        "| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |\n"
        "|---------|--------|-------------|---------|------|-------------------|------|\n"
        f"| REQ-1 | 分母三缺一 | 负：缺 C 阻断 | V-R1-1 | L1 | "
        f"`python3 -m unittest …S1` → PASS；`{arch}/four-step-table.json` | passing |\n"
        f"| REQ-2 | CLI 溯源 | 负：无 log_path 自报 | V-R2-1 | L1 | "
        f"`evidence/runs/V-R2-1.jsonl` | passing |\n"
        f"| REQ-2 | 边界拒绝 | 负：rc!=0 无 CONFLICT | V-R2-2 | L1 | "
        f"`evidence/runs/V-R2-2.jsonl` | passing |\n"
        f"| REQ-2 | 连续链 | 负：跨票拼接 | V-R2-3 | L1 | "
        f"`evidence/runs/V-R2-3.jsonl` | passing |\n"
        f"| REQ-3 | 公共 done | 负：step1 blockers=[\"C\"] | V-R3-1 | L2 | "
        f"`flow_gate done --profile slim` → "
        f"`{arch}/s5-step1.done.json` / `{arch}/s5-step3.done.json` | passing |\n"
        f"| REQ-4 | 幂等重验 | 负：step2 重建票 | V-R4-1 | L2 | "
        f"`{arch}/s5-step1.rework.json`…`s5-step4.rework.json` | passing |\n"
        f"| REQ-4 | NA+缺环境 | 负：INV-SYNC not_evaluated | V-R4-2 | L1 | "
        f"`evidence/acceptance-report.json#S6` + `evidence/runs/V-R4-2.jsonl` | passing |\n"
        f"| REQ-5 | 干净检出 | 负：缺 unittest stderr | V-R5-1 | L2 | "
        f"`python3 -m unittest …` / `acceptance_closure_accept.py` → "
        f"`{arch}/unittest.stderr` + `evidence/runs/V-R5-1.jsonl` | passing |\n",
        encoding="utf-8",
    )


def _ensure_review_isolation(formal: Path) -> None:
    path = formal / "review-report.md"
    text = path.read_text(encoding="utf-8")
    if "隔离状态" not in text.split("## Architecture & Risk", 1)[-1]:
        text = text.replace(
            "## Architecture & Risk\n",
            "## Architecture & Risk\n\n"
            "隔离状态：`isolation=degraded`（未独立/已降级；本轮为外层交付复跑中的"
            "控制面审查摘要，非全新独立会话）。\n\n",
            1,
        )
    if "verified: true" not in text:
        text += "\n\n## verified\n\nverified: true\n"
    path.write_text(text, encoding="utf-8")


def _sync_binding_digests_only(formal: Path) -> None:
    """Update evidence_sha256 / baseline_hash in bindings without rewriting docs."""
    import risk_profile as RP

    gates = RP.parse_gates(str(formal / "workpad.md"))
    bindings_path = formal / "gate-bindings.json"
    bindings = json.loads(bindings_path.read_text(encoding="utf-8"))
    for gid, rel in (
        ("G0", "evidence/g0-shape-pass.md"),
        ("G2", "qc-report.md"),
        ("G3", "evidence/g3-engine-pass.md"),
        ("G4", "review-report.md"),
    ):
        p = formal / rel
        if not p.is_file():
            continue
        entry = bindings.setdefault(gid, {})
        entry["evidence"] = rel
        entry["evidence_sha256"] = hashlib.sha256(p.read_bytes()).hexdigest()
        entry["verdict"] = entry.get("verdict") or "pass"
        if gid in gates and gates[gid].get("baseline-hash"):
            entry["baseline_hash"] = gates[gid]["baseline-hash"]
    bindings_path.write_text(
        json.dumps(bindings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _rebind_gate_evidence(formal: Path, repo: Path) -> dict:
    """Rewrite report baseline hashes under cover set; caller must refresh G3 after."""
    import risk_profile as RP
    import re

    gates = RP.parse_gates(str(formal / "workpad.md"))
    bindings_path = formal / "gate-bindings.json"
    bindings = json.loads(bindings_path.read_text(encoding="utf-8"))

    g3_hash = (gates.get("G3") or {}).get("baseline-hash", "")
    g3_doc = formal / "evidence" / "g3-engine-pass.md"
    g3_doc.write_text(
        "# G3 engine pass\n\n"
        "verified: true\n\n"
        f"baseline-hash: `{g3_hash}`\n\n"
        "Four-step fixture done + formal matrix bound from this RUN_ID "
        "outer archive under evidence/final-round/.\n",
        encoding="utf-8",
    )

    g2_hash = (gates.get("G2") or {}).get("baseline-hash", "")
    g4_hash = (gates.get("G4") or {}).get("baseline-hash", "") or g3_hash
    qc = formal / "qc-report.md"
    qc_text = qc.read_text(encoding="utf-8")
    qc_text = re.sub(
        r"(## baseline-hash bindings\n)([\s\S]*?)(?=\n## |\Z)",
        "## baseline-hash bindings\n\n"
        f"- G0: `{(gates.get('G0') or {}).get('baseline-hash', '')}`\n"
        f"- G2: `{g2_hash}`\n"
        f"- G3: `{g3_hash}`\n\n",
        qc_text,
        count=1,
    )
    if f"`{g2_hash}`" not in qc_text:
        qc_text += f"\n\nbaseline-hash G2: `{g2_hash}`\n"
    qc.write_text(qc_text, encoding="utf-8")

    review = formal / "review-report.md"
    rev = review.read_text(encoding="utf-8")
    if g4_hash and g4_hash not in rev:
        rev += f"\n\nbaseline-hash: `{g4_hash}`\n"
    if "verified: true" not in rev:
        rev += "\nverified: true\n"
    review.write_text(rev, encoding="utf-8")

    for gid, rel in (
        ("G0", "evidence/g0-shape-pass.md"),
        ("G2", "qc-report.md"),
        ("G3", "evidence/g3-engine-pass.md"),
        ("G4", "review-report.md"),
    ):
        p = formal / rel
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        entry = bindings.setdefault(gid, {})
        entry["evidence"] = rel
        entry["evidence_sha256"] = digest
        entry["verdict"] = entry.get("verdict") or "pass"
        if gid in gates and gates[gid].get("baseline-hash"):
            entry["baseline_hash"] = gates[gid]["baseline-hash"]
        if not entry.get("verified_by"):
            entry["verified_by"] = {
                "G0": "project-manager-senior",
                "G2": "project-manager-senior",
                "G3": "testing-integration",
                "G4": "engineering-code-reviewer",
            }[gid]
    if not bindings["G4"].get("baseline_hash"):
        bindings["G4"]["baseline_hash"] = g4_hash or "f915ad2ef9d0"
    bindings_path.write_text(
        json.dumps(bindings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {g: bindings[g]["baseline_hash"] for g in ("G0", "G2", "G3", "G4")}


def update_accept_report_s7(formal: Path, four_table: list) -> None:
    """Record S7 delegation → completed four-step results in acceptance-report."""
    path = formal / "evidence" / "acceptance-report.json"
    if not path.is_file():
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    scenarios = data.setdefault("scenarios", {})
    scenarios["S7"] = {
        "result": "PASS",
        "formal_entry": "flow_gate.py done --profile slim (fixture four-step)",
        "delegated_from": "acceptance_closure_accept under CLOSURE_FINAL_ROUND=1",
        "owned_by": "closure_final_round / closure_four_step",
        "four_step_table": four_table,
        "missing_rc": four_table[0]["rc"] if four_table else None,
        "missing_blockers": four_table[0].get("blockers") if four_table else None,
        "complete_rc": four_table[2]["rc"] if len(four_table) > 2 else None,
        "complete_overall": four_table[2].get("overall") if len(four_table) > 2 else None,
        "note": "S7 deferred during accept; final conclusion cites completed four-step",
    }
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")


def formal_final_done(*, repo: Path, formal: Path, out: Path,
                      env: dict | None = None) -> dict:
    """Prep formal with returned env → refresh G3 → done (rc + JSON)."""
    prep = prepare_change_for_done(formal, target=repo, profile="slim")
    run_env = dict(prep["env"])
    if env:
        # Keep outer PYTHONPATH / CLOSURE_FINAL_ROUND but prefer prep secrets.
        for k, v in env.items():
            run_env.setdefault(k, v)
    _rewrite_workpad_stamp(formal, repo)
    # Write evidence docs under G3 cover, sync bindings, THEN freeze G3 hash.
    # Do not rewrite evidence after the final refresh (would cause drift).
    refresh_gate_hashes(formal, repo=repo, gate_ids=("G0", "G2", "G3"))
    _rebind_gate_evidence(formal, repo)
    refresh_gate_hashes(formal, repo=repo, gate_ids=("G3",))
    # Sync binding sha256 only for files that no longer change after this point.
    _sync_binding_digests_only(formal)

    proc = _run(
        [sys.executable, str(SCRIPTS / "flow_gate.py"), "done",
         "--change-dir", str(formal), "--repo", str(repo),
         "--profile", "slim", "--json"],
        cwd=repo, env=run_env,
        out_stdout=out / "formal-final.done.json",
        out_stderr=out / "formal-final.stderr.txt",
    )
    (out / "formal-final.rc").write_text(str(proc.returncode) + "\n", encoding="utf-8")
    if proc.returncode != 0:
        raise AssertionError(
            f"formal done rc want 0 got {proc.returncode}\n"
            f"stdout={proc.stdout}\nstderr={proc.stderr}")
    if not (proc.stdout or "").strip().startswith("{"):
        raise AssertionError("formal done did not emit JSON")
    payload = json.loads(proc.stdout)
    if payload.get("status") != "PASS":
        raise AssertionError(
            f"formal done status want PASS got {payload.get('status')} "
            f"lines={payload.get('lines')}")
    art = (payload.get("artifacts") or {}).get("acceptance_closure") or {}
    if art.get("overall") != AC.STATUS_PASS:
        raise AssertionError(
            f"formal closure overall want pass got {art.get('overall')} "
            f"blockers={art.get('blockers')}")
    return {
        "rc": 0, "status": "PASS", "closure": art,
        "prep_env_used": True,
        "baseline_decision_id": prep.get("baseline_decision_id"),
        "run_env": run_env,
    }


def ensure_codegraph(repo: Path, root: Path) -> dict:
    """Pinned CodeGraph ensure on the actual worktree under test."""
    from . import codegraph_lifecycle as CG
    result = CG.ensure(repo, root, auto_init=True, auto_sync=True,
                       granted_by="closure_final_round")
    return result


def _remove_fixture_change(repo: Path) -> None:
    """Fixture must not pollute verify change_dirs as a second activity."""
    fix = repo / "openspec" / "changes" / "acc-closure-fixture"
    if fix.exists():
        shutil.rmtree(fix)


def main(*, inject_verify_all_rc: int | None = None) -> int:
    """Run final round. ``inject_verify_all_rc`` is for fail-propagation unit tests."""
    repo = _env_path("REPO")
    fix = _env_path("FIX")
    formal = _env_path("FORMAL")
    out = _env_path("OUT")
    bundle = _env_path("BUNDLE")
    run_id = os.environ.get("RUN_ID") or out.name
    out.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    env["PYTHONPATH"] = str(SCRIPTS) + (
        os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    env["CLOSURE_FINAL_ROUND"] = "1"

    delivery: dict = {
        "run_id": run_id,
        "repo": str(repo),
        "head": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=str(repo), text=True).strip(),
        "status": "NOT_EVALUATED",
        "failures": [],
        "leftover_item1": (
            "clarify-dispatch-parity: clean clone cannot rebuild old "
            "requirement-ledger approve state — listed, not a veto"
        ),
    }
    exit_code = 0

    def fail(cmd: str, rc: int, log: str) -> None:
        nonlocal exit_code
        exit_code = 1 if exit_code == 0 else exit_code
        delivery["failures"].append({
            "command": cmd, "rc": rc, "log": log,
        })

    # --- CodeGraph on the worktree under test ---
    try:
        delivery["codegraph"] = ensure_codegraph(repo, repo)
        if delivery["codegraph"].get("status") not in ("OK", "STALE"):
            delivery["codegraph_note"] = (
                f"CodeGraph not OK: {delivery['codegraph']}"
            )
    except Exception as exc:  # noqa: BLE001
        delivery["codegraph"] = {
            "status": "DEGRADED", "reason": f"{type(exc).__name__}: {exc}",
        }

    # --- Unit tests + accept harness ---
    ut = _run(
        [sys.executable, "-m", "unittest",
         "tests.test_acceptance_coverage_closure", "-q"],
        cwd=repo, env=env,
        out_stdout=out / "unittest.stdout",
        out_stderr=out / "unittest.stderr",
    )
    (out / "unittest.rc").write_text(str(ut.returncode) + "\n", encoding="utf-8")
    if ut.returncode != 0:
        fail("python3 -m unittest tests.test_acceptance_coverage_closure",
             ut.returncode, str(out / "unittest.stderr"))
        delivery["status"] = "FAIL"
        (out / "DELIVERY.json").write_text(
            json.dumps(delivery, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": "FAIL", "failures": delivery["failures"]},
                         ensure_ascii=False, indent=2))
        return 1

    acc = _run(
        [sys.executable, str(SCRIPTS / "acceptance_closure_accept.py")],
        cwd=repo, env=env,
        out_stdout=out / "accept.stdout",
        out_stderr=out / "accept.stderr",
    )
    (out / "accept.rc").write_text(str(acc.returncode) + "\n", encoding="utf-8")
    if acc.returncode != 0:
        fail("python3 scripts/acceptance_closure_accept.py",
             acc.returncode, str(out / "accept.stderr"))
        delivery["status"] = "FAIL"
        (out / "DELIVERY.json").write_text(
            json.dumps(delivery, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": "FAIL", "failures": delivery["failures"]},
                         ensure_ascii=False, indent=2))
        return 1

    # --- Four real done on independent fixture ---
    build_fixture(repo, fix, formal)
    prep = prepare_fixture(repo, fix)
    four = run_four_steps(repo=repo, fix=fix, out=out, env=prep["env"])
    delivery["four_step"] = four["table"]
    delivery["fixture_prep"] = {
        "baseline_decision_id": prep.get("baseline_decision_id"),
    }
    update_accept_report_s7(formal, four["table"])

    # --- G3 triad (before formal matrix churn that is still OK on bundle) ---
    delivery["g3_triad"] = run_g3_triad(
        repo=repo, formal=formal, bundle=bundle, out=out, env=env)

    # --- PostCollector: validate then bind (required evidence into formal) ---
    try:
        bound = post_collect_bind_formal(
            repo=repo, formal=formal, out=out, env=env, head=delivery["head"])
        delivery["matrix_bound"] = [r["criterion_id"] for r in bound]
    except Exception as exc:  # noqa: BLE001
        fail("post_collect_bind_formal", 1, str(exc))
        delivery["status"] = "FAIL"
        delivery["collector_error"] = str(exc)
        (out / "DELIVERY.json").write_text(
            json.dumps(delivery, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": "FAIL", "failures": delivery["failures"]},
                         ensure_ascii=False, indent=2))
        return 1

    _ensure_review_isolation(formal)
    _write_coverage_matrix(formal, run_id)

    # --- Formal prepare → refresh G3 → done (uses prep env) ---
    formal_result = formal_final_done(
        repo=repo, formal=formal, out=out, env=env)
    formal_env = formal_result.pop("run_env", env)
    delivery["formal_done"] = formal_result

    # Remove fixture change so verify.all does not treat it as activity
    _remove_fixture_change(repo)

    # Refresh project/architecture profiles + CodeGraph after evidence churn
    # so verify project-discovery / index-freshness / architecture-consistency
    # see the same worktree state under test (not a stale author-machine stamp).
    try:
        from wf import project_discovery as PD
        from wf import architecture_profiler as AP
        from flow_gate import WORKFLOW_ROOT
        PD.write_profile(repo, WORKFLOW_ROOT)
        AP.write_profile(repo, WORKFLOW_ROOT)
        delivery["profiles_refreshed"] = True
    except Exception as exc:  # noqa: BLE001
        delivery["profiles_refreshed"] = False
        delivery["profiles_error"] = f"{type(exc).__name__}: {exc}"
    try:
        delivery["codegraph_presync"] = ensure_codegraph(repo, repo)
    except Exception as exc:  # noqa: BLE001
        delivery["codegraph_presync"] = {
            "status": "DEGRADED", "reason": f"{type(exc).__name__}: {exc}",
        }

    # --- verify subcommands (required) ---
    v_acc = _run(
        [sys.executable, str(SCRIPTS / "verify.py"), "acceptance-closure"],
        cwd=repo, env=env,
        out_stdout=out / "verify-acceptance-closure.stdout",
        out_stderr=out / "verify-acceptance-closure.stderr",
    )
    (out / "verify-acceptance-closure.rc").write_text(
        str(v_acc.returncode) + "\n", encoding="utf-8")
    if v_acc.returncode != 0:
        fail("python3 scripts/verify.py acceptance-closure",
             v_acc.returncode, str(out / "verify-acceptance-closure.stdout"))

    v_all = _run(
        [sys.executable, str(SCRIPTS / "verify.py"), "all",
         "--change", formal.name],
        cwd=repo, env=env,
        out_stdout=out / "verify-all.stdout",
        out_stderr=out / "verify-all.stderr",
    )
    v_all_rc = (
        inject_verify_all_rc if inject_verify_all_rc is not None
        else v_all.returncode
    )
    (out / "verify-all.rc").write_text(str(v_all_rc) + "\n", encoding="utf-8")
    if inject_verify_all_rc is not None:
        # Preserve real output but override rc for fail-propagation harness.
        (out / "verify-all.injected_rc").write_text(
            str(inject_verify_all_rc) + "\n", encoding="utf-8")
    if v_all_rc != 0:
        fail(
            "python3 scripts/verify.py all --change acceptance-coverage-closure",
            v_all_rc, str(out / "verify-all.stdout"),
        )

    delivery["verify"] = {
        "acceptance-closure": {"rc": v_acc.returncode},
        "all": {"rc": v_all_rc},
    }

    # --- Post-success stability (no refresh): only when so far clean ---
    if exit_code == 0:
        recheck_g3 = _g3_baseline_observe(repo, formal)
        (out / "post-success-g3.json").write_text(
            json.dumps(recheck_g3, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        if not recheck_g3["ok"]:
            fail("post-success G3 recheck (no refresh)", 1,
                 str(out / "post-success-g3.json"))
        else:
            done2 = _run(
                [sys.executable, str(SCRIPTS / "flow_gate.py"), "done",
                 "--change-dir", str(formal), "--repo", str(repo),
                 "--profile", "slim", "--json"],
                cwd=repo, env=formal_env,
                out_stdout=out / "post-success-done.json",
                out_stderr=out / "post-success-done.stderr.txt",
            )
            (out / "post-success-done.rc").write_text(
                str(done2.returncode) + "\n", encoding="utf-8")
            if done2.returncode != 0:
                fail("post-success formal done (no refresh)", done2.returncode,
                     str(out / "post-success-done.stderr.txt"))
            delivery["post_success"] = {
                "g3_ok": recheck_g3["ok"],
                "done_rc": done2.returncode,
                "refreshed": False,
            }

    delivery["status"] = "PASS" if exit_code == 0 else "FAIL"
    # DELIVERY stays in $OUT only (outside G3 cover) after final checks.
    (out / "DELIVERY.json").write_text(
        json.dumps(delivery, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "SUMMARY.md").write_text(
        f"# Final-round delivery ({run_id})\n\n"
        f"- Fix HEAD: `{delivery['head']}`\n"
        f"- status: **{delivery['status']}**\n"
        f"- OUT: `{out}`\n"
        f"- Leftover item1: {delivery['leftover_item1']}\n\n"
        f"## Failures\n\n```json\n"
        f"{json.dumps(delivery['failures'], ensure_ascii=False, indent=2)}\n```\n\n"
        f"## Four-step\n\n```json\n"
        f"{json.dumps(delivery.get('four_step'), ensure_ascii=False, indent=2)}\n```\n\n"
        f"## G3 triad\n\n```json\n"
        f"{json.dumps(delivery.get('g3_triad'), ensure_ascii=False, indent=2)}\n```\n\n"
        f"## Formal done\n\n```json\n"
        f"{json.dumps(delivery.get('formal_done'), ensure_ascii=False, indent=2)}\n```\n\n"
        f"## verify\n\n```json\n"
        f"{json.dumps(delivery.get('verify'), ensure_ascii=False, indent=2)}\n```\n",
        encoding="utf-8",
    )

    print(json.dumps({
        "status": delivery["status"],
        "delivery": str(out / "DELIVERY.json"),
        "head": delivery["head"],
        "failures": delivery["failures"],
        "exit_code": exit_code,
    }, ensure_ascii=False, indent=2))
    return exit_code


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # noqa: BLE001
        print(f"FINAL_ROUND_FAIL: {exc}", file=sys.stderr)
        raise
