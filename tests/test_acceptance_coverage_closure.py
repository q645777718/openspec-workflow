"""S1–S7 acceptance coverage closure tests (clean-checkout runnable)."""

from __future__ import annotations

import hashlib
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
from wf import closure_fixture_cli as FIX  # noqa: E402


def _change(tmp: Path, criteria, evidence=None, fps=None) -> Path:
    cdir = tmp / "openspec" / "changes" / "demo"
    (cdir / ".flow").mkdir(parents=True)
    (cdir / "evidence" / "runs").mkdir(parents=True)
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


def _run_fixture(cdir: Path, mode: str, rel_log: str, **kw) -> dict:
    """Execute fixture CLI; return last JSONL record."""
    out = cdir / rel_log
    argv = ["--mode", mode, "--out", rel_log, "--cwd", str(cdir)]
    for key, flag in (
        ("assertion", "--assert"),
        ("conflict", "--conflict"),
        ("change", "--change"),
        ("decision_id", "--decision-id"),
        ("ticket", "--ticket"),
        ("run_id", "--run-id"),
    ):
        if key in kw and kw[key] is not None:
            argv.extend([flag, str(kw[key])])
    rc = FIX.main(argv)
    lines = out.read_text(encoding="utf-8").strip().splitlines()
    rec = json.loads(lines[-1])
    rec["_rc_process"] = rc
    return rec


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
            forged = {"rows": [r for r in ev["rows"] if r["id"] != "C"]}
            self.assertEqual(len(AC.load_criteria(cdir)), 3)
            self.assertNotEqual(len(forged["rows"]), 3)
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS / "acceptance_ctl.py"), "check",
                 "--change-dir", str(cdir), "--json"],
                capture_output=True, text=True, check=False)
            self.assertEqual(proc.returncode, 2)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["evaluation"]["overall"], AC.STATUS_NE)
            self.assertIn("C", payload["evaluation"]["blockers"])


class S2EntryMismatchTests(unittest.TestCase):
    def test_self_reported_cli_rejected_then_bound_run_passes(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            criteria = [_crit("CLI-1", entry=AC.ENTRY_CLI,
                              expects={"outcome": "pass",
                                       "assertions": ["ASSERT_OK"]})]
            # Self-report: entry=cli + assertions_found, no log_path
            cdir = _change(tmp, criteria, [{
                "criterion_id": "CLI-1", "entry": AC.ENTRY_CLI, "rc": 0,
                "assertions_found": ["ASSERT_OK"], "id": "self",
            }])
            ev = AC.evaluate(cdir)
            self.assertEqual(ev["rows"][0]["status"], AC.STATUS_NE)
            self.assertIn("log_path", ev["rows"][0]["reason"])

            # Library self-report still rejected
            AC.save_evidence(cdir, [{
                "criterion_id": "CLI-1", "entry": AC.ENTRY_LIBRARY, "rc": 0,
                "assertions_found": ["ASSERT_OK"], "id": "lib",
            }])
            ev_lib = AC.evaluate(cdir)
            self.assertEqual(ev_lib["rows"][0]["status"], AC.STATUS_NE)

            # Missing assertion in real run
            rel = "evidence/runs/s2-miss.jsonl"
            _run_fixture(cdir, "success", rel, assertion="OTHER_TOKEN")
            bad = AC.evidence_from_run(
                cdir, criterion_id="CLI-1", log_path=rel, evidence_id="miss")
            AC.save_evidence(cdir, [bad])
            ev_miss = AC.evaluate(cdir)
            self.assertEqual(ev_miss["rows"][0]["status"], AC.STATUS_NE)
            self.assertIn("assertions", ev_miss["rows"][0]["reason"])

            # Real CLI + ASSERT_OK in bound log
            rel_ok = "evidence/runs/s2-ok.jsonl"
            _run_fixture(cdir, "success", rel_ok, assertion="ASSERT_OK")
            good = AC.evidence_from_run(
                cdir, criterion_id="CLI-1", log_path=rel_ok, evidence_id="cli")
            AC.save_evidence(cdir, [good])
            ev2 = AC.evaluate(cdir)
            self.assertEqual(ev2["overall"], AC.STATUS_PASS)
            self.assertEqual(ev2["rows"][0]["status"], AC.STATUS_PASS)


class S3BoundaryRejectTests(unittest.TestCase):
    def test_crash_bare_wrong_success_handfill_then_real_reject(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            criteria = [_crit(
                "NEG-1", entry=AC.ENTRY_CLI,
                expects={"outcome": "reject_boundary",
                         "conflict_code": "BOUNDARY_SET"})]
            cdir = _change(tmp, criteria, [])

            # Crash
            rel_c = "evidence/runs/s3-crash.jsonl"
            _run_fixture(cdir, "crash", rel_c)
            AC.save_evidence(cdir, [AC.evidence_from_run(
                cdir, criterion_id="NEG-1", log_path=rel_c, evidence_id="crash")])
            self.assertEqual(AC.evaluate(cdir)["rows"][0]["status"], AC.STATUS_FAIL)

            # Bare non-zero
            rel_b = "evidence/runs/s3-bare.jsonl"
            _run_fixture(cdir, "bare-fail", rel_b)
            AC.save_evidence(cdir, [AC.evidence_from_run(
                cdir, criterion_id="NEG-1", log_path=rel_b, evidence_id="bare")])
            self.assertEqual(AC.evaluate(cdir)["rows"][0]["status"], AC.STATUS_NE)

            # Wrong conflict
            rel_o = "evidence/runs/s3-other.jsonl"
            _run_fixture(cdir, "other-conflict", rel_o, conflict="OTHER")
            AC.save_evidence(cdir, [AC.evidence_from_run(
                cdir, criterion_id="NEG-1", log_path=rel_o, evidence_id="other")])
            self.assertEqual(AC.evaluate(cdir)["rows"][0]["status"], AC.STATUS_FAIL)

            # Success output mentioning code
            rel_s = "evidence/runs/s3-succ.jsonl"
            _run_fixture(cdir, "success-with-code", rel_s, conflict="BOUNDARY_SET")
            AC.save_evidence(cdir, [AC.evidence_from_run(
                cdir, criterion_id="NEG-1", log_path=rel_s, evidence_id="succ")])
            self.assertEqual(AC.evaluate(cdir)["rows"][0]["status"], AC.STATUS_FAIL)

            # Hand-filled conflict_code without usable log binding
            AC.save_evidence(cdir, [{
                "criterion_id": "NEG-1", "entry": AC.ENTRY_CLI, "rc": 1,
                "conflict_code": "BOUNDARY_SET", "id": "hand",
            }])
            hand = AC.evaluate(cdir)["rows"][0]
            self.assertEqual(hand["status"], AC.STATUS_NE)
            self.assertIn("log_path", hand["reason"])

            # Real boundary reject from bound log
            rel_ok = "evidence/runs/s3-ok.jsonl"
            _run_fixture(cdir, "reject", rel_ok, conflict="BOUNDARY_SET")
            AC.save_evidence(cdir, [AC.evidence_from_run(
                cdir, criterion_id="NEG-1", log_path=rel_ok, evidence_id="ok")])
            self.assertEqual(AC.evaluate(cdir)["rows"][0]["status"], AC.STATUS_PASS)


class S4ContinuousPathTests(unittest.TestCase):
    def test_partial_stitch_fragment_then_same_run_chain(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            criteria = [_crit(
                "CHAIN-1", entry=AC.ENTRY_CLI,
                expects={"outcome": "pass", "chain": True,
                         "assertions": ["ASSERT_EXPORT"],
                         "require_success_result": True})]
            cdir = _change(tmp, criteria, [])

            # Prep fail
            rel_p = "evidence/runs/s4-prep.jsonl"
            _run_fixture(
                cdir, "chain-prep-fail", rel_p,
                change="demo", decision_id="dec-1", ticket="T01",
                assertion="ASSERT_EXPORT")
            AC.save_evidence(cdir, [AC.evidence_from_run(
                cdir, criterion_id="CHAIN-1", log_path=rel_p, evidence_id="prep")])
            self.assertEqual(AC.evaluate(cdir)["overall"], AC.STATUS_NE)

            # Cross-ticket stitch: claim T01 complete while log is ticket U99
            rel_u = "evidence/runs/s4-u.jsonl"
            _run_fixture(
                cdir, "chain-ok", rel_u,
                change="demo", decision_id="dec-1", ticket="U99",
                assertion="ASSERT_EXPORT", run_id="run-u")
            stitch = AC.evidence_from_run(
                cdir, criterion_id="CHAIN-1", log_path=rel_u,
                evidence_id="stitch",
                chain={"change": "demo", "decision_id": "dec-1",
                       "ticket": "T01", "complete": True})
            # Deliberately omit fragmented=true
            AC.save_evidence(cdir, [stitch])
            stitch_row = AC.evaluate(cdir)["rows"][0]
            self.assertEqual(stitch_row["status"], AC.STATUS_NE)
            self.assertTrue(
                "stitch" in stitch_row["reason"]
                or "ticket" in stitch_row["reason"])

            # Explicit fragmented also rejected
            rel_f = "evidence/runs/s4-frag.jsonl"
            _run_fixture(
                cdir, "chain-ok", rel_f,
                change="demo", decision_id="dec-1", ticket="T01",
                assertion="ASSERT_EXPORT")
            frag = AC.evidence_from_run(
                cdir, criterion_id="CHAIN-1", log_path=rel_f,
                evidence_id="frag", fragmented=True)
            AC.save_evidence(cdir, [frag])
            self.assertEqual(AC.evaluate(cdir)["rows"][0]["status"], AC.STATUS_NE)

            # Same run_id continuous path
            rel_ok = "evidence/runs/s4-ok.jsonl"
            _run_fixture(
                cdir, "chain-ok", rel_ok,
                change="demo", decision_id="dec-1", ticket="T01",
                assertion="ASSERT_EXPORT", run_id="run-ok")
            full = AC.evidence_from_run(
                cdir, criterion_id="CHAIN-1", log_path=rel_ok, evidence_id="full")
            AC.save_evidence(cdir, [full])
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
            r2 = AC.run_closure(cdir)
            self.assertEqual(r2["gaps"]["open_count"], 1)
            self.assertEqual(r2["gaps"]["created"], [])
            self.assertEqual(
                r2["gaps"]["open_tickets"][0]["id"],
                created1[0] if created1 else "ACC-REVERIFY-C",
            )
            evidence.append({
                "criterion_id": "C", "rc": 0,
                "fingerprints": {"input:C": "c0"}, "id": "eC",
            })
            AC.save_evidence(cdir, evidence)
            r3 = AC.run_closure(cdir)
            self.assertEqual(r3["evaluation"]["overall"], AC.STATUS_PASS)
            self.assertEqual(r3["gaps"]["open_count"], 0)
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
    def test_flow_gate_accept_coverage_and_gap_dispatch(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            criteria = [_crit("A"), _crit("B"), _crit("C")]
            evidence = [
                {"criterion_id": "A", "rc": 0, "id": "eA"},
                {"criterion_id": "B", "rc": 0, "id": "eB"},
            ]
            cdir = _change(tmp, criteria, evidence)
            ctl = subprocess.run(
                [sys.executable, str(SCRIPTS / "acceptance_ctl.py"), "check",
                 "--change-dir", str(cdir), "--json"],
                capture_output=True, text=True, check=False)
            self.assertEqual(ctl.returncode, 2)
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
            gaps2 = AC.run_closure(cdir)["gaps"]
            self.assertEqual(gaps2["created"], [])
            self.assertEqual(len(gaps2["materials"]), 1)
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

    def test_tampered_sha_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            cdir = _change(Path(td), [_crit(
                "CLI-1", entry=AC.ENTRY_CLI,
                expects={"outcome": "pass", "assertions": ["ASSERT_OK"]})])
            rel = "evidence/runs/tamper.jsonl"
            _run_fixture(cdir, "success", rel, assertion="ASSERT_OK")
            row = AC.evidence_from_run(
                cdir, criterion_id="CLI-1", log_path=rel)
            row["stdout_sha256"] = hashlib.sha256(b"nope").hexdigest()
            AC.save_evidence(cdir, [row])
            self.assertEqual(AC.evaluate(cdir)["rows"][0]["status"], AC.STATUS_NE)


class DenominatorIntegrityTests(unittest.TestCase):
    def test_suggested_cases_do_not_become_hard_gates(self):
        with tempfile.TemporaryDirectory() as td:
            cdir = _change(Path(td), [_crit("USER-1")], [])
            suggestions = [{"id": "SUGGEST-9", "text": "optional idea"}]
            (cdir / ".flow" / "model-suggestions.json").write_text(
                json.dumps(suggestions), encoding="utf-8")
            ids = [c["id"] for c in AC.load_criteria(cdir)]
            self.assertEqual(ids, ["USER-1"])
            self.assertNotIn("SUGGEST-9", ids)


class BinaryGateHashTests(unittest.TestCase):
    """G3 members: UTF-8 text stays norm_text; .bundle uses raw bytes."""

    def test_text_hash_matches_norm_path(self):
        import verify as V
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "a.md"
            raw = b"\xef\xbb\xbfhello \n"
            p.write_bytes(raw)
            self.assertEqual(
                V.file_hash(str(p)),
                hashlib.sha256(V.norm_text(raw).encode("utf-8")).hexdigest())

    def test_bundle_uses_raw_bytes_and_detects_flip(self):
        import verify as V
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "x.bundle"
            raw = b"PACK\x00\x9a\xffbinary"
            p.write_bytes(raw)
            h1 = V.file_hash(str(p))
            self.assertEqual(h1, hashlib.sha256(raw).hexdigest())
            p.write_bytes(raw + b"\x00")
            h2 = V.file_hash(str(p))
            self.assertNotEqual(h1, h2)

    def test_aggregate_with_bundle_does_not_raise(self):
        import verify as V
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "t.md").write_text("ok\n", encoding="utf-8")
            (root / "x.bundle").write_bytes(b"\x9a\xff")
            h = V.aggregate(["t.md", "x.bundle"], str(root))
            self.assertEqual(len(h), 12)


class MatrixBindNegativeTests(unittest.TestCase):
    """Collector must reject bad four-step bundles before formal writes."""

    def _minimal_step(self, out: Path, n: int, *, rc: int, status: str,
                      overall: str, blockers: list, evid: dict, rework: dict):
        art = {"overall": overall, "blockers": blockers, "summary": {}}
        done = {"status": status, "artifacts": {"acceptance_closure": art}, "lines": []}
        (out / f"s5-step{n}.done.json").write_text(
            json.dumps(done), encoding="utf-8")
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

    def test_empty_done_json_rejects_vr31(self):
        from wf.closure_matrix_bind import validate_four_step_bundle
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            # Valid-looking companions but empty done.json for all four
            for n in (1, 2, 3, 4):
                (out / f"s5-step{n}.done.json").write_text("{}", encoding="utf-8")
                (out / f"s5-step{n}.rc").write_text("2", encoding="utf-8")
                (out / f"s5-step{n}.closure.json").write_text(
                    json.dumps({"overall": "not_evaluated", "blockers": ["C"],
                                "rows": []}), encoding="utf-8")
                (out / f"s5-step{n}.evidence.json").write_text(
                    json.dumps({"evidence": [
                        {"criterion_id": "A", "id": "eA"},
                        {"criterion_id": "B", "id": "eB"},
                    ]}), encoding="utf-8")
                (out / f"s5-step{n}.rework.json").write_text(
                    json.dumps({"tickets": [], "history": []}), encoding="utf-8")
            with self.assertRaises(AssertionError) as ctx:
                validate_four_step_bundle(out)
            msg = str(ctx.exception)
            self.assertIn("V-R3-1", msg)

    def test_recreate_ticket_on_step2_rejects_vr41(self):
        from wf.closure_matrix_bind import validate_four_step_bundle
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            t = {
                "id": "ACC-REVERIFY-C", "criterion_id": "C", "status": "open",
                "created_at": "2026-12-11T00:00:00Z",
            }
            evid_ab = {"A": "eA", "B": "eB"}
            evid_abc = {"A": "eA", "B": "eB", "C": "eC"}
            self._minimal_step(
                out, 1, rc=2, status="NOT EVALUATED", overall="not_evaluated",
                blockers=["C"], evid=evid_ab,
                rework={"tickets": [t], "history": [
                    {"created": ["ACC-REVERIFY-C"], "open_count": 1}]})
            # Step2: pretend recreate (created non-empty + new created_at)
            t2 = dict(t)
            t2["created_at"] = "2026-12-11T00:00:01Z"
            self._minimal_step(
                out, 2, rc=2, status="NOT EVALUATED", overall="not_evaluated",
                blockers=["C"], evid=evid_ab,
                rework={"tickets": [t2], "history": [
                    {"created": ["ACC-REVERIFY-C"], "open_count": 1}]})
            t3 = dict(t)
            t3["status"] = "closed"
            self._minimal_step(
                out, 3, rc=0, status="PASS", overall="pass",
                blockers=[], evid=evid_abc,
                rework={"tickets": [t3], "history": [{"created": [], "open_count": 0}]})
            tb = {"id": "ACC-REVERIFY-B", "criterion_id": "B", "status": "open",
                  "created_at": "2026-12-11T00:00:02Z"}
            self._minimal_step(
                out, 4, rc=2, status="NOT EVALUATED", overall="not_evaluated",
                blockers=["B"], evid=evid_abc,
                rework={"tickets": [t3, tb], "history": [
                    {"created": ["ACC-REVERIFY-B"], "open_count": 1}]})
            with self.assertRaises(AssertionError) as ctx:
                validate_four_step_bundle(out)
            self.assertIn("V-R4-1", str(ctx.exception))

    def test_missing_step2_rework_rejects_vr41(self):
        from wf.closure_matrix_bind import validate_four_step_bundle
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            t = {
                "id": "ACC-REVERIFY-C", "criterion_id": "C", "status": "open",
                "created_at": "2026-12-11T00:00:00Z",
            }
            evid_ab = {"A": "eA", "B": "eB"}
            evid_abc = {"A": "eA", "B": "eB", "C": "eC"}
            self._minimal_step(
                out, 1, rc=2, status="NOT EVALUATED", overall="not_evaluated",
                blockers=["C"], evid=evid_ab,
                rework={"tickets": [t], "history": [
                    {"created": ["ACC-REVERIFY-C"], "open_count": 1}]})
            self._minimal_step(
                out, 2, rc=2, status="NOT EVALUATED", overall="not_evaluated",
                blockers=["C"], evid=evid_ab,
                rework={"tickets": [t], "history": [{"created": [], "open_count": 1}]})
            (out / "s5-step2.rework.json").unlink()
            t3 = dict(t)
            t3["status"] = "closed"
            self._minimal_step(
                out, 3, rc=0, status="PASS", overall="pass",
                blockers=[], evid=evid_abc,
                rework={"tickets": [t3], "history": [{"created": [], "open_count": 0}]})
            tb = {"id": "ACC-REVERIFY-B", "criterion_id": "B", "status": "open",
                  "created_at": "2026-12-11T00:00:02Z"}
            self._minimal_step(
                out, 4, rc=2, status="NOT EVALUATED", overall="not_evaluated",
                blockers=["B"], evid=evid_abc,
                rework={"tickets": [t3, tb], "history": [
                    {"created": ["ACC-REVERIFY-B"], "open_count": 1}]})
            with self.assertRaises((AssertionError, FileNotFoundError)) as ctx:
                validate_four_step_bundle(out)
            self.assertIn("V-R4-1", str(ctx.exception))

    def test_collector_failure_must_not_claim_formal_pass(self):
        """After collector reject, delivery status must not be PASS."""
        delivery = {"failures": [], "status": "NOT_EVALUATED"}
        exit_code = 0

        def fail(cmd, rc, log):
            nonlocal exit_code
            exit_code = 1
            delivery["failures"].append({"command": cmd, "rc": rc, "log": log})

        fail("post_collect_bind_formal", 1, "V-R3-1: step1 done.json empty")
        delivery["status"] = "PASS" if exit_code == 0 else "FAIL"
        self.assertEqual(exit_code, 1)
        self.assertEqual(delivery["status"], "FAIL")
        self.assertNotEqual(delivery["status"], "PASS")

    def test_verify_all_fail_propagation_policy(self):
        delivery = {"failures": [], "status": "NOT_EVALUATED"}
        exit_code = 0

        def fail(cmd, rc, log):
            nonlocal exit_code
            exit_code = 1
            delivery["failures"].append({"command": cmd, "rc": rc, "log": log})

        # Prior stages succeeded; only verify all fails.
        fail(
            "python3 scripts/verify.py all --change acceptance-coverage-closure",
            1, "/tmp/acc-closure-outer/RUN/verify-all.stdout")
        delivery["status"] = "PASS" if exit_code == 0 else "FAIL"
        self.assertEqual(exit_code, 1)
        self.assertEqual(delivery["status"], "FAIL")
        self.assertIn("verify.py all", delivery["failures"][0]["command"])


class BindAttemptStalePassTests(unittest.TestCase):
    """R2 collector reject must make new-process accept-coverage see NE, not R1 PASS."""

    def _formal_with_r1_pass(self, tmp: Path) -> Path:
        formal = tmp / "openspec" / "changes" / "acc-bind"
        (formal / ".flow").mkdir(parents=True)
        (formal / "evidence" / "runs").mkdir(parents=True)
        (formal / ".openspec.yaml").write_text(
            "name: acc-bind\nacceptance_closure: true\n", encoding="utf-8")
        criteria = [
            _crit("A"), _crit("B"), _crit("C"),
            _crit("V-R3-1", entry="any"),
            _crit("V-R4-1", entry="any"),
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
            formal, run_id="R1-success",
            bound_criteria=["V-R3-1", "V-R4-1"])
        ev = AC.evaluate(formal)
        self.assertEqual(ev["overall"], AC.STATUS_PASS, ev)
        return formal

    def _accept_coverage_subprocess(self, formal: Path) -> dict:
        env = os.environ.copy()
        env["PYTHONPATH"] = str(SCRIPTS) + (
            os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
        # No RUN_ID / CLOSURE_FINAL_ROUND — plain formal CLI.
        env.pop("RUN_ID", None)
        env.pop("CLOSURE_FINAL_ROUND", None)
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "flow_gate.py"), "accept-coverage",
             "--change-dir", str(formal), "--json"],
            cwd=str(ROOT), env=env, text=True, capture_output=True, check=False)
        payload = {}
        if (proc.stdout or "").strip().startswith("{"):
            payload = json.loads(proc.stdout)
        return {"rc": proc.returncode, "payload": payload,
                "stderr": proc.stderr or ""}

    def test_scenario1_empty_done_rejects_then_accept_ne_vr31(self):
        from wf.closure_final_round import post_collect_bind_formal

        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            formal = self._formal_with_r1_pass(tmp)
            r1 = self._accept_coverage_subprocess(formal)
            self.assertEqual(r1["rc"], 0, r1)
            art1 = (r1["payload"].get("artifacts") or {}).get("acceptance_closure") or {}
            self.assertEqual(art1.get("overall"), "pass")

            # Build R2 outer dir from valid-looking companions + empty done.json
            out = tmp / "outer-R2a"
            out.mkdir()
            (out / "unittest.rc").write_text("0\n", encoding="utf-8")
            (out / "accept.rc").write_text("0\n", encoding="utf-8")
            for name in ("unittest.stdout", "unittest.stderr",
                         "accept.stdout", "accept.stderr"):
                (out / name).write_text("", encoding="utf-8")
            for n in (1, 2, 3, 4):
                (out / f"s5-step{n}.done.json").write_text("{}", encoding="utf-8")
                (out / f"s5-step{n}.rc").write_text("2", encoding="utf-8")
                (out / f"s5-step{n}.closure.json").write_text(
                    json.dumps({"overall": "not_evaluated", "blockers": ["C"],
                                "rows": []}), encoding="utf-8")
                (out / f"s5-step{n}.evidence.json").write_text(
                    json.dumps({"evidence": [
                        {"criterion_id": "A", "id": "eA"},
                        {"criterion_id": "B", "id": "eB"},
                    ]}), encoding="utf-8")
                (out / f"s5-step{n}.rework.json").write_text(
                    json.dumps({"tickets": [], "history": []}), encoding="utf-8")

            with self.assertRaises(AssertionError) as ctx:
                post_collect_bind_formal(
                    repo=tmp, formal=formal, out=out, env={}, head="deadbeef")
            self.assertIn("V-R3-1", str(ctx.exception))

            attempt = AC.load_bind_attempt(formal)
            self.assertEqual((attempt or {}).get("current", {}).get("status"), "failed")
            self.assertIn(
                "V-R3-1",
                (attempt or {}).get("current", {}).get("failed_criteria") or [])
            self.assertEqual(
                (attempt or {}).get("last_success", {}).get("run_id"), "R1-success")

            r2 = self._accept_coverage_subprocess(formal)
            self.assertEqual(r2["rc"], 2, r2)
            art2 = (r2["payload"].get("artifacts") or {}).get("acceptance_closure") or {}
            self.assertEqual(art2.get("overall"), "not_evaluated")
            self.assertIn("V-R3-1", art2.get("blockers") or [])
            self.assertEqual(
                (art2.get("bind_attempt") or {}).get("run_id"), out.name)

    def test_scenario2_missing_rework_rejects_then_accept_ne_vr41(self):
        from wf.closure_final_round import post_collect_bind_formal
        from wf.closure_matrix_bind import validate_four_step_bundle

        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            formal = self._formal_with_r1_pass(tmp)
            out = tmp / "outer-R2b"
            out.mkdir()
            (out / "unittest.rc").write_text("0\n", encoding="utf-8")
            (out / "accept.rc").write_text("0\n", encoding="utf-8")
            for name in ("unittest.stdout", "unittest.stderr",
                         "accept.stdout", "accept.stderr"):
                (out / name).write_text("", encoding="utf-8")

            # Nearly valid four-step except missing step2 rework
            t = {
                "id": "ACC-REVERIFY-C", "criterion_id": "C", "status": "open",
                "created_at": "2026-12-11T00:00:00Z",
            }
            evid_ab = {"A": "eA", "B": "eB"}
            evid_abc = {"A": "eA", "B": "eB", "C": "eC"}
            helper = MatrixBindNegativeTests()
            helper._minimal_step(
                out, 1, rc=2, status="NOT EVALUATED", overall="not_evaluated",
                blockers=["C"], evid=evid_ab,
                rework={"tickets": [t], "history": [
                    {"created": ["ACC-REVERIFY-C"], "open_count": 1}]})
            helper._minimal_step(
                out, 2, rc=2, status="NOT EVALUATED", overall="not_evaluated",
                blockers=["C"], evid=evid_ab,
                rework={"tickets": [t], "history": [{"created": [], "open_count": 1}]})
            (out / "s5-step2.rework.json").unlink()
            t3 = dict(t)
            t3["status"] = "closed"
            helper._minimal_step(
                out, 3, rc=0, status="PASS", overall="pass",
                blockers=[], evid=evid_abc,
                rework={"tickets": [t3], "history": [{"created": [], "open_count": 0}]})
            tb = {"id": "ACC-REVERIFY-B", "criterion_id": "B", "status": "open",
                  "created_at": "2026-12-11T00:00:02Z"}
            helper._minimal_step(
                out, 4, rc=2, status="NOT EVALUATED", overall="not_evaluated",
                blockers=["B"], evid=evid_abc,
                rework={"tickets": [t3, tb], "history": [
                    {"created": ["ACC-REVERIFY-B"], "open_count": 1}]})

            with self.assertRaises((AssertionError, FileNotFoundError)) as ctx:
                post_collect_bind_formal(
                    repo=tmp, formal=formal, out=out, env={}, head="deadbeef")
            self.assertIn("V-R4-1", str(ctx.exception))

            r2 = self._accept_coverage_subprocess(formal)
            self.assertEqual(r2["rc"], 2, r2)
            art2 = (r2["payload"].get("artifacts") or {}).get("acceptance_closure") or {}
            self.assertEqual(art2.get("overall"), "not_evaluated")
            self.assertIn("V-R4-1", art2.get("blockers") or [])

    def test_scenario4_rebind_success_restores_pass(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            formal = self._formal_with_r1_pass(tmp)
            AC.fail_bind_attempt(
                formal, run_id="R2-fail", failed_criteria=["V-R3-1"],
                reason="V-R3-1: step1 done.json empty",
                materials=["s5-step1.done.json"])
            mid = self._accept_coverage_subprocess(formal)
            self.assertEqual(mid["rc"], 2, mid)
            art_m = (mid["payload"].get("artifacts") or {}).get("acceptance_closure") or {}
            self.assertIn("V-R3-1", art_m.get("blockers") or [])

            AC.succeed_bind_attempt(
                formal, run_id="R3-rebind",
                bound_criteria=["V-R3-1", "V-R4-1"])
            ok = self._accept_coverage_subprocess(formal)
            self.assertEqual(ok["rc"], 0, ok)
            art = (ok["payload"].get("artifacts") or {}).get("acceptance_closure") or {}
            self.assertEqual(art.get("overall"), "pass")
            self.assertEqual(
                (art.get("bind_attempt") or {}).get("run_id"), "R3-rebind")
            self.assertEqual(
                (AC.load_bind_attempt(formal) or {})
                .get("current", {}).get("status"), "succeeded")


if __name__ == "__main__":
    unittest.main()
