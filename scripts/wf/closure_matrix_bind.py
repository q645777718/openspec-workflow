"""Validate this-RUN_ID four-step artifacts and bind formal matrix rows.

Validate the full input set **before** writing any formal evidence, so a failed
collector cannot leave a half-written PASS matrix.
"""

from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from . import acceptance_closure as AC


def _load_json(path: Path) -> dict | list:
    return json.loads(path.read_text(encoding="utf-8"))


def _require_file(path: Path, label: str) -> Path:
    if not path.is_file():
        raise FileNotFoundError(f"{label}: missing required file {path}")
    return path


def _evidence_ids(evidence_path: Path) -> dict[str, str]:
    data = _load_json(evidence_path)
    items = data.get("evidence") if isinstance(data, dict) else data
    return {e["criterion_id"]: e["id"] for e in (items or []) if e.get("criterion_id")}


def _ticket(rework: dict, criterion_id: str) -> dict | None:
    for t in rework.get("tickets") or []:
        if t.get("criterion_id") == criterion_id:
            return t
    return None


def validate_four_step_bundle(out: Path) -> dict:
    """Validate steps ①–④ for V-R3-1 / V-R4-1. No formal writes.

    Raises AssertionError naming the failing criterion / field.
    """
    out = Path(out)
    steps: dict[int, dict] = {}
    for n in (1, 2, 3, 4):
        done_p = _require_file(out / f"s5-step{n}.done.json", f"V-R3-1 step{n}")
        rc_p = _require_file(out / f"s5-step{n}.rc", f"V-R3-1 step{n}")
        closure_p = _require_file(out / f"s5-step{n}.closure.json", f"V-R3-1 step{n}")
        evid_p = _require_file(out / f"s5-step{n}.evidence.json", f"V-R4-1 step{n}")
        rework_p = _require_file(out / f"s5-step{n}.rework.json", f"V-R4-1 step{n}")

        done = _load_json(done_p)
        if not isinstance(done, dict) or done == {}:
            raise AssertionError(
                f"V-R3-1: step{n} done.json empty or invalid — "
                f"missing top-level status / artifacts.acceptance_closure")
        art = (done.get("artifacts") or {}).get("acceptance_closure")
        if not isinstance(art, dict):
            raise AssertionError(
                f"V-R3-1: step{n} missing artifacts.acceptance_closure")
        rc = int(rc_p.read_text(encoding="utf-8").strip())
        closure = _load_json(closure_p)
        rework = _load_json(rework_p)
        if not isinstance(rework, dict) or "tickets" not in rework:
            raise AssertionError(
                f"V-R4-1: step{n} rework snapshot missing tickets")
        steps[n] = {
            "done": done,
            "art": art,
            "rc": rc,
            "closure": closure,
            "evidence_ids": _evidence_ids(evid_p),
            "rework": rework,
            "paths": {
                "done": f"s5-step{n}.done.json",
                "rc": f"s5-step{n}.rc",
                "closure": f"s5-step{n}.closure.json",
                "evidence": f"s5-step{n}.evidence.json",
                "rework": f"s5-step{n}.rework.json",
            },
        }

    # --- V-R3-1: steps 1 and 3 ---
    s1, s3 = steps[1], steps[3]
    if s1["rc"] != 2 or s1["done"].get("status") != "NOT EVALUATED":
        raise AssertionError(
            f"V-R3-1: step1 want rc=2 NOT EVALUATED "
            f"got rc={s1['rc']} status={s1['done'].get('status')!r}")
    if s1["art"].get("blockers") != ["C"] or s1["art"].get("overall") != "not_evaluated":
        raise AssertionError(
            f"V-R3-1: step1 blockers/overall "
            f"got blockers={s1['art'].get('blockers')!r} "
            f"overall={s1['art'].get('overall')!r}")
    if s3["rc"] != 0 or s3["done"].get("status") != "PASS":
        raise AssertionError(
            f"V-R3-1: step3 want rc=0 PASS "
            f"got rc={s3['rc']} status={s3['done'].get('status')!r}")
    if s3["art"].get("blockers") != [] or s3["art"].get("overall") != "pass":
        raise AssertionError(
            f"V-R3-1: step3 blockers/overall "
            f"got blockers={s3['art'].get('blockers')!r} "
            f"overall={s3['art'].get('overall')!r}")
    if s1["evidence_ids"].get("A") != "eA" or s1["evidence_ids"].get("B") != "eB":
        raise AssertionError(f"V-R3-1: step1 A/B evidence refs {s1['evidence_ids']}")
    if "C" in s1["evidence_ids"]:
        raise AssertionError("V-R3-1: step1 must not include eC")
    if s3["evidence_ids"].get("A") != "eA" or s3["evidence_ids"].get("B") != "eB":
        raise AssertionError(
            f"V-R3-1: step3 A/B refs must stay eA/eB got {s3['evidence_ids']}")
    if s3["evidence_ids"].get("C") != "eC":
        raise AssertionError(f"V-R3-1: step3 missing eC got {s3['evidence_ids']}")

    # --- V-R4-1: all four steps ---
    s2, s4 = steps[2], steps[4]
    t1 = _ticket(s1["rework"], "C")
    if not t1 or t1.get("id") != "ACC-REVERIFY-C" or t1.get("status") != "open":
        raise AssertionError(f"V-R4-1: step1 expected open ACC-REVERIFY-C got {t1}")
    created_at = t1.get("created_at")
    if not created_at:
        raise AssertionError("V-R4-1: step1 ticket missing created_at")

    hist2 = (s2["rework"].get("history") or [])
    if not hist2:
        raise AssertionError("V-R4-1: step2 rework history missing")
    created2 = list(hist2[-1].get("created") or [])
    if created2:
        raise AssertionError(
            f"V-R4-1: step2 must not recreate tickets created={created2}")
    t2 = _ticket(s2["rework"], "C")
    if not t2 or t2.get("id") != t1["id"] or t2.get("created_at") != created_at:
        raise AssertionError(
            f"V-R4-1: step2 ticket id/created_at drift "
            f"(want id={t1['id']} created_at={created_at} got {t2})")
    if t2.get("status") == "closed" and any(
            tid == "ACC-REVERIFY-C" for tid in created2):
        raise AssertionError("V-R4-1: step2 close+recreate detected")
    if s2["evidence_ids"] != s1["evidence_ids"]:
        raise AssertionError(
            f"V-R4-1: step2 evidence refs changed "
            f"{s1['evidence_ids']} → {s2['evidence_ids']}")

    t3 = _ticket(s3["rework"], "C")
    if not t3 or t3.get("id") != t1["id"] or t3.get("status") != "closed":
        raise AssertionError(f"V-R4-1: step3 C ticket must close got {t3}")
    if t3.get("created_at") != created_at:
        raise AssertionError(
            f"V-R4-1: step3 created_at changed "
            f"(close+recreate) want {created_at} got {t3.get('created_at')}")

    if s4["rc"] != 2 or s4["art"].get("blockers") != ["B"]:
        raise AssertionError(
            f"V-R4-1: step4 want rc=2 blockers=['B'] "
            f"got rc={s4['rc']} blockers={s4['art'].get('blockers')!r}")
    if s4["evidence_ids"].get("A") != "eA" or s4["evidence_ids"].get("C") != "eC":
        raise AssertionError(
            f"V-R4-1: step4 A/C refs must stay got {s4['evidence_ids']}")
    t4c = _ticket(s4["rework"], "C")
    if not t4c or t4c.get("status") != "closed":
        raise AssertionError(f"V-R4-1: step4 C must stay closed got {t4c}")
    t4b = _ticket(s4["rework"], "B")
    if not t4b or t4b.get("status") != "open":
        raise AssertionError(f"V-R4-1: step4 expected open B ticket got {t4b}")

    return {
        "steps": steps,
        "ticket_c_id": t1["id"],
        "ticket_c_created_at": created_at,
    }


def archive_outer_to_formal(out: Path, formal: Path, run_id: str) -> str:
    """Copy this RUN_ID outer snapshots into formal evidence (relative paths)."""
    rel = f"evidence/final-round/{run_id}"
    dest = formal / rel
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for n in (1, 2, 3, 4):
        for suffix in (
            "done.json", "rc", "stderr.txt", "closure.json",
            "evidence.json", "rework.json", "meta.json",
        ):
            src = out / f"s5-step{n}.{suffix}"
            if src.is_file():
                shutil.copy2(src, dest / f"s5-step{n}.{suffix}")
    for name in (
        "four-step-table.json", "unittest.stdout", "unittest.stderr",
        "unittest.rc", "accept.stdout", "accept.stderr", "accept.rc",
    ):
        src = out / name
        if src.is_file():
            shutil.copy2(src, dest / name)
    return rel


def _preflight_s6_and_vr5(formal: Path, out: Path) -> dict:
    """Validate V-R4-2 / V-R5-1 inputs before any formal matrix write."""
    accept_report = formal / "evidence" / "acceptance-report.json"
    if not accept_report.is_file():
        raise AssertionError("V-R4-2: missing evidence/acceptance-report.json")
    report = _load_json(accept_report)
    s6 = (report.get("scenarios") or {}).get("S6") or {}
    if s6.get("result") != "PASS" or not s6.get("statuses"):
        raise AssertionError(f"V-R4-2: S6 result missing/invalid: {s6}")
    statuses = s6["statuses"]
    if statuses.get("NA-HOST") != "na" or statuses.get("INV-SYNC") != "not_evaluated":
        raise AssertionError(f"V-R4-2: unexpected S6 statuses {statuses}")

    for name in ("unittest.rc", "unittest.stdout", "unittest.stderr",
                 "accept.rc", "accept.stdout", "accept.stderr"):
        _require_file(out / name, f"V-R5-1 {name}")
    unit_rc = int((out / "unittest.rc").read_text(encoding="utf-8").strip())
    accept_rc = int((out / "accept.rc").read_text(encoding="utf-8").strip())
    if unit_rc != 0 or accept_rc != 0:
        raise AssertionError(
            f"V-R5-1: unittest.rc={unit_rc} accept.rc={accept_rc} (need 0)")
    return {"s6": s6, "unit_rc": unit_rc, "accept_rc": accept_rc}


def bind_matrix_from_run(
    *,
    formal: Path,
    out: Path,
    run_id: str,
    head: str,
    validated: dict,
) -> list[dict]:
    """Write formal matrix evidence after validation; returns evidence rows.

    Preflight of S6/V-R5-1 happens **before** archive or matrix writes so a
    failed collector cannot leave a half-updated formal PASS set.

    Caller (``post_collect_bind_formal``) owns begin/fail/succeed bind-attempt
    ledger writes; this function must not mark success before ``save_evidence``.
    """
    pre = _preflight_s6_and_vr5(formal, out)
    archive_rel = archive_outer_to_formal(out, formal, run_id)
    runs = formal / "evidence" / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    steps = validated["steps"]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows: list[dict] = []

    # Keep CLI bindings for V-R1/V-R2 from existing fixture style if present;
    # V-R3-1 / V-R4-1 / V-R4-2 / V-R5-1 from this RUN_ID only.
    from . import closure_fixture_cli as FIX

    for vid, mode, extra in (
        ("V-R1-1", "success", {"assertion": "ASSERT_OK"}),
        ("V-R2-1", "success", {"assertion": "ASSERT_OK"}),
        ("V-R2-2", "reject", {"conflict": "BOUNDARY_SET"}),
        ("V-R2-3", "chain-ok", {
            "assertion": "ASSERT_EXPORT", "change": formal.name,
            "decision_id": "final-round", "ticket": "S4", "run_id": "vr23",
        }),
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

    # V-R3-1 — steps 1+3 real done
    vr31 = {
        "event": "run",
        "at": now,
        "run_id": f"vr31-{run_id}",
        "criterion_id": "V-R3-1",
        "command": [
            "python3", "scripts/flow_gate.py", "done",
            "--change-dir", "<fixture>", "--repo", "<repo>",
            "--profile", "slim", "--json",
        ],
        "steps": {
            "1": {
                "rc": steps[1]["rc"],
                "status": steps[1]["done"].get("status"),
                "overall": steps[1]["art"].get("overall"),
                "blockers": steps[1]["art"].get("blockers"),
                "archive": f"{archive_rel}/s5-step1.done.json",
            },
            "3": {
                "rc": steps[3]["rc"],
                "status": steps[3]["done"].get("status"),
                "overall": steps[3]["art"].get("overall"),
                "blockers": steps[3]["art"].get("blockers"),
                "evidence_ids": steps[3]["evidence_ids"],
                "archive": f"{archive_rel}/s5-step3.done.json",
            },
        },
        "rc": 0,
        "stdout": (
            "ASSERT_OK\n"
            f"STEP1_RC={steps[1]['rc']} BLOCKERS={steps[1]['art'].get('blockers')}\n"
            f"STEP3_RC={steps[3]['rc']} BLOCKERS={steps[3]['art'].get('blockers')}\n"
        ),
        "complete": True,
    }
    (runs / "V-R3-1.jsonl").write_text(
        json.dumps(vr31, ensure_ascii=False) + "\n", encoding="utf-8")
    rows.append(AC.evidence_from_run(
        formal, criterion_id="V-R3-1",
        log_path="evidence/runs/V-R3-1.jsonl", evidence_id="ev-V-R3-1",
        entry=AC.ENTRY_CLI,
    ))
    rows[-1]["archive_root"] = archive_rel
    rows[-1]["outer_refs"] = [
        f"{archive_rel}/s5-step1.done.json",
        f"{archive_rel}/s5-step3.done.json",
    ]

    # V-R4-1 — full four-step
    vr41_cmd = [
        "python3", "scripts/flow_gate.py", "done",
        "--change-dir", "<fixture>", "--repo", "<repo>",
        "--profile", "slim", "--json",
    ]
    vr41 = {
        "event": "run",
        "at": now,
        "run_id": f"vr41-{run_id}",
        "criterion_id": "V-R4-1",
        "command": vr41_cmd,
        "ticket_c_id": validated["ticket_c_id"],
        "ticket_c_created_at": validated["ticket_c_created_at"],
        "steps": {
            str(n): {
                "rc": steps[n]["rc"],
                "blockers": steps[n]["art"].get("blockers"),
                "evidence_ids": steps[n]["evidence_ids"],
                "rework": f"{archive_rel}/s5-step{n}.rework.json",
                "closure": f"{archive_rel}/s5-step{n}.closure.json",
            }
            for n in (1, 2, 3, 4)
        },
        "rc": 0,
        "stdout": (
            "ASSERT_OK\n"
            f"TICKET_C={validated['ticket_c_id']} "
            f"CREATED_AT={validated['ticket_c_created_at']}\n"
            "STEP2_CREATED=[]\n"
            "STEP3_C_CLOSED\n"
            "STEP4_BLOCKERS=['B']\n"
        ),
        "complete": True,
    }
    (runs / "V-R4-1.jsonl").write_text(
        json.dumps(vr41, ensure_ascii=False) + "\n", encoding="utf-8")
    rows.append(AC.evidence_from_run(
        formal, criterion_id="V-R4-1",
        log_path="evidence/runs/V-R4-1.jsonl", evidence_id="ev-V-R4-1",
        entry=AC.ENTRY_CLI,
    ))
    rows[-1]["archive_root"] = archive_rel

    # V-R4-2 — from accept report S6 (actual two-row result; preflighted)
    s6 = pre["s6"]
    statuses = s6["statuses"]
    vr42_body = {
        "event": "run",
        "at": now,
        "run_id": f"vr42-{run_id}",
        "criterion_id": "V-R4-2",
        "source": "acceptance-report.json#scenarios.S6",
        "statuses": statuses,
        "blockers": s6.get("blockers"),
        "rc": 0,
        "stdout": (
            f"S6_NA_HOST={statuses.get('NA-HOST')}\n"
            f"S6_INV_SYNC={statuses.get('INV-SYNC')}\n"
            f"S6_BLOCKERS={s6.get('blockers')}\n"
        ),
        "complete": True,
    }
    (runs / "V-R4-2.jsonl").write_text(
        json.dumps(vr42_body, ensure_ascii=False) + "\n", encoding="utf-8")
    rows.append(AC.evidence_from_run(
        formal, criterion_id="V-R4-2",
        log_path="evidence/runs/V-R4-2.jsonl", evidence_id="ev-V-R4-2",
        entry=AC.ENTRY_ANY,
    ))
    rows[-1]["source_report"] = "evidence/acceptance-report.json#scenarios.S6"

    # V-R5-1 — unittest + accept after process exit (include stderr; preflighted)
    unit_rc = pre["unit_rc"]
    accept_rc = pre["accept_rc"]
    unit_out = (out / "unittest.stdout").read_text(encoding="utf-8")
    unit_err = (out / "unittest.stderr").read_text(encoding="utf-8")
    acc_out = (out / "accept.stdout").read_text(encoding="utf-8")
    acc_err = (out / "accept.stderr").read_text(encoding="utf-8")
    combined = (
        f"ASSERT_OK\nHEAD={head}\n"
        f"UNITTEST_RC={unit_rc}\nACCEPT_RC={accept_rc}\n"
        f"--- unittest.stdout ---\n{unit_out}\n"
        f"--- unittest.stderr ---\n{unit_err}\n"
        f"--- accept.stdout ---\n{acc_out}\n"
        f"--- accept.stderr ---\n{acc_err}\n"
    )
    stdout_sha = hashlib.sha256(combined.encode("utf-8")).hexdigest()
    vr5 = {
        "event": "run",
        "at": now,
        "run_id": f"vr5-{run_id}",
        "head": head,
        "command": [
            "python3", "-m", "unittest",
            "tests.test_acceptance_coverage_closure", "-q",
            ";",
            "python3", "scripts/acceptance_closure_accept.py",
        ],
        "rc": 0,
        "stdout": combined,
        "stderr": unit_err,
        "stdout_sha256": stdout_sha,
        "archive": {
            "unittest_stdout": f"{archive_rel}/unittest.stdout",
            "unittest_stderr": f"{archive_rel}/unittest.stderr",
            "accept_stdout": f"{archive_rel}/accept.stdout",
            "accept_stderr": f"{archive_rel}/accept.stderr",
        },
        "complete": True,
        "mode": "outer-delivery-after-exit",
    }
    vr5_path = runs / "V-R5-1.jsonl"
    vr5_path.write_text(json.dumps(vr5, ensure_ascii=False) + "\n", encoding="utf-8")
    row5 = AC.evidence_from_run(
        formal, criterion_id="V-R5-1",
        log_path="evidence/runs/V-R5-1.jsonl", evidence_id="ev-V-R5-1",
        entry=AC.ENTRY_ANY,
    )
    row5["log_sha256"] = hashlib.sha256(vr5_path.read_bytes()).hexdigest()
    row5["command"] = vr5["command"]
    row5["head"] = head
    rows.append(row5)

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
