"""Regression tests for the final-hardening change (FH01—FH08).

Each test maps to a reverse sample from the defect report; the paired positive
sample lives next to it so a fix cannot pass by rejecting everything.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import flow_gate as FG  # noqa: E402
from wf import audit as AUDIT  # noqa: E402
from wf import capabilities as CAP  # noqa: E402
from wf import code_assets as CA  # noqa: E402
from wf import context_governance as GOV  # noqa: E402


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class CostGovernanceTests(unittest.TestCase):
    def test_cost_budget_overrun_fails_verify(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = AUDIT.CostLedger(Path(tmp) / "cost.json", {"tokens": 1000, "cost": 1.0})
            ledger.reserve("k1", 10, 0.0)
            ledger.commit("k1", 10, 2.0)
            ok, problems = ledger.verify()
            self.assertFalse(ok)
            self.assertIn("committed cost exceed budget", problems)

    def test_cost_within_budget_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = AUDIT.CostLedger(Path(tmp) / "cost.json", {"tokens": 1000, "cost": 1.0})
            ledger.reserve("k1", 10, 0.5)
            ledger.commit("k1", 10, 0.5)
            self.assertTrue(ledger.verify()[0])

    def test_duplicate_usage_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = AUDIT.CostLedger(Path(tmp) / "cost.json", {"tokens": 1000, "cost": 10.0})
            ledger.reserve("k1", 10, 0.0)
            ledger.commit("k1", 10, 1.0)
            ledger.commit("k1", 10, 1.0)
            totals = ledger.totals()
            self.assertEqual(totals["entries"], 1)
            self.assertAlmostEqual(totals["committed_cost"], 1.0)

    def test_unpriced_cost_requires_price_when_budget_set(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = AUDIT.CostLedger(Path(tmp) / "cost.json", {"tokens": 1000, "cost": 1.0})
            with self.assertRaises(ValueError):
                ledger.reserve("k1", 10, 0.0, priced=False)

    def test_zero_call_ledger_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = AUDIT.CostLedger(Path(tmp) / "cost.json", {"tokens": 10, "cost": 1.0})
            ledger.mark_zero_calls()
            self.assertTrue(ledger.verify()[0])
            self.assertTrue(ledger.totals()["zero_calls"])

    def test_concurrent_reserve_cannot_exceed_budget(self):
        import subprocess
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "cost.json"
            AUDIT.CostLedger(path, {"tokens": 100, "cost": 0.0})
            code = (
                "import sys, time; sys.path.insert(0, %r)\n"
                "from pathlib import Path\n"
                "from wf import audit as A\n"
                "L=A.CostLedger(Path(%r), {'tokens':100,'cost':0.0})\n"
                "try:\n"
                "    L.reserve(sys.argv[1], 60)\n"
                "    time.sleep(0.2)\n"
                "    print('OK')\n"
                "except ValueError:\n"
                "    print('REJECTED')\n"
            ) % (str(ROOT / "scripts"), str(path))
            procs = [subprocess.Popen([sys.executable, "-c", code, f"k{i}"],
                                      stdout=subprocess.PIPE, text=True)
                     for i in range(2)]
            outs = sorted(p.communicate()[0].strip() for p in procs)
            self.assertEqual(outs, ["OK", "REJECTED"])
            self.assertLessEqual(AUDIT.CostLedger(path, {"tokens": 100}).totals()["reserved_tokens"], 100)


class AuditEvidenceTests(unittest.TestCase):
    def test_file_lock_fallback_without_fcntl(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(AUDIT, "fcntl", None):
                with AUDIT.file_lock(Path(tmp) / "lock"):
                    pass
            self.assertTrue((Path(tmp) / "lock").exists())

    def _verify(self, run_dir: Path) -> tuple[int, dict]:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "workflow_ctl.py"), "verify",
             "--run-dir", str(run_dir), "--json"],
            capture_output=True, text=True)
        return proc.returncode, json.loads(proc.stdout)

    def test_missing_run_dir_is_not_started(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, payload = self._verify(Path(tmp) / "missing")
            self.assertEqual(code, 1)
            self.assertEqual(payload["status"], "NOT_STARTED")
            self.assertFalse(payload["verified"])

    def test_empty_run_dir_is_incomplete(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp)
            write(run_dir / "run.json", json.dumps({"run_id": "r1", "status": "completed"}))
            code, payload = self._verify(run_dir)
            self.assertEqual(code, 1)
            self.assertEqual(payload["status"], "INCOMPLETE")

    def test_running_run_is_not_verified(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp)
            write(run_dir / "run.json", json.dumps({"run_id": "r1", "status": "running"}))
            write(run_dir / "evidence.json", "[]")
            write(run_dir / "cost-ledger.json", json.dumps({"zero_calls": True}))
            AUDIT.AuditLog(run_dir / "audit.jsonl").append("run-start", {"p": 3})
            code, payload = self._verify(run_dir)
            self.assertEqual(code, 2)
            self.assertEqual(payload["status"], "RUNNING")
            self.assertFalse(payload["verified"])


class CapabilityPolicyTests(unittest.TestCase):
    def _change(self, tmp: str, body: str) -> Path:
        change = Path(tmp) / "change"
        change.mkdir()
        write(change / ".openspec.yaml", body)
        return change

    def test_current_profile_missing_field_still_enabled(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = self._change(tmp, "name: c\ncapability_profile: current-2026-11\n")
            self.assertTrue(CAP.enabled(str(change), "requirement_hardening"))
            self.assertTrue(CAP.enabled(str(change), "codebase_aware"))

    def test_current_profile_false_cannot_disable(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = self._change(
                tmp, "name: c\ncapability_profile: current-2026-11\nrequirement_hardening: false\n")
            resolved = CAP.resolve(str(change))
            self.assertTrue(resolved["requirement_hardening"]["enabled"])
            self.assertEqual(resolved["requirement_hardening"]["source"], "mandatory-override")

    def test_unset_profile_still_enforces(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = self._change(tmp, "name: c\n")
            self.assertTrue(CAP.is_current_profile(str(change)))
            self.assertTrue(CAP.enabled(str(change), "decision_gate"))

    def test_quoted_profile_still_enforces(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = self._change(tmp, 'name: c\ncapability_profile: "current-2026-11"\n')
            self.assertTrue(CAP.is_current_profile(str(change)))

    def test_legacy_with_missing_source_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = self._change(
                tmp, "name: c\ncapability_profile: legacy\n"
                     "legacy_source: docs/adr/does-not-exist.md\nlegacy_reason: test\n"
                     "requirement_hardening: false\n")
            self.assertTrue(CAP.enabled(str(change), "requirement_hardening"))
            self.assertTrue(CAP.is_current_profile(str(change)))

    def test_legacy_source_outside_allowed_roots_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = self._change(
                tmp, "name: c\ncapability_profile: legacy\nlegacy_source: README.md\n"
                     "legacy_reason: test\nrequirement_hardening: false\n")
            self.assertTrue(CAP.enabled(str(change), "requirement_hardening"))

    def test_legacy_without_reason_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = self._change(
                tmp, "name: c\ncapability_profile: legacy\n"
                     "legacy_source: docs/adr/0001-single-authoritative-state-and-reconcile.md\n"
                     "requirement_hardening: false\n")
            self.assertTrue(CAP.enabled(str(change), "requirement_hardening"))

    def test_self_declared_legacy_with_source_is_rejected(self):
        # A change cannot grant itself legacy status by pointing at an archived
        # file. Only a repo-level HMAC-signed registry entry may narrow a
        # mandatory capability (see tests/test_trusted_evidence_and_legacy.py).
        with tempfile.TemporaryDirectory() as tmp:
            change = self._change(
                tmp, "name: c\ncapability_profile: legacy\n"
                     "legacy_source: docs/adr/0001-single-authoritative-state-and-reconcile.md\n"
                     "legacy_reason: pre-policy change\nrequirement_hardening: false\n")
            self.assertTrue(CAP.enabled(str(change), "requirement_hardening"))

    def test_legacy_without_source_stays_enabled(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = self._change(
                tmp, "name: c\ncapability_profile: legacy\nrequirement_hardening: false\n")
            self.assertTrue(CAP.enabled(str(change), "requirement_hardening"))


class ReuseVerificationTests(unittest.TestCase):
    def setUp(self):
        self.analysis = {"decision": "REUSE",
                         "candidates": [{"symbol": "CurrencyFormatter",
                                         "file": "CurrencyFormatter.java"}]}

    def assert_rejected(self, text: str):
        result = CA.verify_applied(self.analysis, text)
        self.assertFalse(result["ok"], result)

    def assert_accepted(self, text: str):
        result = CA.verify_applied(self.analysis, text)
        self.assertTrue(result["ok"], result)

    def test_comment_mention_is_not_reuse(self):
        self.assert_rejected("// CurrencyFormatter could be used later\nclass NewFormatter {}")

    def test_def_named_like_candidate_is_not_reuse(self):
        self.assert_rejected("def CurrencyFormatter(x):\n    return x")

    def test_hash_comment_is_not_reuse(self):
        self.assert_rejected("# CurrencyFormatter could be used later\nclass NewFormatter {}")

    def test_string_literal_is_not_reuse(self):
        self.assert_rejected('String s = "CurrencyFormatter";')

    def test_unused_import_is_not_reuse(self):
        self.assert_rejected("import com.x.CurrencyFormatter;\nclass N {}")

    def test_local_declaration_is_not_reuse(self):
        self.assert_rejected("class CurrencyFormatter {}")

    def test_real_constructor_is_reuse(self):
        self.assert_accepted("class N { Object o = new CurrencyFormatter(); }")

    def test_real_injection_is_reuse(self):
        self.assert_accepted(
            "class N { @Autowired CurrencyFormatter fmt; void g(){ fmt.format(1); } }")

    def test_inheritance_is_reuse(self):
        self.assert_accepted("class N extends CurrencyFormatter {}")

    def test_new_with_only_executed_flag_is_rejected(self):
        result = CA.verify_applied(
            {"decision": "NEW", "reason": "x",
             "searches": [{"executed": True}, {"executed": True}]}, "class X {}")
        self.assertFalse(result["ok"])

    def test_new_with_trusted_search_evidence_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "target"
            write(target / "src/A.java", "class A {}")
            s1 = CA.record_search(target, ROOT, query_type="content-scan", query="formatter",
                                  tool="content-scan", owner="arch", requirement="r")
            s2 = CA.record_search(target, ROOT, query_type="path-scan", query="formatter",
                                  tool="path-scan", owner="arch", requirement="r")
            analysis = {"decision": "NEW", "reason": "no candidate",
                        "target": str(target.resolve()),
                        "fingerprint": s1["fingerprint"], "searches": [s1, s2]}
            self.assertTrue(CA.verify_applied(analysis, "class X {}")["ok"])


class ContextIsolationTests(unittest.TestCase):
    POLICY = {"fresh_context": {"phases": [4], "roles": ["reviewer"]}}

    def test_mandatory_isolation_rejects_weaker_explicit(self):
        with self.assertRaises(Exception):
            GOV.strategy_for(4, "reviewer", {}, self.POLICY, explicit="ARTIFACT_ONLY")

    def test_mandatory_isolation_returns_fresh_context(self):
        self.assertEqual(GOV.strategy_for(4, "reviewer", {}, self.POLICY), "FRESH_CONTEXT")

    def test_explicit_still_works_when_not_mandatory(self):
        self.assertEqual(GOV.strategy_for(3, "dev", {}, self.POLICY, explicit="SESSION_RESUME"),
                         "SESSION_RESUME")


class RequirementGateTests(unittest.TestCase):
    def test_gate_enabled_without_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = Path(tmp) / "c"
            change.mkdir()
            write(change / ".openspec.yaml", "name: c\n")
            self.assertTrue(FG._requirement_hardening(str(change)))

    def test_gate_not_disabled_by_false_on_current_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            change = Path(tmp) / "c"
            change.mkdir()
            write(change / ".openspec.yaml",
                  "name: c\ncapability_profile: current-2026-11\nrequirement_hardening: false\n")
            self.assertTrue(FG._requirement_hardening(str(change)))


if __name__ == "__main__":
    unittest.main()
