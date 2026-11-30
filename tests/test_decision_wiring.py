"""Main-flow wiring tests for the unified decision gate.

These exercise the *real* entry points (workflow_run.execute, workflow_ctl
resume, flow_gate dispatch) with a patched worker, not just the decision
library.  They prove that an unapproved decision stops the task before the
model is called and that an approved decision resumes it.
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _legacy_fixture import register_legacy_fixture  # noqa: E402

import flow_gate as FG  # noqa: E402
import verify as V  # noqa: E402
import workflow_ctl as CTL  # noqa: E402
import workflow_run as W  # noqa: E402
from wf import audit as AUDIT  # noqa: E402
from wf.decision import (  # noqa: E402
    DecisionBroker, DecisionGate, default_registry, open_policy, open_store,
    write_config,
)


class DecisionWiringTests(unittest.TestCase):
    def setUp(self):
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
            "task_id": "T01", "title": "implement A", "goal": "implement A value",
            "scope": "only source A",
            "inputs": [{"artifact": "execution-contract.md", "version": "revision:abcdef123456"}],
            "outputs": ["src/a.py"], "acceptance": ["VALUE becomes 2"],
            "owner": "engineering-backend-architect", "depends_on": [],
            "write_set": ["src/"], "test_command": f"{sys.executable} -c \"print('ok')\"",
            "expected_evidence": ["evidence/T01.md"], "collaboration": "serial",
            "status": "pending",
            "status_log": [{"at": "2026-01-01T00:00:00Z", "from": "", "to": "pending", "reason": "created"}],
        }
        self.graph = {"version": 1, "change": "demo", "authority": "workpad",
                      "collaboration": {"mode": "serial", "rationale": "one module",
                                        "platform_supports_parallel": False},
                      "tasks": [self.task]}
        (self.change / "task-graph.json").write_text(json.dumps(self.graph))
        self.set_baselines()
        # The real entry point loads the phase rule pack; create it exactly as
        # flow_gate would, so this is not a hand-built shortcut.
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(FG.main(["start", "--change-dir", str(self.change),
                                      "--phase", "0", "--json"]), 0)
            self.assertEqual(FG.main(["phase", "--change-dir", str(self.change),
                                      "--phase", "3", "--repo", str(self.target),
                                      "--json"]), 0)
        self.run_dir = self.base / "run"
        self.out = self.base / "candidate.json"

    # ----------------------------------------------------------------- setup
    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.target), *args], check=True,
                              capture_output=True, text=True)

    def set_baselines(self):
        path = self.change / "workpad.md"
        lines = path.read_text().splitlines()
        gate_paths = V.load_gate_paths(str(ROOT))
        for i, line in enumerate(lines):
            if line.startswith(("| G0 ", "| G2 ")):
                cells = line.split("|")
                gid = cells[1].strip()
                rels = V.gate_files(gate_paths, gid, "demo", str(self.target))
                cells[3] = " " + V.aggregate(rels, str(self.target)) + " "
                lines[i] = "|".join(cells)
        path.write_text("\n".join(lines) + "\n")

    def args(self, **over):
        base = dict(
            target=str(self.target), change_dir=str(self.change), task="T01",
            read=["src/a.py"], write=["src/a.py"], out=str(self.out),
            run_dir=str(self.run_dir), sandbox="off", codegraph=False,
            codegraph_query=None, timeout=30, tokens=100, tool_calls=5,
            budget_tokens=0, budget_cost=0.0, provider="fake", model="fake",
            provider_config=None, from_zcode=None, base_url=None,
            resolved_provider=None, context_strategy=None, retry_session=False,
            context_token_budget=None, diff_file=None, skip_gates=True, quiet=True,
        )
        base.update(over)
        return argparse.Namespace(**base)

    def fake_worker(self, request, timeout, **_kwargs):
        return {"version": 1, "taskId": request["taskId"], "attemptId": request["attemptId"],
                "status": "CANDIDATE",
                "usage": {"inputTokens": 10, "outputTokens": 5, "usageEvents": 1, "toolCalls": 1},
                "edits": {"src/a.py": "VALUE=2\n"},
                "modelInfo": {"provider": request["provider"], "model": request["model"], "sdk": "0.2.2"},
                "events": [{"type": "usage-updated"}], "stateHash": "0" * 64, "text": "done"}

    def decision_required_worker(self, request, timeout, **_kwargs):
        return {"version": 1, "taskId": request["taskId"], "attemptId": request["attemptId"],
                "status": "DECISION_REQUIRED", "reason": "human decision required",
                "usage": {"inputTokens": 10, "outputTokens": 5, "usageEvents": 1, "toolCalls": 1},
                "decisionRequests": [{
                    "decision_type": "budget_increase", "title": "预算提升",
                    "question": "是否把预算提高到 2 倍？",
                    "options": [{"option_id": "opt1", "label": "同意"},
                                {"option_id": "opt2", "label": "拒绝"}],
                    "recommended_option": "opt1", "recommendation_reason": "需要更多调用",
                }],
                "edits": {}, "modelInfo": {"provider": request["provider"],
                                           "model": request["model"], "sdk": "0.2.2"},
                "events": [], "stateHash": "0" * 64, "text": ""}

    def hashes(self):
        files = W.snapshot(self.target, ["src/a.py"], ["src/a.py"], self.task)
        stamp = W.current_stamp(self.target, self.change, files, self.task)
        return (AUDIT.sha256_text(AUDIT.canonical(stamp)),
                W.gate_state_hash(self.change))

    def broker(self):
        config = write_config(self.change, host="terminal")
        store = open_store(self.change, config)
        policy = open_policy(config)
        return DecisionBroker(store, policy, default_registry().route("terminal"),
                              run_id="run-test", change_id="demo", host="terminal")

    def approve(self, broker, decision_type, question, input_hash, gate_hash):
        result = broker.submit({
            "decision_type": decision_type, "phase": "3", "task_id": "T01",
            "expert_role": "engineering-backend-architect", "title": "人工决策",
            "question": question,
            "options": [{"option_id": "yes", "label": "同意"},
                        {"option_id": "no", "label": "拒绝"}],
            "recommended_option": "yes", "recommendation_reason": "测试",
            "input_hash": input_hash, "gate_hash": gate_hash,
        }, context={"cost_over_budget": True})
        broker.respond(result["decision_id"], action="accept", responder="alice",
                       source="terminal",
                       challenge=result["record"]["presentation"]["challenge"],
                       attestation={"adapter": "terminal", "trust": "terminal"})
        return result

    # ------------------------------------------------------------------ tests
    def test_pending_decision_stops_before_worker(self):
        write_config(self.change, host="terminal",
                     applicable_types={"3": ["budget_increase"]})
        broker = self.broker()
        broker.submit({"decision_type": "budget_increase", "phase": "3", "task_id": "T01",
                       "question": "是否提高预算？", "input_hash": "ih", "gate_hash": "gh",
                       "options": [{"option_id": "yes", "label": "同意"}]},
                      context={"cost_over_budget": True})
        with patch.object(W, "call_worker") as worker:
            with self.assertRaises(Exception):
                W.execute(self.args())
            worker.assert_not_called()
        self.assertFalse(self.out.exists())

    def test_approved_decision_resumes_worker_and_is_in_prompt(self):
        input_hash, gate_hash = self.hashes()
        broker = self.broker()
        self.approve(broker, "budget_increase", "是否提高预算？", input_hash, gate_hash)
        captured = {}

        def worker(request, timeout, **kwargs):
            captured["prompt"] = request["prompt"]
            return self.fake_worker(request, timeout, **kwargs)

        with patch.object(W, "call_worker", side_effect=worker):
            rc = W.execute(self.args())
        self.assertEqual(rc, 0)
        self.assertTrue(self.out.exists())
        self.assertIn("已批准的人工决策", captured["prompt"])
        # The approval is consumed once the gated task really ran.
        record = broker.store.find(change_id="demo")[0]
        self.assertEqual(record.status, "APPLIED")

    def test_worker_decision_request_persists_and_blocks(self):
        with patch.object(W, "call_worker", side_effect=self.decision_required_worker):
            with self.assertRaises(Exception):
                W.execute(self.args())
        self.assertFalse(self.out.exists())
        store = open_store(self.change, write_config(self.change, host="terminal"))
        records = store.find(change_id="demo")
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].decision_type, "budget_increase")
        self.assertEqual(records[0].status, "PRESENTED")
        # A direct dispatch of the same task is now blocked by the gate.
        self.assertFalse(DecisionGate(self.change).evaluate(
            phase="3", task_id="T01").ok)

    def test_resume_reports_blocked_for_pending_decisions(self):
        self.broker().submit({"decision_type": "budget_increase", "phase": "3",
                              "task_id": "T01", "question": "是否提高预算？",
                              "input_hash": "ih", "gate_hash": "gh",
                              "options": [{"option_id": "yes", "label": "同意"}]},
                             context={"cost_over_budget": True})
        code = CTL.main(["resume", "--target", str(self.target),
                         "--change-dir", str(self.change), "--run-dir", str(self.run_dir),
                         "--json"])
        self.assertEqual(code, 2)

    def test_flow_gate_dispatch_blocks_and_then_passes(self):
        input_hash, gate_hash = self.hashes()
        broker = self.broker()
        result = broker.submit({"decision_type": "budget_increase", "phase": "3",
                                "task_id": "T01", "question": "是否提高预算？",
                                "input_hash": input_hash, "gate_hash": gate_hash,
                                "options": [{"option_id": "yes", "label": "同意"}]},
                               context={"cost_over_budget": True})
        self.graph["tasks"][0]["decision_types"] = ["budget_increase"]
        (self.change / "task-graph.json").write_text(json.dumps(self.graph))
        code = FG.main(["dispatch", "--change-dir", str(self.change), "--task", "T01",
                        "--repo", str(self.target), "--json"])
        self.assertEqual(code, 1)
        broker.respond(result["decision_id"], action="accept", responder="alice",
                       source="terminal",
                       challenge=result["record"]["presentation"]["challenge"],
                       attestation={"adapter": "terminal", "trust": "terminal"})
        code = FG.main(["dispatch", "--change-dir", str(self.change), "--task", "T01",
                        "--repo", str(self.target), "--json"])
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
