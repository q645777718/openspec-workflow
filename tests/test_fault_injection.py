"""Fault injection: atomic apply rollback, duplicate apply, crash-window resume,
stale leases, and failure classification."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _legacy_fixture import register_legacy_fixture  # noqa: E402

import workflow_run as W  # noqa: E402
import workflow_ctl as CTL  # noqa: E402
import verify as V  # noqa: E402
import wf.apply as APPLY  # noqa: E402
from wf import audit as AUDIT  # noqa: E402
from wf import dag as DAG  # noqa: E402
from wf import recovery as RECOVERY  # noqa: E402
from wf.errors import Rejected  # noqa: E402


def sha(text: str) -> str:
    import hashlib
    return hashlib.sha256(text.encode()).hexdigest()


class ApplyFaultTests(unittest.TestCase):
    def test_rollback_when_a_later_write_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "src/a.py").write_text("A0")
            (root / "src/b.py").write_text("B0")
            candidate = {"status": "CANDIDATE", "changes": [
                {"path": "src/a.py", "content": "A1", "beforeSha256": sha("A0"), "afterSha256": sha("A1")},
                {"path": "src/b.py", "content": "B1", "beforeSha256": sha("B0"), "afterSha256": sha("B1")},
            ]}
            real = APPLY._atomic_write
            calls = {"n": 0}

            def flaky(path, content, mode):
                calls["n"] += 1
                if calls["n"] == 2:
                    raise OSError("injected disk failure")
                return real(path, content, mode)

            with patch.object(APPLY, "_atomic_write", side_effect=flaky):
                with self.assertRaises(OSError):
                    APPLY.apply_candidate(root, candidate, write_set=["src/"])
            self.assertEqual((root / "src/a.py").read_text(), "A0")
            self.assertEqual((root / "src/b.py").read_text(), "B0")

    def test_duplicate_apply_is_rejected_by_before_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "src/a.py").write_text("A0")
            candidate = {"status": "CANDIDATE", "changes": [
                {"path": "src/a.py", "content": "A1", "beforeSha256": sha("A0"), "afterSha256": sha("A1")}]}
            APPLY.apply_candidate(root, candidate, write_set=["src/"])
            with self.assertRaises(Rejected):
                APPLY.apply_candidate(root, candidate, write_set=["src/"])


class LeaseTests(unittest.TestCase):
    def test_stale_lease_is_taken_over(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = DAG.LeaseStore(Path(tmp), runner_id="r1", ttl=0)
            first.acquire("T01")
            second = DAG.LeaseStore(Path(tmp), runner_id="r2", ttl=60)
            self.assertNotIn("T01", second.active())
            second.acquire("T01")
            self.assertEqual(second.active()["T01"]["runner"], "r2")


class ClassificationTests(unittest.TestCase):
    def test_transient_and_bounded_retry(self):
        self.assertEqual(RECOVERY.classify("worker unavailable or timed out"), "transient")
        policy = RECOVERY.RetryPolicy(max_attempts=2)
        self.assertTrue(policy.should_retry(1, "transient"))
        self.assertFalse(policy.should_retry(2, "transient"))
        self.assertFalse(policy.should_retry(1, "auth"))


class ResumeTests(unittest.TestCase):
    """Crash after candidate, before commit; resume must finalize without a model call."""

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
        task = {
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
                      "tasks": [task]}
        (self.change / "task-graph.json").write_text(json.dumps(self.graph))
        self.set_baselines()
        self.run_dir = self.base / "run"

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.target), *args], check=True,
                              capture_output=True, text=True)

    def set_baselines(self):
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

    def args(self):
        return argparse.Namespace(
            target=str(self.target), change_dir=str(self.change), phase="3",
            run_dir=str(self.run_dir), sandbox="off", codegraph=False, max_tasks=1,
            max_attempts=1, timeout=30, test_timeout=60, test_network=False, test_image=None,
            tokens=100, tool_calls=5, budget_tokens=0, budget_cost=0.0,
            provider="fake", model="fake", provider_config=None, from_zcode=None,
            base_url=None, role_map=None, json=False)

    def fake_worker(self, request, timeout, **_kwargs):
        return {"version": 1, "taskId": request["taskId"], "attemptId": request["attemptId"],
                "status": "CANDIDATE",
                "usage": {"inputTokens": 10, "outputTokens": 5, "usageEvents": 1, "toolCalls": 1},
                "edits": {"src/a.py": "VALUE=2\n"},
                "modelInfo": {"provider": request["provider"], "model": request["model"]},
                "events": [{"type": "usage-updated"}], "stateHash": "0" * 64, "text": ""}

    @staticmethod
    def passing_test(command, cwd, **kwargs):
        return {"status": "PASS", "exit_code": 0, "command": command, "cwd": str(cwd),
                "output": "ok\n", "isolation": {"enforced": False, "mechanism": "test"}}

    def test_crash_after_candidate_then_resume_without_model(self):
        with patch.object(W, "call_worker", side_effect=self.fake_worker), \
                patch.object(CTL.TESTRUN, "run", side_effect=RuntimeError("injected crash")):
            with self.assertRaises(RuntimeError):
                CTL.run_phase3(self.args(), self.target, self.change, self.run_dir)
        graph = json.loads((self.change / "task-graph.json").read_text())
        self.assertIn(graph["tasks"][0]["status"], ("running", "blocked"))
        candidates = list((self.run_dir / "candidates").glob("T01-*.json"))
        self.assertEqual(len(candidates), 1)

        with patch.object(W, "call_worker", side_effect=AssertionError("model must not be called")), \
                patch.object(CTL.TESTRUN, "run", side_effect=self.passing_test):
            recovered = CTL.recover_incomplete(self.args(), self.target, self.change, self.run_dir)
        self.assertEqual(len(recovered), 1)
        graph = json.loads((self.change / "task-graph.json").read_text())
        self.assertEqual(graph["tasks"][0]["status"], "review")
        self.assertEqual((self.target / "src/a.py").read_text(), "VALUE=1\n")
        self.assertTrue((self.run_dir / "audit.jsonl").exists())
        self.assertTrue(AUDIT.AuditLog(self.run_dir / "audit.jsonl").verify()[0])

    @unittest.skipUnless(hasattr(signal, "SIGKILL"), "OS-level SIGKILL is not available")
    def test_os_sigkill_after_candidate_then_resume_without_model(self):
        """Real SIGKILL between candidate apply and commit; resume must not re-call the model."""
        child = self.base / "child_kill.py"
        child.write_text(textwrap.dedent(f"""
            import argparse, json, os, sys, time
            from pathlib import Path
            sys.path.insert(0, {str(ROOT / 'scripts')!r})
            import workflow_run as W
            import workflow_ctl as CTL

            args = argparse.Namespace(**json.loads(sys.argv[1]))
            marker = Path(sys.argv[2])
            target, change, run_dir = Path(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5])

            def fake_worker(request, timeout, **kwargs):
                return {{"version": 1, "taskId": request["taskId"],
                        "attemptId": request["attemptId"], "status": "CANDIDATE",
                        "usage": {{"inputTokens": 10, "outputTokens": 5,
                                  "usageEvents": 1, "toolCalls": 1}},
                        "edits": {{"src/a.py": "VALUE=2\\n"}},
                        "modelInfo": {{"provider": "fake", "model": "fake"}},
                        "events": [{{"type": "usage-updated"}}],
                        "stateHash": "0" * 64, "text": ""}}

            def slow_test(command, cwd, **kwargs):
                marker.write_text(str(os.getpid()))
                time.sleep(120)

            W.call_worker = fake_worker
            CTL.TESTRUN.run = slow_test
            CTL.run_phase3(args, target, change, run_dir)
        """), encoding="utf-8")
        marker = self.base / "candidate-applied"
        proc = subprocess.Popen(
            [sys.executable, str(child), json.dumps(vars(self.args())), str(marker),
             str(self.target), str(self.change), str(self.run_dir)],
            start_new_session=True)
        try:
            deadline = time.time() + 30
            while time.time() < deadline and not marker.exists():
                if proc.poll() is not None:
                    self.fail(f"child exited before candidate apply: rc={proc.returncode}")
                time.sleep(0.1)
            self.assertTrue(marker.exists(), "child never reached candidate-applied point")
            os.kill(proc.pid, signal.SIGKILL)
            proc.wait(timeout=10)
            self.assertEqual(proc.returncode, -signal.SIGKILL)
        finally:
            if proc.poll() is None:
                os.kill(proc.pid, signal.SIGKILL)
                proc.wait(timeout=10)

        candidates = list((self.run_dir / "candidates").glob("T01-*.json"))
        self.assertEqual(len(candidates), 1)
        with patch.object(W, "call_worker",
                          side_effect=AssertionError("model must not be called")), \
                patch.object(CTL.TESTRUN, "run", side_effect=self.passing_test):
            recovered = CTL.recover_incomplete(self.args(), self.target, self.change, self.run_dir)
        self.assertEqual(len(recovered), 1)
        graph = json.loads((self.change / "task-graph.json").read_text())
        self.assertEqual(graph["tasks"][0]["status"], "review")
        self.assertEqual((self.target / "src/a.py").read_text(), "VALUE=1\n")
        self.assertTrue(AUDIT.AuditLog(self.run_dir / "audit.jsonl").verify()[0])

    def test_two_concurrent_resumes_do_not_double_apply(self):
        """Two independent resume processes race on one crashed run.

        Exactly one may finalize the task; the other must observe no incomplete
        task or fail without double-applying. Duplicate apply is a real defect.
        """
        with patch.object(W, "call_worker", side_effect=self.fake_worker), \
                patch.object(CTL.TESTRUN, "run", side_effect=RuntimeError("injected crash")):
            with self.assertRaises(RuntimeError):
                CTL.run_phase3(self.args(), self.target, self.change, self.run_dir)
        self.assertEqual(len(list((self.run_dir / "candidates").glob("T01-*.json"))), 1)

        child = self.base / "child_resume.py"
        child.write_text(textwrap.dedent(f"""
            import argparse, json, sys
            from pathlib import Path
            sys.path.insert(0, {str(ROOT / 'scripts')!r})
            import workflow_ctl as CTL
            import workflow_run as W

            args = argparse.Namespace(**json.loads(sys.argv[1]))
            target, change, run_dir = Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])

            def passing_test(command, cwd, **kwargs):
                return {{"status": "PASS", "exit_code": 0, "command": command,
                        "cwd": str(cwd), "output": "ok\\n",
                        "isolation": {{"enforced": False, "mechanism": "test"}}}}

            CTL.TESTRUN.run = passing_test
            W.call_worker = lambda *a, **k: (_ for _ in ()).throw(
                AssertionError("model must not be called"))
            recovered = CTL.recover_incomplete(args, target, change, run_dir)
            print(json.dumps({{"recovered": len(recovered)}}))
        """), encoding="utf-8")

        procs = [subprocess.Popen(
            [sys.executable, str(child), json.dumps(vars(self.args())),
             str(self.target), str(self.change), str(self.run_dir)],
            cwd=str(self.target), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            for _ in range(2)]
        results = []
        for proc in procs:
            out, err = proc.communicate(timeout=60)
            try:
                results.append(json.loads(out.strip().splitlines()[-1]))
            except (ValueError, IndexError):
                results.append({"recovered": 0, "error": (err or out)[-300:]})

        recovered = sum(int(r.get("recovered") or 0) for r in results)
        self.assertEqual(recovered, 1, results)
        self.assertEqual(len(list((self.run_dir / "candidates").glob("T01-*.json"))), 1)
        graph = json.loads((self.change / "task-graph.json").read_text())
        self.assertEqual(graph["tasks"][0]["status"], "review")
        self.assertEqual((self.target / "src/a.py").read_text(), "VALUE=1\n")
        self.assertTrue(AUDIT.AuditLog(self.run_dir / "audit.jsonl").verify()[0])

    def test_resume_refuses_when_inputs_drifted(self):
        with patch.object(W, "call_worker", side_effect=self.fake_worker), \
                patch.object(CTL.TESTRUN, "run", side_effect=RuntimeError("injected crash")):
            with self.assertRaises(RuntimeError):
                CTL.run_phase3(self.args(), self.target, self.change, self.run_dir)
        # External edit after the candidate was produced.
        (self.target / "src/a.py").write_text("EXTERNAL\n")
        with patch.object(W, "call_worker", side_effect=AssertionError("model must not be called")), \
                patch.object(CTL.TESTRUN, "run", side_effect=self.passing_test):
            recovered = CTL.recover_incomplete(self.args(), self.target, self.change, self.run_dir)
        self.assertEqual(recovered, [])
        self.assertEqual((self.target / "src/a.py").read_text(), "EXTERNAL\n")


if __name__ == "__main__":
    unittest.main()
