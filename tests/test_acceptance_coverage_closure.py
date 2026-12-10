"""S1–S7 acceptance coverage closure tests (clean-checkout runnable)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

from wf import acceptance_closure as AC  # noqa: E402


def _change(tmp: Path, criteria, evidence=None, fps=None) -> Path:
    cdir = tmp / "openspec" / "changes" / "demo"
    (cdir / ".flow").mkdir(parents=True)
    AC.save_criteria(cdir, criteria)
    if evidence is not None:
        AC.save_evidence(cdir, evidence)
    if fps is not None:
        AC.save_live_fingerprints(cdir, fps)
    return cdir


def _crit(cid, *, required=True, entry="any", expects=None, depends_on=None,
          na_reason=None, text=None):
    return {
        "id": cid,
        "text": text or cid,
        "source": f"fixture#{cid}",
        "source_excerpt": text or cid,
        "required": required,
        "entry": entry,
        "expects": expects or {"outcome": "pass"},
        "depends_on": depends_on or [],
        "na_reason": na_reason,
    }


class S1MissingEvidenceTests(unittest.TestCase):
    def test_missing_third_blocks_and_keeps_pass_pair(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            criteria = [_crit("A"), _crit("B"), _crit("C")]
            evidence = [
                {"criterion_id": "A", "entry": "any", "rc": 0, "id": "eA"},
                {"criterion_id": "B", "entry": "any", "rc": 0, "id": "eB"},
            ]
            cdir = _change(tmp, criteria, evidence)
            ev = AC.evaluate(cdir)
            self.assertEqual(ev["overall"], AC.STATUS_NE)
            by = {r["id"]: r for r in ev["rows"]}
            self.assertEqual(by["A"]["status"], AC.STATUS_PASS)
            self.assertEqual(by["B"]["status"], AC.STATUS_PASS)
            self.assertEqual(by["C"]["status"], AC.STATUS_NE)
            self.assertIn("C", ev["blockers"])
            # Deleting evidence row for C cannot remove C from denominator
            AC.save_evidence(cdir, evidence)  # still no C
            # Also delete from a forged report — criteria ledger is source
            forged = {"rows": [r for r in ev["rows"] if r["id"] != "C"]}
            self.assertEqual(len(AC.load_criteria(cdir)), 3)
            self.assertNotEqual(len(forged["rows"]), 3)
            # Formal entry
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS / "acceptance_ctl.py"), "check",
                 "--change-dir", str(cdir), "--json"],
                capture_output=True, text=True, check=False)
            self.assertEqual(proc.returncode, 2)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["evaluation"]["overall"], AC.STATUS_NE)
            self.assertIn("C", payload["evaluation"]["blockers"])


class S2EntryMismatchTests(unittest.TestCase):
    def test_library_not_enough_then_cli_passes(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            criteria = [_crit("CLI-1", entry=AC.ENTRY_CLI,
                              expects={"outcome": "pass", "assertions": ["ASSERT_OK"]})]
            evidence = [{
                "criterion_id": "CLI-1", "entry": AC.ENTRY_LIBRARY, "rc": 0,
                "assertions_found": ["ASSERT_OK"], "id": "lib",
            }]
            cdir = _change(tmp, criteria, evidence)
            ev = AC.evaluate(cdir)
            self.assertEqual(ev["rows"][0]["status"], AC.STATUS_NE)
            self.assertIn("entry_mismatch", ev["rows"][0]["reason"])
            # Repair with CLI
            evidence.append({
                "criterion_id": "CLI-1", "entry": AC.ENTRY_CLI, "rc": 0,
                "assertions_found": ["ASSERT_OK"], "id": "cli",
                "log": "ASSERT_OK business result",
            })
            AC.save_evidence(cdir, evidence)
            ev2 = AC.evaluate(cdir)
            self.assertEqual(ev2["overall"], AC.STATUS_PASS)
            self.assertEqual(ev2["rows"][0]["status"], AC.STATUS_PASS)


class S3BoundaryRejectTests(unittest.TestCase):
    def test_crash_vs_boundary_conflict(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            criteria = [_crit(
                "NEG-1", entry=AC.ENTRY_CLI,
                expects={"outcome": "reject_boundary",
                         "conflict_code": "BOUNDARY_SET"})]
            cdir = _change(tmp, criteria, [{
                "criterion_id": "NEG-1", "entry": AC.ENTRY_CLI, "rc": 1,
                "crash": True, "id": "crash",
            }])
            ev = AC.evaluate(cdir)
            self.assertEqual(ev["rows"][0]["status"], AC.STATUS_FAIL)
            # rc!=0 without conflict → not_evaluated (cannot claim neg pass)
            AC.save_evidence(cdir, [{
                "criterion_id": "NEG-1", "entry": AC.ENTRY_CLI, "rc": 2, "id": "bare",
            }])
            ev2 = AC.evaluate(cdir)
            self.assertEqual(ev2["rows"][0]["status"], AC.STATUS_NE)
            # Proper boundary conflict → pass
            AC.save_evidence(cdir, [{
                "criterion_id": "NEG-1", "entry": AC.ENTRY_CLI, "rc": 1,
                "conflict_code": "BOUNDARY_SET", "id": "ok",
            }])
            ev3 = AC.evaluate(cdir)
            self.assertEqual(ev3["rows"][0]["status"], AC.STATUS_PASS)


class S4ContinuousPathTests(unittest.TestCase):
    def test_partial_prep_then_full_chain(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            criteria = [_crit(
                "CHAIN-1", entry=AC.ENTRY_CLI,
                expects={"outcome": "pass", "chain": True,
                         "assertions": ["ASSERT_EXPORT"],
                         "require_success_result": True})]
            # Prep artifacts only / formal dispatch failed
            cdir = _change(tmp, criteria, [{
                "criterion_id": "CHAIN-1", "entry": AC.ENTRY_CLI, "rc": 1,
                "chain": {"change": "demo", "decision_id": "dec-1",
                          "ticket": "T01", "complete": False},
                "id": "prep-fail",
            }])
            ev = AC.evaluate(cdir)
            self.assertEqual(ev["overall"], AC.STATUS_NE)
            # Fragmented successes also fail
            AC.save_evidence(cdir, [{
                "criterion_id": "CHAIN-1", "entry": AC.ENTRY_CLI, "rc": 0,
                "assertions_found": ["ASSERT_EXPORT"],
                "fragmented": True,
                "chain": {"change": "demo", "decision_id": "dec-1",
                          "ticket": "T01", "complete": True},
                "id": "frag",
            }])
            self.assertEqual(AC.evaluate(cdir)["rows"][0]["status"], AC.STATUS_NE)
            # Same ids, complete chain
            AC.save_evidence(cdir, [{
                "criterion_id": "CHAIN-1", "entry": AC.ENTRY_CLI, "rc": 0,
                "assertions_found": ["ASSERT_EXPORT"],
                "chain": {"change": "demo", "decision_id": "dec-1",
                          "ticket": "T01", "complete": True},
                "id": "full",
            }])
            self.assertEqual(AC.evaluate(cdir)["overall"], AC.STATUS_PASS)


class S5MinimalReworkTests(unittest.TestCase):
    def test_idempotent_gap_and_impact_invalidate(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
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
            cdir = _change(tmp, criteria, evidence, fps)
            r1 = AC.run_closure(cdir)
            self.assertEqual(r1["gaps"]["open_count"], 1)
            self.assertEqual(r1["gaps"]["open_tickets"][0]["criterion_id"], "C")
            created1 = list(r1["gaps"]["created"])
            # Second run: no duplicate ticket
            r2 = AC.run_closure(cdir)
            self.assertEqual(r2["gaps"]["open_count"], 1)
            self.assertEqual(r2["gaps"]["created"], [])
            self.assertEqual(
                r2["gaps"]["open_tickets"][0]["id"],
                created1[0] if created1 else "ACC-REVERIFY-C",
            )
            # Fill C
            evidence.append({
                "criterion_id": "C", "rc": 0,
                "fingerprints": {"input:C": "c0"}, "id": "eC",
            })
            AC.save_evidence(cdir, evidence)
            r3 = AC.run_closure(cdir)
            self.assertEqual(r3["evaluation"]["overall"], AC.STATUS_PASS)
            self.assertEqual(r3["gaps"]["open_count"], 0)
            # Change only B's input fingerprint → B stale, A retained
            AC.save_live_fingerprints(cdir, {
                "input:A": "a1", "input:B": "b2", "input:C": "c0",
            })
            r4 = AC.run_closure(cdir)
            by = {row["id"]: row for row in r4["evaluation"]["rows"]}
            self.assertEqual(by["A"]["status"], AC.STATUS_PASS)
            self.assertEqual(by["B"]["status"], AC.STATUS_NE)
            self.assertIn("stale", by["B"]["reason"])
            self.assertEqual(by["C"]["status"], AC.STATUS_PASS)
            self.assertEqual(r4["gaps"]["open_count"], 1)
            self.assertEqual(r4["gaps"]["open_tickets"][0]["criterion_id"], "B")


class S6ScopeBoundaryTests(unittest.TestCase):
    def test_na_vs_required_missing_and_non_order_sample(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            # Non-order-retry sample (inventory sync) — same behavior
            criteria = [
                _crit("NA-1", na_reason="host billing not available this round",
                      required=True),
                _crit("REQ-ENV", text="inventory sync formal CLI",
                      entry=AC.ENTRY_CLI, required=True),
            ]
            cdir = _change(tmp, criteria, [])
            ev = AC.evaluate(cdir)
            by = {r["id"]: r for r in ev["rows"]}
            self.assertEqual(by["NA-1"]["status"], AC.STATUS_NA)
            self.assertEqual(by["REQ-ENV"]["status"], AC.STATUS_NE)
            self.assertEqual(ev["overall"], AC.STATUS_NE)
            self.assertNotIn("NA-1", ev["blockers"])
            self.assertIn("REQ-ENV", ev["blockers"])


class S7FormalEntryTests(unittest.TestCase):
    def test_flow_gate_accept_coverage_and_done_path(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            criteria = [_crit("A"), _crit("B"), _crit("C")]
            evidence = [
                {"criterion_id": "A", "rc": 0, "id": "eA"},
                {"criterion_id": "B", "rc": 0, "id": "eB"},
            ]
            cdir = _change(tmp, criteria, evidence)
            # Component path: acceptance_ctl
            ctl = subprocess.run(
                [sys.executable, str(SCRIPTS / "acceptance_ctl.py"), "check",
                 "--change-dir", str(cdir), "--json"],
                capture_output=True, text=True, check=False)
            self.assertEqual(ctl.returncode, 2)
            # Formal shared entry: flow_gate accept-coverage
            fg = subprocess.run(
                [sys.executable, str(SCRIPTS / "flow_gate.py"), "accept-coverage",
                 "--change-dir", str(cdir), "--json"],
                capture_output=True, text=True, check=False)
            self.assertIn(fg.returncode, (1, 2))
            payload = json.loads(fg.stdout)
            detail = payload["artifacts"]["acceptance_closure"]
            self.assertEqual(detail["overall"], AC.STATUS_NE)
            self.assertIn("C", detail["blockers"])
            gaps1 = AC.run_closure(cdir)["gaps"]
            mats1 = gaps1["materials"]
            self.assertEqual(len(mats1), 1)
            self.assertEqual(mats1[0]["criterion_id"], "C")
            self.assertFalse(mats1[0]["include_passing_context"])
            # Second dispatch: still only C, no A/B full context
            gaps2 = AC.run_closure(cdir)["gaps"]
            self.assertEqual(gaps2["created"], [])
            self.assertEqual(len(gaps2["materials"]), 1)
            self.assertEqual(gaps2["materials"][0]["criterion_id"], "C")
            # Complete C → pass
            AC.save_evidence(cdir, evidence + [
                {"criterion_id": "C", "rc": 0, "id": "eC"}])
            ctl2 = subprocess.run(
                [sys.executable, str(SCRIPTS / "acceptance_ctl.py"), "check",
                 "--change-dir", str(cdir), "--json"],
                capture_output=True, text=True, check=False)
            self.assertEqual(ctl2.returncode, 0)
            self.assertEqual(json.loads(ctl2.stdout)["evaluation"]["overall"],
                             AC.STATUS_PASS)

    def test_matrix_union_does_not_drop_confirmed_ids(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            cdir = tmp / "ch"
            (cdir / "specs" / "cap").mkdir(parents=True)
            (cdir / ".flow").mkdir(parents=True)
            (cdir / "specs" / "cap" / "spec.md").write_text(
                "# cap\n\n### R1\n\n## Validation Matrix\n\n"
                "| 验证项 ID | 场景/输入 | 期望 | 方法 | 证据落点 | 分级 |\n"
                "|---|---|---|---|---|---|\n"
                "| V-R1-1 | s | ok | formal CLI | e | fatal |\n"
                "| V-R1-2 | s2 | ok | library unit | e | fatal |\n\n"
                "## Definition of Done\n\n- [x] ok\n",
                encoding="utf-8",
            )
            AC.save_criteria(cdir, [_crit("V-R1-1", entry=AC.ENTRY_CLI),
                                    _crit("EXTRA")])
            ids = {c["id"] for c in AC.load_criteria(cdir)}
            self.assertEqual(ids, {"V-R1-1", "V-R1-2", "EXTRA"})


class DenominatorIntegrityTests(unittest.TestCase):
    def test_suggested_cases_do_not_become_hard_gates(self):
        # Model suggestions live outside criteria ledger — only ledger is denominator.
        with tempfile.TemporaryDirectory() as td:
            cdir = _change(Path(td), [_crit("USER-1")], [])
            suggestions = [{"id": "SUGGEST-9", "text": "optional idea"}]
            (cdir / ".flow" / "model-suggestions.json").write_text(
                json.dumps(suggestions), encoding="utf-8")
            ids = [c["id"] for c in AC.load_criteria(cdir)]
            self.assertEqual(ids, ["USER-1"])
            self.assertNotIn("SUGGEST-9", ids)


if __name__ == "__main__":
    unittest.main()
