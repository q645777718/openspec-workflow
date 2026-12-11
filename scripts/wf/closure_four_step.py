"""Independent business-fixture: four real ``flow_gate done`` runs.

Exit contract (flow_gate emit):
  steps 1,2,4 → process rc=2, closure overall=not_evaluated
  step 3       → process rc=0, closure overall=pass
  blockers     → ["C"], ["C"], [], ["B"] exactly

Outer collection must land outside the formal change G3 cover set
(``evidence/**``). Required snapshots missing ⇒ hard error.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from . import acceptance_closure as AC
from .closure_done_prep import prepare_change_for_done, refresh_gate_hashes

SCRIPTS = Path(__file__).resolve().parents[1]


def _crit(cid: str, *, depends_on=None):
    return {
        "id": cid,
        "text": cid,
        "source": f"four-step-fixture#{cid}",
        "source_excerpt": cid,
        "required": True,
        "entry": "any",
        "expects": {"outcome": "pass"},
        "depends_on": depends_on or [f"input:{cid}"],
        "na_reason": None,
    }


def _require(path: Path, label: str) -> Path:
    if not path.is_file():
        raise FileNotFoundError(f"required snapshot missing ({label}): {path}")
    return path


def _strip_validation_matrix(spec_text: str) -> str:
    lines = spec_text.splitlines(keepends=True)
    out = []
    skipping = False
    for line in lines:
        if line.startswith("## Validation Matrix"):
            skipping = True
            continue
        if skipping and line.startswith("## "):
            skipping = False
        if not skipping:
            out.append(line)
    return "".join(out)


def build_fixture(repo: Path, fix: Path, formal: Path) -> Path:
    """Create independent fixture change (no Validation Matrix → A/B/C only)."""
    if fix.exists():
        shutil.rmtree(fix)
    shutil.copytree(
        formal, fix,
        ignore=shutil.ignore_patterns(
            ".flow", ".decisions", ".openspec", "__pycache__",
            "acceptance-coverage-closure-provenance-fix.bundle",
        ),
    )
    # Drop matrix so blockers can be exactly one id.
    for spec in (fix / "specs").rglob("spec.md"):
        spec.write_text(_strip_validation_matrix(spec.read_text(encoding="utf-8")),
                        encoding="utf-8")
    yaml = fix / ".openspec.yaml"
    text = yaml.read_text(encoding="utf-8") if yaml.is_file() else ""
    if "acceptance_closure:" not in text:
        text += "\nacceptance_closure: true\n"
    if not text.startswith("name:"):
        text = "name: acc-closure-fixture\n" + text
    else:
        text = text.replace(
            "name: acceptance-coverage-closure", "name: acc-closure-fixture", 1)
    yaml.write_text(text, encoding="utf-8")

    # Rewrite workpad change name line if present.
    workpad = fix / "workpad.md"
    if workpad.is_file():
        wp = workpad.read_text(encoding="utf-8")
        wp = wp.replace("change=acceptance-coverage-closure",
                        "change=acc-closure-fixture")
        workpad.write_text(wp, encoding="utf-8")

    (fix / ".flow").mkdir(parents=True, exist_ok=True)
    (fix / "evidence" / "runs").mkdir(parents=True, exist_ok=True)

    AC.save_criteria(fix, [
        _crit("A"), _crit("B"), _crit("C"),
    ])
    AC.save_evidence(fix, [
        {"criterion_id": "A", "rc": 0, "id": "eA",
         "fingerprints": {"input:A": "a1"}},
        {"criterion_id": "B", "rc": 0, "id": "eB",
         "fingerprints": {"input:B": "b1"}},
    ])
    AC.save_live_fingerprints(fix, {
        "input:A": "a1", "input:B": "b1", "input:C": "c0",
    })
    return fix


def prepare_fixture(repo: Path, fix: Path) -> dict:
    prep = prepare_change_for_done(fix, target=repo, profile="slim")
    refresh_gate_hashes(fix, repo=repo, gate_ids=("G0", "G2", "G3"))
    return prep


def _run_done(repo: Path, fix: Path, env: dict) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "flow_gate.py"), "done",
         "--change-dir", str(fix), "--repo", str(repo),
         "--profile", "slim", "--json"],
        cwd=str(repo), env=env, text=True, capture_output=True, check=False,
    )


def _save_step(out: Path, n: int, proc: subprocess.CompletedProcess,
               fix: Path, repo: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    done_path = out / f"s5-step{n}.done.json"
    stderr_path = out / f"s5-step{n}.stderr.txt"
    rc_path = out / f"s5-step{n}.rc"
    done_path.write_text(proc.stdout or "", encoding="utf-8")
    stderr_path.write_text(proc.stderr or "", encoding="utf-8")
    rc_path.write_text(str(proc.returncode), encoding="utf-8")

    rework_src = fix / ".flow" / "acceptance-rework.json"
    evid_src = fix / ".flow" / "acceptance-evidence.json"
    closure_src = fix / ".flow" / "acceptance-closure.json"
    _require(rework_src, f"step{n} rework")
    _require(evid_src, f"step{n} evidence")
    _require(closure_src, f"step{n} closure matrix")
    shutil.copy2(rework_src, out / f"s5-step{n}.rework.json")
    shutil.copy2(evid_src, out / f"s5-step{n}.evidence.json")
    shutil.copy2(closure_src, out / f"s5-step{n}.closure.json")

    meta = {
        "argv": [
            "flow_gate.py", "done",
            "--change-dir", str(fix), "--repo", str(repo),
            "--profile", "slim", "--json",
        ],
        "cwd": str(repo),
        "rc": proc.returncode,
    }
    (out / f"s5-step{n}.meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if not (proc.stdout or "").strip().startswith("{"):
        raise AssertionError(
            f"step{n}: done did not emit JSON\nstdout={proc.stdout!r}\n"
            f"stderr={proc.stderr!r}")
    payload = json.loads(proc.stdout)
    art = (payload.get("artifacts") or {}).get("acceptance_closure")
    if art is None:
        raise AssertionError(
            f"step{n}: done did not reach acceptance_closure: {payload}")
    return {"payload": payload, "art": art, "rework": json.loads(
        rework_src.read_text(encoding="utf-8"))}


def _evidence_ids(path: Path) -> dict[str, str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    items = data.get("evidence") if isinstance(data, dict) else data
    return {e["criterion_id"]: e["id"] for e in items or []}


def _ticket(rework: dict, criterion_id: str):
    for t in rework.get("tickets") or []:
        if t.get("criterion_id") == criterion_id:
            return t
    return None


def _enrich_art_from_closure(snap: dict, closure_path: Path) -> None:
    """done JSON artifacts omit rows; merge from persisted acceptance-closure.json."""
    closure = json.loads(closure_path.read_text(encoding="utf-8"))
    rows = closure.get("rows") or []
    snap["art"] = {
        **snap["art"],
        "rows": rows,
        "overall": snap["art"].get("overall") or closure.get("overall"),
        "blockers": snap["art"].get("blockers")
        if snap["art"].get("blockers") is not None
        else closure.get("blockers"),
    }


def _assert_step(n: int, *, expect_rc: int, expect_overall: str,
                 expect_blockers: list, expect_rows: dict,
                 snap: dict,
                 ticket_c_id: str | None = None,
                 ticket_c_created_at: str | None = None,
                 expect_created: list | None = None,
                 expect_c_status: str | None = None,
                 expect_b_open: bool | None = None) -> None:
    payload = snap["payload"]
    art = snap["art"]
    rework = snap["rework"]
    if payload.get("status") == "FAIL" and expect_rc == 2:
        raise AssertionError(
            f"step{n}: got FAIL (rc=1); other gates blocked before "
            f"closure NE. lines={payload.get('lines')}")
    status = payload.get("status")
    if expect_rc == 0 and status != "PASS":
        raise AssertionError(
            f"step{n}: want PASS got status={status} lines={payload.get('lines')}")
    if expect_rc == 2 and status != "NOT EVALUATED":
        raise AssertionError(
            f"step{n}: want NOT EVALUATED (rc=2) got status={status!r} "
            f"lines={payload.get('lines')}")
    if art.get("overall") != expect_overall:
        raise AssertionError(
            f"step{n}: overall want {expect_overall!r} got {art.get('overall')!r}")
    if art.get("blockers") != expect_blockers:
        raise AssertionError(
            f"step{n}: blockers want {expect_blockers!r} got {art.get('blockers')!r}")

    rows = art.get("rows")
    if not rows:
        raise AssertionError(f"step{n}: closure matrix missing rows")
    by = {r["id"]: r["status"] for r in rows}
    for cid, want in expect_rows.items():
        if by.get(cid) != want:
            raise AssertionError(
                f"step{n}: row {cid} want {want!r} got {by.get(cid)!r} full={by}")

    hist = rework.get("history") or []
    last = hist[-1] if hist else {}
    created = list(last.get("created") or [])
    if expect_created is not None and created != expect_created:
        raise AssertionError(
            f"step{n}: created want {expect_created!r} got {created!r}")

    t_c = _ticket(rework, "C")
    if ticket_c_id is not None:
        if not t_c or t_c.get("id") != ticket_c_id:
            raise AssertionError(
                f"step{n}: ticket C id want {ticket_c_id!r} got {t_c}")
    if ticket_c_created_at is not None:
        if not t_c or t_c.get("created_at") != ticket_c_created_at:
            raise AssertionError(
                f"step{n}: ticket C created_at changed "
                f"(want {ticket_c_created_at!r} got {t_c and t_c.get('created_at')!r}) "
                f"— close+recreate not allowed")
    if expect_c_status is not None:
        if not t_c or t_c.get("status") != expect_c_status:
            raise AssertionError(
                f"step{n}: ticket C status want {expect_c_status!r} got {t_c}")

    if expect_b_open is True:
        t_b = _ticket(rework, "B")
        if not t_b or t_b.get("status") != "open":
            raise AssertionError(f"step{n}: expected open ACC-REVERIFY-B, got {t_b}")

def run_four_steps(*, repo: Path, fix: Path, out: Path, env: dict) -> dict:
    """Execute steps ①–④ once; save under ``out``; return summary table."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "RUN_ID").write_text(out.name + "\n", encoding="utf-8")

    def _rc(n: int) -> int:
        return int((out / f"s5-step{n}.rc").read_text().strip())

    # ① missing C
    snap1 = _save_step(out, 1, _run_done(repo, fix, env), fix, repo)
    if _rc(1) != 2:
        raise AssertionError(
            f"step1: rc want 2 got {_rc(1)} "
            f"status={snap1['payload'].get('status')} lines={snap1['payload'].get('lines')}")
    _enrich_art_from_closure(snap1, out / "s5-step1.closure.json")
    evid1 = _evidence_ids(out / "s5-step1.evidence.json")
    if evid1.get("A") != "eA" or evid1.get("B") != "eB" or "C" in evid1:
        raise AssertionError(f"step1: evidence refs unexpected {evid1}")
    t_c = _ticket(snap1["rework"], "C")
    if not t_c or t_c.get("id") != "ACC-REVERIFY-C" or t_c.get("status") != "open":
        raise AssertionError(f"step1: expected open ACC-REVERIFY-C got {t_c}")
    ticket_c_id = t_c["id"]
    ticket_c_created_at = t_c["created_at"]
    _assert_step(
        1, expect_rc=2, expect_overall=AC.STATUS_NE, expect_blockers=["C"],
        expect_rows={"A": "pass", "B": "pass", "C": "not_evaluated"},
        snap=snap1, expect_created=["ACC-REVERIFY-C"],
        ticket_c_id=ticket_c_id, ticket_c_created_at=ticket_c_created_at,
        expect_c_status="open",
    )

    # ② no input change
    snap2 = _save_step(out, 2, _run_done(repo, fix, env), fix, repo)
    if _rc(2) != 2:
        raise AssertionError(f"step2: rc want 2 got {_rc(2)}")
    _enrich_art_from_closure(snap2, out / "s5-step2.closure.json")
    evid2 = _evidence_ids(out / "s5-step2.evidence.json")
    if evid2 != evid1:
        raise AssertionError(f"step2: evidence refs changed {evid1} → {evid2}")
    _assert_step(
        2, expect_rc=2, expect_overall=AC.STATUS_NE, expect_blockers=["C"],
        expect_rows={"A": "pass", "B": "pass", "C": "not_evaluated"},
        snap=snap2, expect_created=[],
        ticket_c_id=ticket_c_id, ticket_c_created_at=ticket_c_created_at,
        expect_c_status="open",
    )

    # ③ only append eC
    evid = AC.load_evidence(fix)
    evid.append({
        "criterion_id": "C", "rc": 0, "id": "eC",
        "fingerprints": {"input:C": "c0"},
    })
    AC.save_evidence(fix, evid)
    snap3 = _save_step(out, 3, _run_done(repo, fix, env), fix, repo)
    if _rc(3) != 0:
        raise AssertionError(
            f"step3: rc want 0 got {_rc(3)} lines={snap3['payload'].get('lines')}")
    _enrich_art_from_closure(snap3, out / "s5-step3.closure.json")
    evid3 = _evidence_ids(out / "s5-step3.evidence.json")
    if evid3.get("A") != "eA" or evid3.get("B") != "eB" or evid3.get("C") != "eC":
        raise AssertionError(f"step3: evidence refs {evid3}")
    _assert_step(
        3, expect_rc=0, expect_overall=AC.STATUS_PASS, expect_blockers=[],
        expect_rows={"A": "pass", "B": "pass", "C": "pass"},
        snap=snap3, ticket_c_id=ticket_c_id,
        ticket_c_created_at=ticket_c_created_at, expect_c_status="closed",
    )

    # ④ only change B fingerprint
    AC.save_live_fingerprints(fix, {
        "input:A": "a1", "input:B": "b2", "input:C": "c0",
    })
    snap4 = _save_step(out, 4, _run_done(repo, fix, env), fix, repo)
    if _rc(4) != 2:
        raise AssertionError(
            f"step4: rc want 2 got {_rc(4)} lines={snap4['payload'].get('lines')}")
    _enrich_art_from_closure(snap4, out / "s5-step4.closure.json")
    evid4 = _evidence_ids(out / "s5-step4.evidence.json")
    if evid4.get("A") != "eA" or evid4.get("C") != "eC":
        raise AssertionError(f"step4: A/C evidence refs changed {evid4}")
    _assert_step(
        4, expect_rc=2, expect_overall=AC.STATUS_NE, expect_blockers=["B"],
        expect_rows={"A": "pass", "B": "not_evaluated", "C": "pass"},
        snap=snap4, ticket_c_id=ticket_c_id,
        ticket_c_created_at=ticket_c_created_at,
        expect_c_status="closed", expect_b_open=True,
    )

    table = [
        {"step": 1, "rc": 2, "overall": "not_evaluated", "blockers": ["C"],
         "ticket_c": ticket_c_id, "created_at": ticket_c_created_at},
        {"step": 2, "rc": 2, "overall": "not_evaluated", "blockers": ["C"],
         "ticket_c": ticket_c_id, "created_at": ticket_c_created_at,
         "created": []},
        {"step": 3, "rc": 0, "overall": "pass", "blockers": [],
         "ticket_c_status": "closed"},
        {"step": 4, "rc": 2, "overall": "not_evaluated", "blockers": ["B"],
         "ticket_c_status": "closed", "ticket_b": "open"},
    ]
    (out / "four-step-table.json").write_text(
        json.dumps(table, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"table": table, "ticket_c_id": ticket_c_id,
            "ticket_c_created_at": ticket_c_created_at, "out": str(out)}
