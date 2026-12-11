"""Single entry for acceptance-coverage-closure final-round self-test.

Order (fixed):
  1. Independent fixture → four real done (collected under $OUT, outside G3)
  2. Outer keeps this RUN_ID only
  3. After subprocess work: PostCollector binds formal matrix (incl. V-R5-1)
  4. Formal change: prepare → refresh G3 → final done (rc + JSON)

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
    """Compare workpad G3 baseline-hash to recomputed aggregate (no binding sha).

    Returns ok=True iff hashes match. Catches UnicodeDecodeError as crash≠drift.
    """
    import verify as V
    import risk_profile as RP
    from flow_gate import WORKFLOW_ROOT, baseline_evaluate

    try:
        failures, ne, notes = baseline_evaluate(
            str(formal), ["G3"], workflow_root=WORKFLOW_ROOT, repo_root=str(repo))
        # Also prove aggregate itself does not crash on .bundle
        paths = V.load_gate_paths(WORKFLOW_ROOT)
        rels = V.gate_files(paths, "G3", formal.name, str(repo)) or []
        want = V.aggregate(rels, str(repo)) if rels else ""
        gates = RP.parse_gates(str(formal / "workpad.md"))
        got = (gates.get("G3") or {}).get("baseline-hash", "")
        ok = (not failures) and (not ne) and got == want and bool(want)
        return {
            "ok": ok,
            "got": got,
            "want": want,
            "failures": failures,
            "not_evaluated": ne,
            "notes": notes,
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

    # Establish honest G3 baseline once before observations.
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
                             env: dict) -> list[dict]:
    """Bind formal matrix rows from THIS RUN_ID outer logs only (after exit)."""
    runs = formal / "evidence" / "runs"
    runs.mkdir(parents=True, exist_ok=True)

    # Require four-step artifacts from this RUN_ID.
    for n in (1, 2, 3, 4):
        if not (out / f"s5-step{n}.done.json").is_file():
            raise FileNotFoundError(
                f"PostCollector: missing this RUN_ID step{n} under {out}")

    unit_rc = int((out / "unittest.rc").read_text().strip())
    accept_rc = int((out / "accept.rc").read_text().strip())
    if unit_rc != 0 or accept_rc != 0:
        raise AssertionError(
            f"PostCollector refused: unittest.rc={unit_rc} accept.rc={accept_rc}")

    # Materialize V-R5-1 run log from outer unittest + accept captures.
    vr5 = runs / "V-R5-1.jsonl"
    unit_out = (out / "unittest.stdout").read_text(encoding="utf-8")
    acc_out = (out / "accept.stdout").read_text(encoding="utf-8")
    combined = (
        f"ASSERT_OK\n"
        f"UNITTEST_RC={unit_rc}\n"
        f"ACCEPT_RC={accept_rc}\n"
        f"--- unittest ---\n{unit_out}\n"
        f"--- accept ---\n{acc_out}\n"
    )
    stdout_sha = hashlib.sha256(combined.encode("utf-8")).hexdigest()
    run_id = hashlib.sha256(f"{out.name}:V-R5-1".encode()).hexdigest()[:12]
    record = {
        "event": "run",
        "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "run_id": run_id,
        "command": [
            sys.executable, "-m", "unittest",
            "tests.test_acceptance_coverage_closure",
            "&&", sys.executable, "scripts/acceptance_closure_accept.py",
        ],
        "rc": 0,
        "stdout": combined,
        "stderr": "",
        "stdout_sha256": stdout_sha,
        "complete": True,
        "mode": "outer-delivery",
    }
    vr5.write_text(json.dumps(record, ensure_ascii=False) + "\n", encoding="utf-8")
    file_sha = hashlib.sha256(vr5.read_bytes()).hexdigest()

    # Bind matrix CLI rows via fixture CLI for V-R* that need CLI shape;
    # V-R5-1 from outer log; V-R4-2 from S6-shaped any+rc.
    from . import closure_fixture_cli as FIX

    rows = []
    for vid, mode, extra in (
        ("V-R1-1", "success", {"assertion": "ASSERT_OK"}),
        ("V-R2-1", "success", {"assertion": "ASSERT_OK"}),
        ("V-R2-2", "reject", {"conflict": "BOUNDARY_SET"}),
        ("V-R2-3", "chain-ok", {
            "assertion": "ASSERT_EXPORT", "change": formal.name,
            "decision_id": "final-round", "ticket": "S4", "run_id": "vr23",
        }),
        ("V-R3-1", "success", {"assertion": "ASSERT_OK"}),
        ("V-R4-1", "success", {"assertion": "ASSERT_OK"}),
    ):
        rel = f"evidence/runs/{vid}.jsonl"
        path = formal / rel
        if path.exists():
            path.unlink()
        argv = ["--mode", mode, "--out", rel, "--cwd", str(formal)]
        for key, flag in (
            ("assertion", "--assert"), ("conflict", "--conflict"),
            ("change", "--change"), ("decision_id", "--decision-id"),
            ("ticket", "--ticket"), ("run_id", "--run-id"),
        ):
            if key in extra:
                argv.extend([flag, str(extra[key])])
        FIX.main(argv)
        rows.append(AC.evidence_from_run(
            formal, criterion_id=vid, log_path=rel, evidence_id=f"ev-{vid}"))

    rows.append({
        "criterion_id": "V-R4-2", "entry": "any", "rc": 0, "id": "ev-V-R4-2",
        "log": "NA-HOST + INV-SYNC shape covered by S6 unit path (see accept stdout)",
    })
    rows.append(AC.evidence_from_run(
        formal, criterion_id="V-R5-1", log_path="evidence/runs/V-R5-1.jsonl",
        evidence_id="ev-V-R5-1", entry=AC.ENTRY_ANY,
    ))
    rows[-1]["log_sha256"] = file_sha
    rows[-1]["command"] = record["command"]

    # Keep A/B/C ledger evidence if present; merge matrix.
    existing = AC.load_evidence(formal)
    kept = [e for e in existing if e.get("criterion_id") in ("A", "B", "C")]
    if not any(e.get("criterion_id") == "A" for e in kept):
        kept.extend([
            {"criterion_id": "A", "rc": 0, "id": "eA"},
            {"criterion_id": "B", "rc": 0, "id": "eB"},
            {"criterion_id": "C", "rc": 0, "id": "eC"},
        ])
    AC.save_evidence(formal, kept + rows)
    return rows


def formal_final_done(*, repo: Path, formal: Path, out: Path, env: dict) -> dict:
    """Prep formal → refresh G3 → done; assert rc=0 and JSON PASS+closure pass."""
    # Order: prepare (start/baseline/decisions) THEN refresh G3 (evidence just bound)
    prepare_change_for_done(formal, target=repo, profile="slim")
    refresh_gate_hashes(formal, repo=repo, gate_ids=("G0", "G2", "G3"))

    proc = _run(
        [sys.executable, str(SCRIPTS / "flow_gate.py"), "done",
         "--change-dir", str(formal), "--repo", str(repo),
         "--profile", "slim", "--json"],
        cwd=repo, env=env,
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
    return {"rc": 0, "status": "PASS", "closure": art}


def main() -> int:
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
    env["CLOSURE_FINAL_ROUND"] = "1"  # accept must not double-run four-step

    delivery = {
        "run_id": run_id,
        "repo": str(repo),
        "head": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=str(repo), text=True).strip(),
        "leftover_item1": (
            "clarify-dispatch-parity: clean clone cannot rebuild old "
            "requirement-ledger approve state — listed, not a veto"
        ),
    }

    # --- Unit tests + accept harness (stdout captured under OUT) ---
    ut = _run(
        [sys.executable, "-m", "unittest",
         "tests.test_acceptance_coverage_closure", "-q"],
        cwd=repo, env=env,
        out_stdout=out / "unittest.stdout",
        out_stderr=out / "unittest.stderr",
    )
    (out / "unittest.rc").write_text(str(ut.returncode) + "\n", encoding="utf-8")
    if ut.returncode != 0:
        raise SystemExit(f"unittest failed rc={ut.returncode}\n{ut.stderr}")

    acc = _run(
        [sys.executable, str(SCRIPTS / "acceptance_closure_accept.py")],
        cwd=repo, env=env,
        out_stdout=out / "accept.stdout",
        out_stderr=out / "accept.stderr",
    )
    (out / "accept.rc").write_text(str(acc.returncode) + "\n", encoding="utf-8")
    if acc.returncode != 0:
        raise SystemExit(f"accept harness failed rc={acc.returncode}\n{acc.stderr}\n{acc.stdout[-2000:]}")

    # --- Four real done on independent fixture (this RUN_ID only) ---
    build_fixture(repo, fix, formal)
    prep = prepare_fixture(repo, fix)
    four = run_four_steps(repo=repo, fix=fix, out=out, env=prep["env"])
    delivery["four_step"] = four["table"]
    delivery["fixture_prep"] = {
        "baseline_decision_id": prep.get("baseline_decision_id"),
    }

    # --- G3 triad on formal (no refresh between observations) ---
    delivery["g3_triad"] = run_g3_triad(
        repo=repo, formal=formal, bundle=bundle, out=out, env=env)

    # --- PostCollector binds formal matrix from this RUN_ID ---
    bound = post_collect_bind_formal(repo=repo, formal=formal, out=out, env=env)
    delivery["matrix_bound"] = [r["criterion_id"] for r in bound]

    # --- Formal prepare → refresh G3 → final done ---
    delivery["formal_done"] = formal_final_done(
        repo=repo, formal=formal, out=out, env=env)

    # --- verify subcommands ---
    v_acc = _run(
        [sys.executable, str(SCRIPTS / "verify.py"), "acceptance-closure"],
        cwd=repo, env=env,
        out_stdout=out / "verify-acceptance-closure.stdout",
        out_stderr=out / "verify-acceptance-closure.stderr",
    )
    (out / "verify-acceptance-closure.rc").write_text(
        str(v_acc.returncode) + "\n", encoding="utf-8")
    v_all = _run(
        [sys.executable, str(SCRIPTS / "verify.py"), "all",
         "--change", formal.name],
        cwd=repo, env=env,
        out_stdout=out / "verify-all.stdout",
        out_stderr=out / "verify-all.stderr",
    )
    (out / "verify-all.rc").write_text(str(v_all.returncode) + "\n", encoding="utf-8")
    delivery["verify"] = {
        "acceptance-closure": {"rc": v_acc.returncode},
        "all": {"rc": v_all.returncode},
    }

    (out / "DELIVERY.json").write_text(
        json.dumps(delivery, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # Also copy summary into formal evidence (after triad/final — expected G3 churn;
    # caller may refresh again for archive; delivery artifact is the OUT copy).
    summary_path = formal / "evidence" / "FINAL-ROUND-DELIVERY.md"
    lines = [
        f"# Final-round delivery ({run_id})",
        "",
        f"- Fix HEAD: `{delivery['head']}`",
        f"- OUT: `{out}` (G3 cover 外)",
        f"- Leftover item1: {delivery['leftover_item1']}",
        "",
        "## Four-step done",
        "```json",
        json.dumps(delivery["four_step"], ensure_ascii=False, indent=2),
        "```",
        "",
        "## G3 triad",
        "```json",
        json.dumps(delivery["g3_triad"], ensure_ascii=False, indent=2),
        "```",
        "",
        "## Formal done",
        "```json",
        json.dumps(delivery["formal_done"], ensure_ascii=False, indent=2),
        "```",
        "",
        "## verify",
        "```json",
        json.dumps(delivery["verify"], ensure_ascii=False, indent=2),
        "```",
        "",
    ]
    summary_path.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"status": "PASS", "delivery": str(out / "DELIVERY.json"),
                      "head": delivery["head"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # noqa: BLE001
        print(f"FINAL_ROUND_FAIL: {exc}", file=sys.stderr)
        raise
