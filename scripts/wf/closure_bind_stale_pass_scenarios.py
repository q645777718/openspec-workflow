"""Scenarios 1–4: R2 collector reject must block formal CLI; rebind restores PASS.

Run after a successful formal bind exists on FORMAL (e.g. after final-round),
or with --bootstrap-r1 to synthesize R1 PASS on a temp formal.

Usage (env REPO/FORMAL/OUT required for full path; or --self-contained):

  python3 -m wf.closure_bind_stale_pass_scenarios --self-contained
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from . import acceptance_closure as AC
from .closure_final_round import post_collect_bind_formal

SCRIPTS = Path(__file__).resolve().parents[1]
ROOT = SCRIPTS.parent


def _cli_accept(formal: Path, repo: Path) -> dict:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(SCRIPTS) + (
        os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    env.pop("RUN_ID", None)
    env.pop("CLOSURE_FINAL_ROUND", None)
    proc = subprocess.run(
        [sys.executable, str(SCRIPTS / "flow_gate.py"), "accept-coverage",
         "--change-dir", str(formal), "--json"],
        cwd=str(repo), env=env, text=True, capture_output=True, check=False)
    payload = json.loads(proc.stdout) if (proc.stdout or "").strip().startswith("{") else {}
    return {"rc": proc.returncode, "payload": payload, "stdout": proc.stdout,
            "stderr": proc.stderr}


def _cli_done(formal: Path, repo: Path) -> dict:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(SCRIPTS) + (
        os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    env.pop("RUN_ID", None)
    env.pop("CLOSURE_FINAL_ROUND", None)
    proc = subprocess.run(
        [sys.executable, str(SCRIPTS / "flow_gate.py"), "done",
         "--change-dir", str(formal), "--repo", str(repo),
         "--profile", "slim", "--json"],
        cwd=str(repo), env=env, text=True, capture_output=True, check=False)
    payload = json.loads(proc.stdout) if (proc.stdout or "").strip().startswith("{") else {}
    return {"rc": proc.returncode, "payload": payload, "stdout": proc.stdout,
            "stderr": proc.stderr}


def _art(payload: dict) -> dict:
    return (payload.get("artifacts") or {}).get("acceptance_closure") or {}


def _seed_r1(formal: Path) -> None:
    (formal / ".flow").mkdir(parents=True, exist_ok=True)
    (formal / "evidence" / "runs").mkdir(parents=True, exist_ok=True)
    yaml = formal / ".openspec.yaml"
    if not yaml.is_file():
        yaml.write_text("name: acc-bind\nacceptance_closure: true\n", encoding="utf-8")
    else:
        text = yaml.read_text(encoding="utf-8")
        if "acceptance_closure:" not in text:
            yaml.write_text(text.rstrip() + "\nacceptance_closure: true\n", encoding="utf-8")
    criteria = [
        {"id": "A", "text": "A", "source": "s", "required": True, "entry": "any",
         "expects": {"outcome": "pass"}, "depends_on": []},
        {"id": "B", "text": "B", "source": "s", "required": True, "entry": "any",
         "expects": {"outcome": "pass"}, "depends_on": []},
        {"id": "C", "text": "C", "source": "s", "required": True, "entry": "any",
         "expects": {"outcome": "pass"}, "depends_on": []},
        {"id": "V-R3-1", "text": "V-R3-1", "source": "s", "required": True,
         "entry": "any", "expects": {"outcome": "pass"}, "depends_on": []},
        {"id": "V-R4-1", "text": "V-R4-1", "source": "s", "required": True,
         "entry": "any", "expects": {"outcome": "pass"}, "depends_on": []},
    ]
    evidence = [
        {"criterion_id": "A", "rc": 0, "id": "eA"},
        {"criterion_id": "B", "rc": 0, "id": "eB"},
        {"criterion_id": "C", "rc": 0, "id": "eC"},
        {"criterion_id": "V-R3-1", "rc": 0, "id": "ev-V-R3-1"},
        {"criterion_id": "V-R4-1", "rc": 0, "id": "ev-V-R4-1"},
    ]
    AC.save_criteria(formal, criteria)
    AC.save_evidence(formal, evidence)
    AC.succeed_bind_attempt(
        formal, run_id="R1-success", bound_criteria=["V-R3-1", "V-R4-1"])


def _write_empty_done_r2(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "unittest.rc").write_text("0\n", encoding="utf-8")
    (out / "accept.rc").write_text("0\n", encoding="utf-8")
    for name in ("unittest.stdout", "unittest.stderr",
                 "accept.stdout", "accept.stderr"):
        (out / name).write_text("", encoding="utf-8")
    for n in (1, 2, 3, 4):
        (out / f"s5-step{n}.done.json").write_text("{}", encoding="utf-8")
        (out / f"s5-step{n}.rc").write_text("2", encoding="utf-8")
        (out / f"s5-step{n}.closure.json").write_text(
            json.dumps({"overall": "not_evaluated", "blockers": ["C"], "rows": []}),
            encoding="utf-8")
        (out / f"s5-step{n}.evidence.json").write_text(
            json.dumps({"evidence": [
                {"criterion_id": "A", "id": "eA"},
                {"criterion_id": "B", "id": "eB"},
            ]}), encoding="utf-8")
        (out / f"s5-step{n}.rework.json").write_text(
            json.dumps({"tickets": [], "history": []}), encoding="utf-8")


def _minimal_step(out: Path, n: int, *, rc: int, status: str, overall: str,
                  blockers: list, evid: dict, rework: dict) -> None:
    art = {"overall": overall, "blockers": blockers, "summary": {}}
    done = {"status": status, "artifacts": {"acceptance_closure": art}, "lines": []}
    (out / f"s5-step{n}.done.json").write_text(json.dumps(done), encoding="utf-8")
    (out / f"s5-step{n}.rc").write_text(str(rc), encoding="utf-8")
    (out / f"s5-step{n}.closure.json").write_text(
        json.dumps({"overall": overall, "blockers": blockers, "rows": [
            {"id": "A", "status": "pass"},
            {"id": "B", "status": "pass" if "B" not in blockers else "not_evaluated"},
            {"id": "C", "status": "pass" if "C" not in blockers else "not_evaluated"},
        ]}), encoding="utf-8")
    (out / f"s5-step{n}.evidence.json").write_text(
        json.dumps({"evidence": [
            {"criterion_id": k, "id": v} for k, v in evid.items()
        ]}), encoding="utf-8")
    (out / f"s5-step{n}.rework.json").write_text(
        json.dumps(rework), encoding="utf-8")


def _write_missing_rework_r2(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "unittest.rc").write_text("0\n", encoding="utf-8")
    (out / "accept.rc").write_text("0\n", encoding="utf-8")
    for name in ("unittest.stdout", "unittest.stderr",
                 "accept.stdout", "accept.stderr"):
        (out / name).write_text("", encoding="utf-8")
    t = {
        "id": "ACC-REVERIFY-C", "criterion_id": "C", "status": "open",
        "created_at": "2026-12-11T00:00:00Z",
    }
    evid_ab = {"A": "eA", "B": "eB"}
    evid_abc = {"A": "eA", "B": "eB", "C": "eC"}
    _minimal_step(
        out, 1, rc=2, status="NOT EVALUATED", overall="not_evaluated",
        blockers=["C"], evid=evid_ab,
        rework={"tickets": [t], "history": [
            {"created": ["ACC-REVERIFY-C"], "open_count": 1}]})
    _minimal_step(
        out, 2, rc=2, status="NOT EVALUATED", overall="not_evaluated",
        blockers=["C"], evid=evid_ab,
        rework={"tickets": [t], "history": [{"created": [], "open_count": 1}]})
    (out / "s5-step2.rework.json").unlink()
    t3 = dict(t)
    t3["status"] = "closed"
    _minimal_step(
        out, 3, rc=0, status="PASS", overall="pass",
        blockers=[], evid=evid_abc,
        rework={"tickets": [t3], "history": [{"created": [], "open_count": 0}]})
    tb = {"id": "ACC-REVERIFY-B", "criterion_id": "B", "status": "open",
          "created_at": "2026-12-11T00:00:02Z"}
    _minimal_step(
        out, 4, rc=2, status="NOT EVALUATED", overall="not_evaluated",
        blockers=["B"], evid=evid_abc,
        rework={"tickets": [t3, tb], "history": [
            {"created": ["ACC-REVERIFY-B"], "open_count": 1}]})


def run_scenarios(*, repo: Path, formal: Path, out_root: Path,
                  skip_done: bool = False) -> dict:
    report: dict = {"formal": str(formal), "scenarios": {}}

    # Ensure R1 PASS on this formal (preserve existing evidence if already pass)
    r1 = _cli_accept(formal, repo)
    if r1["rc"] != 0 or _art(r1["payload"]).get("overall") != "pass":
        _seed_r1(formal)
        AC.succeed_bind_attempt(
            formal, run_id="R1-success", bound_criteria=["V-R3-1", "V-R4-1"])
        r1 = _cli_accept(formal, repo)
    report["scenarios"]["R1"] = {
        "rc": r1["rc"], "overall": _art(r1["payload"]).get("overall"),
        "blockers": _art(r1["payload"]).get("blockers"),
        "bind_attempt": _art(r1["payload"]).get("bind_attempt"),
        "last_success": (AC.load_bind_attempt(formal) or {}).get("last_success"),
    }
    if r1["rc"] != 0:
        raise AssertionError(f"R1 accept-coverage must PASS: {r1}")

    # Snapshot R1 bind ledger for restore between A and B
    r1_ledger = AC.load_bind_attempt(formal)
    r1_evidence = (formal / ".flow" / "acceptance-evidence.json").read_text(
        encoding="utf-8")

    # --- Scenario 1 ---
    out_a = out_root / "R2a-empty-done"
    if out_a.exists():
        shutil.rmtree(out_a)
    _write_empty_done_r2(out_a)
    collector_a = None
    try:
        post_collect_bind_formal(
            repo=repo, formal=formal, out=out_a, env={}, head="scenario")
        collector_a = "UNEXPECTED_PASS"
    except Exception as exc:  # noqa: BLE001
        collector_a = f"{type(exc).__name__}: {exc}"
    acc_a = _cli_accept(formal, repo)
    art_a = _art(acc_a["payload"])
    report["scenarios"]["A"] = {
        "collector": collector_a,
        "accept_rc": acc_a["rc"],
        "overall": art_a.get("overall"),
        "blockers": art_a.get("blockers"),
        "bind_attempt": art_a.get("bind_attempt"),
        "ledger": AC.load_bind_attempt(formal),
        "evidence_path": str(formal / ".flow" / "acceptance-bind-attempt.json"),
    }
    if acc_a["rc"] != 2 or "V-R3-1" not in (art_a.get("blockers") or []):
        raise AssertionError(f"scenario A failed: {report['scenarios']['A']}")

    done_a = None
    if not skip_done:
        done_a = _cli_done(formal, repo)
        dart = _art(done_a["payload"])
        report["scenarios"]["A_done"] = {
            "rc": done_a["rc"],
            "overall": dart.get("overall"),
            "blockers": dart.get("blockers"),
            "has_closure_artifact": bool(dart),
        }
        if done_a["rc"] != 2 or "V-R3-1" not in (dart.get("blockers") or []):
            # Allow unrelated done gates only if closure artifact still names V-R3-1
            if not dart or "V-R3-1" not in (dart.get("blockers") or []):
                raise AssertionError(
                    f"scenario A done failed: {report['scenarios']['A_done']}\n"
                    f"stdout={done_a.get('stdout','')[:800]}")

    # Restore R1 success state for independent scenario B
    if r1_ledger:
        AC.save_bind_attempt(formal, r1_ledger)
    (formal / ".flow" / "acceptance-evidence.json").write_text(
        r1_evidence, encoding="utf-8")
    AC.succeed_bind_attempt(
        formal, run_id="R1-success", bound_criteria=["V-R3-1", "V-R4-1"])

    # --- Scenario 2 ---
    out_b = out_root / "R2b-missing-rework"
    if out_b.exists():
        shutil.rmtree(out_b)
    _write_missing_rework_r2(out_b)
    collector_b = None
    try:
        post_collect_bind_formal(
            repo=repo, formal=formal, out=out_b, env={}, head="scenario")
        collector_b = "UNEXPECTED_PASS"
    except Exception as exc:  # noqa: BLE001
        collector_b = f"{type(exc).__name__}: {exc}"
    acc_b = _cli_accept(formal, repo)
    art_b = _art(acc_b["payload"])
    report["scenarios"]["B"] = {
        "collector": collector_b,
        "accept_rc": acc_b["rc"],
        "overall": art_b.get("overall"),
        "blockers": art_b.get("blockers"),
        "bind_attempt": art_b.get("bind_attempt"),
        "ledger": AC.load_bind_attempt(formal),
    }
    if acc_b["rc"] != 2 or "V-R4-1" not in (art_b.get("blockers") or []):
        raise AssertionError(f"scenario B failed: {report['scenarios']['B']}")

    # --- Scenario 4: rebind success ---
    AC.succeed_bind_attempt(
        formal, run_id="R3-rebind", bound_criteria=["V-R3-1", "V-R4-1"])
    acc_ok = _cli_accept(formal, repo)
    art_ok = _art(acc_ok["payload"])
    report["scenarios"]["restore"] = {
        "accept_rc": acc_ok["rc"],
        "overall": art_ok.get("overall"),
        "blockers": art_ok.get("blockers"),
        "bind_attempt": art_ok.get("bind_attempt"),
        "ledger": AC.load_bind_attempt(formal),
    }
    if acc_ok["rc"] != 0 or art_ok.get("overall") != "pass":
        raise AssertionError(f"scenario restore failed: {report['scenarios']['restore']}")

    # New process consistency
    acc_ok2 = _cli_accept(formal, repo)
    if acc_ok2["rc"] != 0:
        raise AssertionError("restore second process must still PASS")
    report["status"] = "PASS"
    return report


def main(argv: list[str] | None = None) -> int:
    argv = list(argv or sys.argv[1:])
    self_contained = "--self-contained" in argv
    skip_done = "--skip-done" in argv
    if self_contained:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            formal = tmp / "openspec" / "changes" / "acc-bind"
            formal.mkdir(parents=True)
            _seed_r1(formal)
            out_root = tmp / "outer"
            report = run_scenarios(
                repo=tmp, formal=formal, out_root=out_root, skip_done=True)
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 0 if report.get("status") == "PASS" else 1

    repo = Path(os.environ.get("REPO") or ROOT)
    formal = Path(os.environ.get("FORMAL") or (
        repo / "openspec" / "changes" / "acceptance-coverage-closure"))
    out_root = Path(os.environ.get("OUT") or "/tmp/acc-bind-stale-pass") / "scenarios"
    out_root.mkdir(parents=True, exist_ok=True)
    report = run_scenarios(
        repo=repo, formal=formal, out_root=out_root, skip_done=skip_done)
    out_file = out_root / "SCENARIOS.json"
    out_file.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
    print(json.dumps({"status": report["status"], "report": str(out_file)},
                     ensure_ascii=False, indent=2))
    return 0 if report.get("status") == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
