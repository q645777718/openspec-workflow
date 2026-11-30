"""Expert context governance: strategies, handoff completeness, contamination,
permissions, session resume, budgets and provenance."""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _legacy_fixture import register_legacy_fixture  # noqa: E402

from wf import context_governance as GOV  # noqa: E402
from wf import session as SESSION  # noqa: E402
from wf.errors import Rejected  # noqa: E402


def handoff(**over):
    base = {
        "artifacts": [{"path": "design.md", "version": "rev:abc123", "sha256": "a" * 64,
                       "summary": "design decision record"}],
        "decisions": [{"id": "D1", "statement": "Use REST instead of gRPC",
                       "basis": "team expertise and a 200ms latency budget", "status": "accepted"}],
        "decision_basis": ["latency budget 200ms from design.md"],
        "constraints": ["No new external runtime dependency"],
        "dependencies": [],
        "acceptance": ["API returns 200 within 200ms"],
        "risks": [{"id": "R1", "statement": "Provider outage",
                   "mitigation": "retry with bounded backoff"}],
    }
    base.update(over)
    return base


def task(tid="T01", owner="engineering-backend-architect", deps=(), **over):
    base = {
        "task_id": tid, "title": f"task {tid}", "goal": "deliver a governed slice",
        "scope": "only the governed slice", "owner": owner,
        "inputs": [{"artifact": "execution-contract.md", "version": "revision:abc12345"}],
        "outputs": ["src/a.py"], "acceptance": ["works"], "depends_on": list(deps),
        "write_set": ["src/a.py"], "test_command": "python3 -c 'print(1)'",
        "expected_evidence": ["evidence/T01.md"], "collaboration": "serial",
        "status": "pending",
        "status_log": [{"at": "2026-01-01T00:00:00Z", "from": "", "to": "pending", "reason": "created"}],
    }
    base.update(over)
    return base


class Fixture:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name).resolve()
        self.change = self.base / "change"
        (self.change / ".flow").mkdir(parents=True)
        (self.change / ".flow/rules-phase-3.md").write_text("RULES: never leak sessions")
        (self.change / ".flow/rules-phase-4.md").write_text("REVIEW RULES: fresh context only")
        (self.change / "design.md").write_text("DESIGN: REST with 200ms budget")
        (self.change / "acceptance-samples.md").write_text("ACCEPTANCE: 200ms")
        (self.change / "execution-contract.md").write_text("CONTRACT: T01/T02")
        (self.change / "specs").mkdir()
        (self.change / "specs/spec.md").write_text("SPEC: endpoint returns 200")
        (self.change / "evidence").mkdir()
        (self.change / "evidence/test-results.md").write_text("tests: pass")

    def graph(self, tasks):
        return {"version": 1, "change": "demo", "authority": "workpad",
                "context_governance": {"enabled": True},
                "collaboration": {"mode": "serial", "rationale": "one task; serial by design", "platform_supports_parallel": False},
                "tasks": list(tasks)}

    def cleanup(self):
        self.tmp.cleanup()


class StrategyTests(unittest.TestCase):
    def setUp(self):
        self.fx = Fixture()
        self.addCleanup(self.fx.cleanup)
        self.policy = GOV.load_policy(ROOT, self.fx.change)

    def test_defaults_and_overrides(self):
        impl = task()
        self.assertEqual(GOV.strategy_for(3, "engineering-backend-architect", impl, self.policy),
                         "ARTIFACT_ONLY")
        self.assertEqual(GOV.strategy_for(2, "project-manager-senior", impl, self.policy),
                         "FRESH_CONTEXT")
        self.assertEqual(GOV.strategy_for(4, "engineering-code-reviewer", impl, self.policy),
                         "FRESH_CONTEXT")
        self.assertEqual(GOV.strategy_for(3, "engineering-code-reviewer", impl, self.policy),
                         "FRESH_CONTEXT")
        self.assertEqual(GOV.strategy_for(3, "engineering-backend-architect", impl, self.policy,
                                          retry=True, has_session=True), "SESSION_RESUME")
        self.assertEqual(GOV.strategy_for(3, "engineering-backend-architect", impl, self.policy,
                                          explicit="SELECTIVE_CONTEXT"), "SELECTIVE_CONTEXT")
        with self.assertRaises(Rejected):
            GOV.strategy_for(3, "x", impl, self.policy, explicit="BOGUS")


class AssemblerTests(unittest.TestCase):
    def setUp(self):
        self.fx = Fixture()
        self.addCleanup(self.fx.cleanup)
        self.upstream = task("T00", handoff={"artifact": "evidence/T00.md", "open_items": [],
                                             "blockers": [], "context": handoff()})
        self.child = task("T01", deps=("T00",))
        self.reviewer = task("T02", owner="engineering-code-reviewer", deps=("T01",))
        self.graph = self.fx.graph([self.upstream, self.child, self.reviewer])

    def test_artifact_only_carries_decisions_but_no_session(self):
        result = GOV.assemble(self.fx.change, ROOT, phase=3, task=self.child, graph=self.graph)
        self.assertEqual(result["strategy"], "ARTIFACT_ONLY")
        self.assertIn("Use REST instead of gRPC", result["text"])
        self.assertIn("latency budget 200ms", result["text"])
        self.assertIn("No new external runtime dependency", result["text"])
        self.assertIn("API returns 200 within 200ms", result["text"])
        self.assertNotIn("messages", result["text"].lower())
        prov = result["provenance"]
        for field in ("strategy", "sources", "content_hashes", "parent_task", "child_task",
                      "session_id", "token_estimate", "checks"):
            self.assertIn(field, prov)
        self.assertEqual(prov["parent_task"], "T00")
        self.assertEqual(prov["child_task"], "T01")
        self.assertEqual(prov["checks"]["contamination"], "clean")

    def test_missing_decisions_rejected(self):
        broken = dict(self.upstream)
        broken["handoff"] = {**self.upstream["handoff"],
                             "context": handoff(decisions=[], decision_basis=[])}
        graph = self.fx.graph([broken, self.child, self.reviewer])
        with self.assertRaises(Rejected):
            GOV.assemble(self.fx.change, ROOT, phase=3, task=self.child, graph=graph)

    def test_fresh_context_excludes_handoff_and_rejects_session(self):
        result = GOV.assemble(self.fx.change, ROOT, phase=4, task=self.reviewer, graph=self.graph)
        self.assertEqual(result["strategy"], "FRESH_CONTEXT")
        self.assertNotIn("Use REST instead of gRPC", result["text"])
        self.assertNotIn("handoff", result["layers"])
        with self.assertRaises(Rejected):
            GOV.assemble(self.fx.change, ROOT, phase=4, task=self.reviewer, graph=self.graph,
                         session_record={"session_id": "s1", "messages": [{"role": "user", "content": "x"}]})

    def test_contamination_in_handoff_is_rejected(self):
        poisoned = dict(self.upstream)
        poisoned["handoff"] = {**self.upstream["handoff"],
                               "context": handoff(decisions=[{
                                   "id": "D1", "statement": "leak [[REVIEWER-DRAFT]]",
                                   "basis": "latency budget 200ms", "status": "accepted"}])}
        graph = self.fx.graph([poisoned, self.child, self.reviewer])
        with self.assertRaises(Rejected):
            GOV.assemble(self.fx.change, ROOT, phase=3, task=self.child, graph=graph)

    def test_marker_in_specs_is_test_data_not_contamination(self):
        (self.fx.change / "specs/spec.md").write_text("SPEC quotes [[REVIEWER-DRAFT]] as a test token")
        result = GOV.assemble(self.fx.change, ROOT, phase=4, task=self.reviewer, graph=self.graph)
        self.assertEqual(result["strategy"], "FRESH_CONTEXT")

    def test_handoff_missing_decisions_rejected_even_without_graph_flag(self):
        broken = dict(self.upstream)
        broken["handoff"] = {**self.upstream["handoff"],
                             "context": handoff(decisions=[], decision_basis=[])}
        graph = self.fx.graph([broken, self.child, self.reviewer])
        graph.pop("context_governance")
        with self.assertRaises(Rejected):
            GOV.assemble(self.fx.change, ROOT, phase=3, task=self.child, graph=graph)

    def test_cross_role_artifact_only(self):
        frontend = task("T02", owner="engineering-frontend-developer", deps=("T00",))
        graph = self.fx.graph([self.upstream, frontend])
        result = GOV.assemble(self.fx.change, ROOT, phase=3, task=frontend, graph=graph)
        self.assertIn("Use REST instead of gRPC", result["text"])
        self.assertEqual(result["strategy"], "ARTIFACT_ONLY")

    def test_selective_context_and_unauthorized_source(self):
        result = GOV.assemble(self.fx.change, ROOT, phase=3, task=self.child, graph=self.graph,
                              strategy="SELECTIVE_CONTEXT", selected_sources=["design"])
        self.assertIn("DESIGN: REST", result["text"])
        self.assertNotIn("SPEC: endpoint", result["text"])
        with self.assertRaises(Rejected):
            GOV.assemble(self.fx.change, ROOT, phase=3, task=self.reviewer, graph=self.graph,
                         strategy="SELECTIVE_CONTEXT", selected_sources=["codegraph"])

    def test_session_resume_valid_and_mismatch(self):
        store = SESSION.SessionStore(self.fx.base / "run")
        record = store.save(task_id="T01", owner="engineering-backend-architect",
                            session_id="sess-1", task_version="v1", input_hash="i1",
                            gate_hash="g1", messages=[{"role": "user", "content": "[[IMPLEMENTER-PRIVATE]]"}])
        ok, _ = store.validate(record, task_id="T01", owner="engineering-backend-architect",
                               task_version="v1", input_hash="i1", gate_hash="g1")
        self.assertTrue(ok)
        ok, reasons = store.validate(record, task_id="T01", owner="engineering-backend-architect",
                                     task_version="v1", input_hash="DIFFERENT", gate_hash="g1")
        self.assertFalse(ok)
        self.assertTrue(any("input_hash" in r for r in reasons))
        result = GOV.assemble(self.fx.change, ROOT, phase=3, task=self.child, graph=self.graph,
                              strategy="SESSION_RESUME", session_record=record)
        self.assertEqual(result["strategy"], "SESSION_RESUME")
        self.assertIn("[[IMPLEMENTER-PRIVATE]]", result["text"])
        self.assertEqual(result["provenance"]["session_id"], "sess-1")

    def test_budget_preserves_handoff_and_rejects_if_required_exceeds(self):
        # A huge optional evidence layer is dropped before the required handoff.
        (self.fx.change / "evidence/huge.md").write_text("X" * 60000)
        policy = GOV.load_policy(ROOT, self.fx.change)
        base = GOV.assemble(self.fx.change, ROOT, phase=3, task=self.child, graph=self.graph)
        required_tokens = base["provenance"]["token_estimate"]
        result = GOV.assemble(self.fx.change, ROOT, phase=3, task=self.child, graph=self.graph,
                              token_budget=required_tokens)
        self.assertEqual(result["provenance"]["checks"]["required_preserved"], "handoff" not in
                         result["provenance"]["checks"]["dropped"])
        with self.assertRaises(Rejected):
            GOV.assemble(self.fx.change, ROOT, phase=3, task=self.child, graph=self.graph,
                         token_budget=1)

    def test_corrupt_session_rejected(self):
        store = SESSION.SessionStore(self.fx.base / "run")
        store.save(task_id="T01", owner="engineering-backend-architect", session_id="s",
                   task_version="v", input_hash="i", gate_hash="g", messages=[])
        path = next((self.fx.base / "run/sessions").glob("*.json"))
        data = json.loads(path.read_text())
        data["task_version"] = "tampered"
        path.write_text(json.dumps(data))
        with self.assertRaises(Rejected):
            store.load("T01", "engineering-backend-architect")


if __name__ == "__main__":
    unittest.main()


class ControllerIntegrationTests(unittest.TestCase):
    """W.execute must choose strategies and persist/restore sessions end to end."""

    def setUp(self):
        import argparse, shutil, subprocess
        import verify as V
        import workflow_run as W
        self.W = W
        self.argparse = argparse
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()
        self.target = self.base / "target"
        self.change = self.target / "openspec/changes/demo"
        self.target.mkdir()
        self.git("init")
        self.git("config", "user.name", "test")
        self.git("config", "user.email", "test@example.invalid")
        shutil.copytree(ROOT / "docs/testing/evidence/risk-profile-demo", self.change)
        register_legacy_fixture(self.target, self.change.name)
        (self.target / "src").mkdir()
        (self.target / "src/a.py").write_text("VALUE=1\n")
        self.git("add", "-A")
        self.git("commit", "-m", "base")
        self.task = {
            "task_id": "T01", "title": "governed slice", "goal": "deliver governed slice",
            "scope": "src only", "owner": "engineering-backend-architect",
            "inputs": [{"artifact": "execution-contract.md", "version": "revision:abcdef123456"}],
            "outputs": ["src/a.py"], "acceptance": ["VALUE becomes 2"], "depends_on": [],
            "write_set": ["src/"], "test_command": "python3 -c \"print('ok')\"",
            "expected_evidence": ["evidence/T01.md"], "collaboration": "serial",
            "status": "pending",
            "status_log": [{"at": "2026-01-01T00:00:00Z", "from": "", "to": "pending", "reason": "created"}],
        }
        graph = {"version": 1, "change": "demo", "authority": "workpad",
                 "context_governance": {"enabled": True},
                 "collaboration": {"mode": "serial", "rationale": "one task; serial by design", "platform_supports_parallel": False},
                 "tasks": [self.task]}
        (self.change / "task-graph.json").write_text(json.dumps(graph))
        self.set_baselines()
        self.run_dir = self.base / "run"
        self.requests = []

    def git(self, *args):
        import subprocess
        return subprocess.run(["git", "-C", str(self.target), *args], check=True,
                              capture_output=True, text=True)

    def set_baselines(self):
        import verify as V
        path = self.change / "workpad.md"
        lines = path.read_text().splitlines()
        paths = V.load_gate_paths(str(ROOT))
        for i, line in enumerate(lines):
            if line.startswith(("| G0 ", "| G2 ")):
                cells = line.split("|")
                gid = cells[1].strip()
                rels = V.gate_files(paths, gid, "demo", str(self.target))
                cells[3] = " " + V.aggregate(rels, str(self.target)) + " "
                lines[i] = "|".join(cells)
        path.write_text("\n".join(lines) + "\n")

    def args(self, out, retry=False, write=None):
        return self.argparse.Namespace(
            target=str(self.target), change_dir=str(self.change), task="T01",
            read=[], write=(write if write is not None else ["src/a.py"]),
            provider="fake", model="fake",
            provider_config=None, from_zcode=None, base_url=None,
            out=str(self.base / out), run_dir=str(self.run_dir), sandbox="off",
            codegraph_query=None, timeout=30, tokens=100, tool_calls=5,
            budget_tokens=1_000_000, budget_cost=0.0, quiet=True, skip_gates=False,
            context_strategy=None, context_token_budget=None,
            retry_session=retry, diff_file=None,
        )

    def fake_worker(self, request, timeout, **kwargs):
        self.requests.append(request)
        return {"version": 1, "taskId": request["taskId"], "attemptId": request["attemptId"],
                "status": "CANDIDATE",
                "usage": {"inputTokens": 10, "outputTokens": 5, "usageEvents": 1, "toolCalls": 1},
                "edits": {path: "VALUE=2\n" for path in request.get("writePaths", [])},
                "modelInfo": {"provider": request["provider"], "model": request["model"]},
                "events": [{"type": "usage-updated"}], "stateHash": "0" * 64, "text": "",
                "sessionSnapshot": {"sessionId": request["context"].get("sessionId", "s"),
                                    "messages": [{"role": "user", "content": "[[IMPLEMENTER-PRIVATE]]"}]}}

    def test_artifact_only_then_same_expert_session_resume(self):
        from unittest.mock import patch
        with patch.object(self.W, "call_worker", side_effect=self.fake_worker):
            self.assertEqual(self.W.execute(self.args("c1.json")), 0)
            self.assertEqual(self.W.execute(self.args("c2.json", retry=True)), 0)
        first, second = self.requests
        self.assertEqual(first["context"]["strategy"], "ARTIFACT_ONLY")
        self.assertEqual(second["context"]["strategy"], "SESSION_RESUME")
        self.assertTrue(second["context"]["messages"])
        self.assertIn("[[IMPLEMENTER-PRIVATE]]", json.dumps(second["context"]))
        first_candidate = json.loads((self.base / "c1.json").read_text())
        self.assertEqual(first_candidate["context"]["strategy"], "ARTIFACT_ONLY")
        self.assertIn("provenance", first_candidate["context"])
        self.assertNotIn("messages", json.dumps(first_candidate))
        session_files = list((self.run_dir / "sessions").glob("*.json"))
        self.assertEqual(len(session_files), 1)
        record = json.loads(session_files[0].read_text())
        self.assertEqual(record["task_id"], "T01")
        self.assertEqual(record["owner"], "engineering-backend-architect")

    def test_fresh_context_does_not_capture_or_send_session(self):
        from unittest.mock import patch
        graph = json.loads((self.change / "task-graph.json").read_text())
        graph["tasks"][0]["owner"] = "engineering-code-reviewer"
        graph["tasks"][0]["write_set"] = []
        graph["tasks"][0]["outputs"] = []
        (self.change / "task-graph.json").write_text(json.dumps(graph))
        with patch.object(self.W, "call_worker", side_effect=self.fake_worker):
            self.assertEqual(self.W.execute(self.args("r1.json", write=[])), 0)
        request = self.requests[0]
        self.assertEqual(request["context"]["strategy"], "FRESH_CONTEXT")
        self.assertFalse(request["context"]["captureSession"])
        self.assertNotIn("messages", request["context"])
        self.assertFalse((self.run_dir / "sessions").exists() and list((self.run_dir / "sessions").glob("*.json")))
