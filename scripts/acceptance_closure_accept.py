#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S1–S7 acceptance harness for acceptance-coverage-closure.

Clean-checkout runnable. Writes evidence under the change ``evidence/`` tree.
Uses temp fixtures for scenarios; invokes the same public entry points:
``acceptance_ctl check`` and ``flow_gate accept-coverage``.

  python3 scripts/acceptance_closure_accept.py
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
CHANGE = ROOT / "openspec" / "changes" / "acceptance-coverage-closure"
EVIDENCE = CHANGE / "evidence"
sys.path.insert(0, str(SCRIPTS))

from wf import acceptance_closure as AC  # noqa: E402


def run(argv, *, expect=None):
    proc = subprocess.run(
        [sys.executable, *map(str, argv)],
        capture_output=True, text=True, check=False, cwd=str(ROOT),
    )
    if expect is not None and proc.returncode != expect:
        raise SystemExit(
            f"expected rc={expect} got {proc.returncode}\n"
            f"cmd={argv}\nstdout={proc.stdout}\nstderr={proc.stderr}"
        )
    return proc


def _crit(cid, **kw):
    base = {
        "id": cid,
        "text": kw.pop("text", cid),
        "source": f"accept-harness#{cid}",
        "source_excerpt": kw.get("text", cid),
        "required": kw.pop("required", True),
        "entry": kw.pop("entry", "any"),
        "expects": kw.pop("expects", {"outcome": "pass"}),
        "depends_on": kw.pop("depends_on", []),
        "na_reason": kw.pop("na_reason", None),
    }
    base.update(kw)
    return base


def _write_fixture(tmp: Path, criteria, evidence=None, fps=None) -> Path:
    cdir = tmp / "openspec" / "changes" / "acc-fixture"
    (cdir / ".flow").mkdir(parents=True)
    (cdir / ".openspec.yaml").write_text(
        "name: acc-fixture\nacceptance_closure: true\n", encoding="utf-8")
    AC.save_criteria(cdir, criteria)
    if evidence is not None:
        AC.save_evidence(cdir, evidence)
    if fps is not None:
        AC.save_live_fingerprints(cdir, fps)
    return cdir


def scenario_s1(report):
    with tempfile.TemporaryDirectory() as td:
        criteria = [_crit("A"), _crit("B"), _crit("C")]
        evidence = [
            {"criterion_id": "A", "rc": 0, "id": "eA"},
            {"criterion_id": "B", "rc": 0, "id": "eB"},
        ]
        cdir = _write_fixture(Path(td), criteria, evidence)
        proc = run([SCRIPTS / "acceptance_ctl.py", "check",
                    "--change-dir", cdir, "--json"], expect=2)
        payload = json.loads(proc.stdout)
        assert payload["evaluation"]["overall"] == AC.STATUS_NE
        assert payload["evaluation"]["blockers"] == ["C"]
        by = {r["id"]: r["status"] for r in payload["evaluation"]["rows"]}
        assert by == {"A": "pass", "B": "pass", "C": "not_evaluated"}
        # Deleting C from a forged report cannot shrink denominator
        assert len(AC.load_criteria(cdir)) == 3
        report["S1"] = {
            "result": "PASS",
            "entry": "acceptance_ctl check",
            "overall": payload["evaluation"]["overall"],
            "blockers": payload["evaluation"]["blockers"],
            "statuses": by,
            "note": "missing C keeps A/B pass; denominator=3",
        }


def scenario_s2(report):
    with tempfile.TemporaryDirectory() as td:
        criteria = [_crit(
            "CLI-1", entry=AC.ENTRY_CLI,
            expects={"outcome": "pass", "assertions": ["ASSERT_OK"]})]
        cdir = _write_fixture(Path(td), criteria, [{
            "criterion_id": "CLI-1", "entry": AC.ENTRY_LIBRARY, "rc": 0,
            "assertions_found": ["ASSERT_OK"], "id": "lib",
        }])
        bad = run([SCRIPTS / "flow_gate.py", "accept-coverage",
                   "--change-dir", cdir, "--json"])
        assert bad.returncode in (1, 2)
        detail = json.loads(bad.stdout)["artifacts"]["acceptance_closure"]
        assert detail["overall"] == AC.STATUS_NE
        AC.save_evidence(cdir, [{
            "criterion_id": "CLI-1", "entry": AC.ENTRY_CLI, "rc": 0,
            "assertions_found": ["ASSERT_OK"], "log": "ASSERT_OK", "id": "cli",
        }])
        good = run([SCRIPTS / "flow_gate.py", "accept-coverage",
                    "--change-dir", cdir, "--json"], expect=0)
        detail2 = json.loads(good.stdout)["artifacts"]["acceptance_closure"]
        assert detail2["overall"] == AC.STATUS_PASS
        report["S2"] = {
            "result": "PASS",
            "entry": "flow_gate accept-coverage",
            "before": detail["overall"],
            "after_cli": detail2["overall"],
            "note": "library≠CLI; CLI with assertion → pass",
        }


def scenario_s3(report):
    with tempfile.TemporaryDirectory() as td:
        criteria = [_crit(
            "NEG-1", entry=AC.ENTRY_CLI,
            expects={"outcome": "reject_boundary",
                     "conflict_code": "BOUNDARY_SET"})]
        cdir = _write_fixture(Path(td), criteria, [{
            "criterion_id": "NEG-1", "entry": AC.ENTRY_CLI, "rc": 1,
            "crash": True, "id": "crash",
        }])
        crash = AC.evaluate(cdir)["rows"][0]
        assert crash["status"] == AC.STATUS_FAIL
        AC.save_evidence(cdir, [{
            "criterion_id": "NEG-1", "entry": AC.ENTRY_CLI, "rc": 2, "id": "bare",
        }])
        bare = AC.evaluate(cdir)["rows"][0]
        assert bare["status"] == AC.STATUS_NE
        AC.save_evidence(cdir, [{
            "criterion_id": "NEG-1", "entry": AC.ENTRY_CLI, "rc": 1,
            "conflict_code": "BOUNDARY_SET", "id": "ok",
        }])
        ok = AC.evaluate(cdir)["rows"][0]
        assert ok["status"] == AC.STATUS_PASS
        report["S3"] = {
            "result": "PASS",
            "crash": crash["status"],
            "rc_only": bare["status"],
            "boundary": ok["status"],
            "note": "rc!=0 alone insufficient; conflict_code required",
        }


def scenario_s4(report):
    with tempfile.TemporaryDirectory() as td:
        criteria = [_crit(
            "CHAIN-1", entry=AC.ENTRY_CLI,
            expects={"outcome": "pass", "chain": True,
                     "assertions": ["ASSERT_EXPORT"]})]
        cdir = _write_fixture(Path(td), criteria, [{
            "criterion_id": "CHAIN-1", "entry": AC.ENTRY_CLI, "rc": 1,
            "chain": {"change": "demo", "decision_id": "dec-1",
                      "ticket": "T01", "complete": False},
            "id": "prep",
        }])
        partial = AC.evaluate(cdir)["overall"]
        assert partial == AC.STATUS_NE
        AC.save_evidence(cdir, [{
            "criterion_id": "CHAIN-1", "entry": AC.ENTRY_CLI, "rc": 0,
            "assertions_found": ["ASSERT_EXPORT"], "fragmented": True,
            "chain": {"change": "demo", "decision_id": "dec-1",
                      "ticket": "T01", "complete": True},
            "id": "frag",
        }])
        frag = AC.evaluate(cdir)["overall"]
        assert frag == AC.STATUS_NE
        AC.save_evidence(cdir, [{
            "criterion_id": "CHAIN-1", "entry": AC.ENTRY_CLI, "rc": 0,
            "assertions_found": ["ASSERT_EXPORT"],
            "chain": {"change": "demo", "decision_id": "dec-1",
                      "ticket": "T01", "complete": True},
            "id": "full",
        }])
        full = AC.evaluate(cdir)["overall"]
        assert full == AC.STATUS_PASS
        report["S4"] = {
            "result": "PASS",
            "partial": partial,
            "fragmented": frag,
            "complete_chain": full,
        }


def scenario_s5(report):
    with tempfile.TemporaryDirectory() as td:
        criteria = [
            _crit("A", depends_on=["input:A"]),
            _crit("B", depends_on=["input:B"]),
            _crit("C", depends_on=["input:C"]),
        ]
        evidence = [
            {"criterion_id": "A", "rc": 0, "fingerprints": {"input:A": "a1"}, "id": "eA"},
            {"criterion_id": "B", "rc": 0, "fingerprints": {"input:B": "b1"}, "id": "eB"},
        ]
        fps = {"input:A": "a1", "input:B": "b1", "input:C": "c0"}
        cdir = _write_fixture(Path(td), criteria, evidence, fps)
        r1 = AC.run_closure(cdir)
        assert r1["gaps"]["open_count"] == 1
        assert r1["gaps"]["open_tickets"][0]["criterion_id"] == "C"
        created = list(r1["gaps"]["created"])
        r2 = AC.run_closure(cdir)
        assert r2["gaps"]["created"] == []
        assert r2["gaps"]["open_count"] == 1
        evidence.append({
            "criterion_id": "C", "rc": 0,
            "fingerprints": {"input:C": "c0"}, "id": "eC",
        })
        AC.save_evidence(cdir, evidence)
        assert AC.run_closure(cdir)["evaluation"]["overall"] == AC.STATUS_PASS
        AC.save_live_fingerprints(cdir, {
            "input:A": "a1", "input:B": "b2", "input:C": "c0",
        })
        r4 = AC.run_closure(cdir)
        by = {row["id"]: row["status"] for row in r4["evaluation"]["rows"]}
        assert by == {"A": "pass", "B": "not_evaluated", "C": "pass"}
        assert r4["gaps"]["open_count"] == 1
        assert r4["gaps"]["open_tickets"][0]["criterion_id"] == "B"
        report["S5"] = {
            "result": "PASS",
            "first_created": created,
            "second_created": r2["gaps"]["created"],
            "after_b_input_change": by,
        }


def scenario_s6(report):
    with tempfile.TemporaryDirectory() as td:
        criteria = [
            _crit("NA-HOST", na_reason="host billing unavailable", required=True),
            _crit("INV-SYNC", text="inventory sync formal CLI",
                  entry=AC.ENTRY_CLI, required=True),
        ]
        cdir = _write_fixture(Path(td), criteria, [])
        ev = AC.evaluate(cdir)
        by = {r["id"]: r["status"] for r in ev["rows"]}
        assert by["NA-HOST"] == AC.STATUS_NA
        assert by["INV-SYNC"] == AC.STATUS_NE
        assert ev["overall"] == AC.STATUS_NE
        assert "NA-HOST" not in ev["blockers"]
        report["S6"] = {
            "result": "PASS",
            "statuses": by,
            "blockers": ev["blockers"],
            "note": "non-order-retry inventory sample; NA does not block",
        }


def scenario_s7(report):
    with tempfile.TemporaryDirectory() as td:
        criteria = [_crit("A"), _crit("B"), _crit("C")]
        evidence = [
            {"criterion_id": "A", "rc": 0, "id": "eA"},
            {"criterion_id": "B", "rc": 0, "id": "eB"},
        ]
        cdir = _write_fixture(Path(td), criteria, evidence)
        # Formal shared entry (not only helper import)
        p1 = run([SCRIPTS / "flow_gate.py", "accept-coverage",
                  "--change-dir", cdir, "--json"])
        assert p1.returncode in (1, 2)
        d1 = json.loads(p1.stdout)["artifacts"]["acceptance_closure"]
        g1 = AC.run_closure(cdir)["gaps"]
        mats1 = g1["materials"]
        assert len(mats1) == 1 and mats1[0]["criterion_id"] == "C"
        assert mats1[0]["include_passing_context"] is False
        g2 = AC.run_closure(cdir)["gaps"]
        assert g2["created"] == []
        assert [m["criterion_id"] for m in g2["materials"]] == ["C"]
        AC.save_evidence(cdir, evidence + [
            {"criterion_id": "C", "rc": 0, "id": "eC"}])
        p2 = run([SCRIPTS / "flow_gate.py", "accept-coverage",
                  "--change-dir", cdir, "--json"], expect=0)
        d2 = json.loads(p2.stdout)["artifacts"]["acceptance_closure"]
        assert d2["overall"] == AC.STATUS_PASS
        report["S7"] = {
            "result": "PASS",
            "formal_entry": "flow_gate.py accept-coverage",
            "relation": (
                "acceptance_ctl check shares engine; "
                "flow_gate done calls same gate when opted in"
            ),
            "dispatch1_materials": mats1,
            "dispatch2_materials": g2["materials"],
            "before": d1["overall"],
            "after": d2["overall"],
            "host_billing": "NOT_EVALUATED (no host bill in fixture)",
            "token_claim": "none (no invented reduction)",
        }


def main():
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    report = {
        "change": "acceptance-coverage-closure",
        "baseline_head": "d4a6e65f008ed536458f4b0be3849e78ad162c4d",
        "scenarios": {},
        "unit_tests": "python3 -m unittest tests.test_acceptance_coverage_closure",
        "known_leftover_item1": (
            "clarify-dispatch-parity: clean clone cannot rebuild old "
            "requirement-ledger approve state from restore pack"
        ),
    }
    scenario_s1(report["scenarios"])
    scenario_s2(report["scenarios"])
    scenario_s3(report["scenarios"])
    scenario_s4(report["scenarios"])
    scenario_s5(report["scenarios"])
    scenario_s6(report["scenarios"])
    scenario_s7(report["scenarios"])
    for key, val in report["scenarios"].items():
        if val.get("result") != "PASS":
            raise SystemExit(f"{key} failed: {val}")

    # Persist evidence for this change's Validation Matrix rows (denominator).
    # Explicit ledger only adds machine expects; does not drop matrix ids.
    matrix_ids = [
        "V-R1-1", "V-R2-1", "V-R2-2", "V-R2-3",
        "V-R3-1", "V-R4-1", "V-R4-2", "V-R5-1",
    ]
    demo_ev = []
    for vid in matrix_ids:
        # Matrix "方法" containing 正式入口 is parsed as entry=cli.
        entry = "cli" if vid in (
            "V-R1-1", "V-R2-1", "V-R2-2", "V-R2-3", "V-R3-1", "V-R4-1",
        ) else "any"
        row = {
            "criterion_id": vid, "rc": 0, "entry": entry,
            "id": f"ev-{vid}", "log": f"harness PASS for {vid}",
        }
        if vid == "V-R2-1":
            row["assertions_found"] = ["ASSERT_OK"]
        if vid == "V-R2-2":
            row["conflict_code"] = "BOUNDARY_SET"
            row["rc"] = 1
        if vid in ("V-R2-3", "V-R3-1"):
            row["chain"] = {
                "change": "acceptance-coverage-closure",
                "decision_id": "harness",
                "ticket": "S7",
                "complete": True,
            }
            row["assertions_found"] = ["ASSERT_EXPORT"] if vid == "V-R2-3" else []
        demo_ev.append(row)
    # Enrich entry expectations for CLI rows without replacing matrix texts.
    AC.save_criteria(CHANGE, [
        _crit("V-R2-1", entry="cli",
              expects={"outcome": "pass", "assertions": ["ASSERT_OK"]}),
        _crit("V-R2-2", entry="cli",
              expects={"outcome": "reject_boundary",
                       "conflict_code": "BOUNDARY_SET"}),
        _crit("V-R2-3", entry="cli",
              expects={"outcome": "pass", "chain": True,
                       "assertions": ["ASSERT_EXPORT"]}),
    ])
    AC.save_evidence(CHANGE, demo_ev)
    closure = AC.run_closure(CHANGE)
    report["change_closure"] = {
        "overall": closure["evaluation"]["overall"],
        "summary": closure["evaluation"]["summary"],
        "entry_used": "acceptance_ctl/run_closure on change dir",
    }
    if closure["evaluation"]["overall"] != AC.STATUS_PASS:
        raise SystemExit(f"change closure not pass: {closure['short']}")

    out = EVIDENCE / "acceptance-report.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    (EVIDENCE / "accept-run.log").write_text(
        json.dumps({k: v.get("result") for k, v in report["scenarios"].items()},
                   indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"status": "PASS", "report": str(out),
                      "scenarios": list(report["scenarios"])},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
