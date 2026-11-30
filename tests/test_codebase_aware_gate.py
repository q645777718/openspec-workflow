"""Main-flow codebase-aware gate: missing project knowledge must block Phase 1."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import flow_gate as FG  # noqa: E402


class GateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.change = self.tmp / "change"
        self.change.mkdir()
        (self.change / ".openspec.yaml").write_text(
            "name: probe\nstatus: aligned\ncodebase_aware: true\n", encoding="utf-8")
        self.target = self.tmp / "target"
        self.target.mkdir()

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_missing_profile_blocks_phase1(self):
        res = FG.build_res("probe")
        FG._codebase_aware_gate(str(self.change), str(self.target), "1", res)
        text = "\n".join(res.lines)
        self.assertNotEqual(res.status, "PASS")
        self.assertIn("缺项目画像", text)

    def test_unknown_architecture_requires_decision(self):
        import json
        import sys
        from pathlib import Path as P
        sys.path.insert(0, str(ROOT / "scripts"))
        from wf import project_discovery as PD
        from wf import architecture_profiler as AP
        (self.target / "pom.xml").write_text("<project/>", encoding="utf-8")
        (self.target / "src/main/java").mkdir(parents=True)
        (self.target / "src/main/java/A.java").write_text("class A {}", encoding="utf-8")
        PD.write_profile(self.target, ROOT)
        AP.write_profile(self.target, ROOT)
        (self.change / "evidence").mkdir()
        (self.change / "evidence" / "reuse-analysis.json").write_text(json.dumps({
            "decision": "NEW", "reason": "none", "candidates": [],
            "requirement": "需要幂等组件",
            "searches": [{"strategy": "a", "executed": True, "hits": ["x"]},
                         {"strategy": "b", "executed": True, "hits": ["y"]}],
        }), encoding="utf-8")
        res = FG.build_res("probe")
        FG._codebase_aware_gate(str(self.change), str(self.target), "1", res)
        text = "\n".join(res.lines)
        self.assertIn("重大决策", text)

    def test_missing_capability_field_still_enforced(self):
        # Current profile: deleting the field must not disable the gate.
        (self.change / ".openspec.yaml").write_text(
            "name: probe\nstatus: aligned\ncapability_profile: current-2026-11\n",
            encoding="utf-8")
        res = FG.build_res("probe")
        FG._codebase_aware_gate(str(self.change), str(self.target), "1", res)
        self.assertNotEqual(res.status, "PASS")
        self.assertIn("缺项目画像", "\n".join(res.lines))

    def test_self_declared_legacy_cannot_opt_out(self):
        # Pointing at an existing ADR is not authorization; the trusted registry
        # must name this exact change, workspace and capability subset.
        (self.change / ".openspec.yaml").write_text(
            "name: probe\nstatus: aligned\ncapability_profile: legacy\n"
            "legacy_source: docs/adr/0001-single-authoritative-state-and-reconcile.md\n"
            "legacy_reason: pre-policy fixture\ncodebase_aware: false\n", encoding="utf-8")
        res = FG.build_res("probe")
        FG._codebase_aware_gate(str(self.change), str(self.target), "1", res)
        self.assertNotEqual(res.status, "PASS")

    def test_registered_legacy_can_opt_out_in_scope(self):
        from wf import capabilities as CAP
        repo = self.tmp / "repo"
        (repo / "openspec" / "changes").mkdir(parents=True)
        (repo / "docs" / "adr").mkdir(parents=True)
        (repo / "docs" / "adr" / "0001-old.md").write_text("old", encoding="utf-8")
        change = repo / "openspec" / "changes" / "probe"
        change.mkdir()
        (change / ".openspec.yaml").write_text(
            "name: probe\nstatus: aligned\ncapability_profile: legacy\n"
            "legacy_source: docs/adr/0001-old.md\nlegacy_reason: pre-policy fixture\n"
            "codebase_aware: false\n", encoding="utf-8")
        CAP.register_legacy(repo, change="probe", source="docs/adr/0001-old.md",
                            caps=["codebase_aware"], reason="pre-policy",
                            approved_by="human:test")
        res = FG.build_res("probe")
        FG._codebase_aware_gate(str(change), str(self.target), "1", res)
        self.assertEqual(res.status, "PASS")

    def test_missing_legacy_source_cannot_opt_out(self):
        (self.change / ".openspec.yaml").write_text(
            "name: probe\nstatus: aligned\ncapability_profile: legacy\n"
            "codebase_aware: false\n", encoding="utf-8")
        res = FG.build_res("probe")
        FG._codebase_aware_gate(str(self.change), str(self.target), "1", res)
        self.assertNotEqual(res.status, "PASS")


if __name__ == "__main__":
    unittest.main()
