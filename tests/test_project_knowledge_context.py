"""Project knowledge (L1/L2) must reach expert context under role permissions."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from wf import context_governance as GOV  # noqa: E402
from wf.errors import Rejected  # noqa: E402


class ProjectKnowledgeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.change = self.tmp / "change"
        (self.change / ".flow").mkdir(parents=True)
        (self.change / ".flow" / "rules-phase-3.md").write_text("rules")
        (self.change / ".flow" / "rules-phase-2.md").write_text("rules")
        (self.change / "evidence").mkdir()
        (self.change / "evidence" / "reuse-analysis.json").write_text(
            '{"decision":"REUSE","marker":"reuse-marker"}')
        (self.change / ".flow" / "requirements.json").write_text(
            '{"baseline":{"hash":"abc","status":"confirmed"},"marker":"requirement-marker"}')
        self.target = self.tmp / "target"
        (self.target / ".openspec").mkdir(parents=True)
        (self.target / ".openspec" / "project-profile.json").write_text(
            '{"kind":"project-profile","marker":"profile-marker"}')
        (self.target / ".openspec" / "architecture-profile.json").write_text(
            '{"project_style":"ddd"}')
        (self.target / ".openspec" / "code-assets.json").write_text('{"assets":[]}')

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _task(self, **over):
        task = {"task_id": "T1", "owner": "engineering-backend-architect",
                "inputs": [], "depends_on": []}
        task.update(over)
        return task

    def test_project_knowledge_in_artifact_only(self):
        out = GOV.assemble(self.change, ROOT, phase=3, task=self._task(), target=self.target)
        self.assertIn("project_profile", out["layers"])
        self.assertIn("architecture_profile", out["layers"])
        self.assertIn("code_assets", out["layers"])
        self.assertIn("reuse_analysis", out["layers"])
        self.assertIn("requirement_baseline", out["layers"])
        self.assertIn("profile-marker", out["text"])

    def test_project_knowledge_in_fresh_context(self):
        out = GOV.assemble(self.change, ROOT, phase=2, task=self._task(
            owner="engineering-code-reviewer"), target=self.target)
        self.assertEqual(out["strategy"], "FRESH_CONTEXT")
        self.assertIn("project_profile", out["layers"])

    def test_role_specific_knowledge(self):
        pm = GOV.assemble(self.change, ROOT, phase=3, task=self._task(
            owner="product-manager"), target=self.target)
        self.assertIn("project_profile", pm["layers"])
        self.assertNotIn("architecture_profile", pm["layers"])
        arch = GOV.assemble(self.change, ROOT, phase=3, task=self._task(), target=self.target)
        self.assertIn("architecture_profile", arch["layers"])

    def test_codegraph_query_is_default(self):
        out = GOV.assemble(self.change, ROOT, phase=3, task=self._task(
            goal="order export currency"), target=self.target)
        self.assertIn("codegraph", out["layers"])

    def test_fresh_context_still_rejects_session(self):
        with self.assertRaises(Rejected):
            GOV.assemble(self.change, ROOT, phase=2, task=self._task(
                owner="engineering-code-reviewer"), target=self.target,
                session_record={"session_id": "s1", "messages": []})


if __name__ == "__main__":
    unittest.main()
