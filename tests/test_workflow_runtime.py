"""Tests for the execution plane: policy, sandbox, audit, cost, DAG, apply,
recovery, context, controlled tests, and the Phase-3 controller.

Deterministic tests use a fake worker (patched) so they assert controller and
gate behaviour, not model quality. Real SDK/model behaviour is verified
separately by tests/test_cline_real_sdk.py (opt-in).
"""
from __future__ import annotations

import argparse
import json
import os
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

import workflow_run as W  # noqa: E402
import workflow_ctl as CTL  # noqa: E402
import verify as V  # noqa: E402
from wf import audit as AUDIT  # noqa: E402
from wf import context as CTX  # noqa: E402
from wf import dag as DAG  # noqa: E402
from wf import recovery as RECOVERY  # noqa: E402
from wf import sandbox as SANDBOX  # noqa: E402
from wf import testrun as TESTRUN  # noqa: E402
from wf.apply import apply_candidate  # noqa: E402
from wf.errors import Rejected  # noqa: E402
from wf.provider import ProviderConfig, RoleRouter, resolve as resolve_provider  # noqa: E402


class AuditTests(unittest.TestCase):
    def test_chain_verifies_and_detects_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = AUDIT.AuditLog(Path(tmp) / "audit.jsonl")
            log.append("a", {"x": 1})
            log.append("b", {"y": 2})
            ok, problems = log.verify()
            self.assertTrue(ok, problems)
            path = Path(tmp) / "audit.jsonl"
            records = [json.loads(line) for line in path.read_text().splitlines()]
            records[0]["data"]["x"] = 999
            path.write_text("\n".join(json.dumps(r) for r in records) + "\n")
            ok, problems = AUDIT.AuditLog(path).verify()
            self.assertFalse(ok)

    def test_redacts_secret_keys_and_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = AUDIT.AuditLog(Path(tmp) / "audit.jsonl")
            record = log.append("x", {"api_key": "abc", "note": "Bearer sk-abcdefghijklmnop1234"})
            self.assertEqual(record["data"]["api_key"], "<redacted>")
            self.assertNotIn("sk-abcdefghijklmnop1234", json.dumps(record))

    def test_evidence_index_detects_artifact_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            artifact = Path(tmp) / "a.json"
            artifact.write_text("one")
            index = AUDIT.EvidenceIndex(Path(tmp) / "evidence.json")
            index.add(kind="candidate", link={"task": "T01"}, artifact=artifact)
            self.assertTrue(index.verify()[0])
            artifact.write_text("two")
            self.assertFalse(AUDIT.EvidenceIndex(Path(tmp) / "evidence.json").verify()[0])


class CostTests(unittest.TestCase):
    def test_reserve_commit_release_and_over_budget(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = AUDIT.CostLedger(Path(tmp) / "cost.json", {"tokens": 100, "cost": 0})
            ledger.reserve("a", 60)
            with self.assertRaises(ValueError):
                ledger.reserve("b", 60)
            ledger.commit("a", 40)
            totals = ledger.totals()
            self.assertEqual(totals["committed_tokens"], 40)
            self.assertEqual(totals["remaining_tokens"], 60)
            self.assertTrue(ledger.verify()[0])
            ledger.reserve("b", 50)
            ledger.release("b")
            self.assertEqual(ledger.totals()["reserved_tokens"], 0)

    def test_verify_flags_budget_overrun_in_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "cost.json"
            ledger = AUDIT.CostLedger(path, {"tokens": 10})
            ledger.commit("a", 20)
            ok, problems = AUDIT.CostLedger(path, {"tokens": 10}).verify()
            self.assertFalse(ok)


class DagTests(unittest.TestCase):
    def task(self, tid, deps=(), write=(), status="pending", collab="serial", worktree=None):
        return {"task_id": tid, "depends_on": list(deps), "write_set": list(write),
                "status": status, "collaboration": collab, "worktree": worktree}

    def graph(self, tasks, mode="serial"):
        return {"version": 1, "collaboration": {"mode": mode}, "tasks": tasks}

    def test_serial_waves_respect_dependencies(self):
        g = self.graph([self.task("T01"), self.task("T02", ["T01"])])
        self.assertEqual(DAG.plan_waves(g), [["T01"], ["T02"]])

    def test_cycle_rejected(self):
        g = self.graph([self.task("T01", ["T02"]), self.task("T02", ["T01"])])
        with self.assertRaises(Rejected):
            DAG.plan_waves(g)

    def test_read_only_parallel_requires_read_only(self):
        g = self.graph([self.task("T01", write=("src/",)), self.task("T02")], "read_only_parallel")
        waves = DAG.plan_waves(g)
        self.assertEqual(waves[0], ["T02"])

    def test_isolated_parallel_disjoint_write_sets(self):
        g = self.graph([
            self.task("T01", write=("src/a/",), collab="isolated_parallel", worktree="wt1"),
            self.task("T02", write=("src/b/",), collab="isolated_parallel", worktree="wt2"),
            self.task("T03", write=("src/a/x/",), collab="isolated_parallel", worktree="wt3"),
        ], "isolated_parallel")
        first = DAG.plan_waves(g)[0]
        self.assertIn("T01", first)
        self.assertIn("T02", first)
        self.assertNotIn("T03", first)

    def test_isolated_parallel_requires_worktree(self):
        g = self.graph([self.task("T01", write=("src/a/",), collab="isolated_parallel")], "isolated_parallel")
        with self.assertRaises(Rejected):
            DAG.plan_waves(g)

    def test_leases_exclusive_and_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DAG.LeaseStore(Path(tmp), runner_id="r1")
            lease = store.acquire("T01")
            other = DAG.LeaseStore(Path(tmp), runner_id="r2")
            with self.assertRaises(Rejected):
                other.acquire("T01")
            store.release("T01", lease["token"])
            other.acquire("T01")


class ApplyTests(unittest.TestCase):
    def candidate(self, path, content, before, after):
        return {"status": "CANDIDATE", "changes": [
            {"path": path, "content": content, "beforeSha256": before, "afterSha256": after}]}

    def test_atomic_apply_and_drift_rejection(self):
        import hashlib
        h = lambda s: hashlib.sha256(s.encode()).hexdigest()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "src/a.py").write_text("old")
            ok = self.candidate("src/a.py", "new", h("old"), h("new"))
            apply_candidate(root, ok, write_set=["src/"])
            self.assertEqual((root / "src/a.py").read_text(), "new")
            with self.assertRaises(Rejected):
                apply_candidate(root, self.candidate("src/a.py", "x", h("old"), h("x")), write_set=["src/"])

    def test_write_set_enforced(self):
        import hashlib
        h = lambda s: hashlib.sha256(s.encode()).hexdigest()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "src/a.py").write_text("old")
            with self.assertRaises(Rejected):
                apply_candidate(root, self.candidate("src/a.py", "new", h("old"), h("new")),
                                write_set=["tests/"])


class RecoveryTests(unittest.TestCase):
    def test_classify(self):
        self.assertEqual(RECOVERY.classify("429 rate limit"), "transient")
        self.assertEqual(RECOVERY.classify("401 unauthorized"), "auth")
        self.assertEqual(RECOVERY.classify("token budget exhausted"), "budget")
        self.assertEqual(RECOVERY.classify("bad path"), "permanent")

    def test_checkpoint_roundtrip_and_corruption(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = RECOVERY.RunStore(Path(tmp))
            store.save_checkpoint({"task_id": "T01", "status": "CANDIDATE", "input_hash": "h"})
            self.assertEqual(store.load_checkpoint("T01")["status"], "CANDIDATE")
            path = Path(tmp) / "checkpoints" / "T01.json"
            data = json.loads(path.read_text())
            data["input_hash"] = "tampered"
            path.write_text(json.dumps(data))
            with self.assertRaises(Rejected):
                store.load_checkpoint("T01")

    def test_reusable_requires_same_inputs(self):
        cp = {"status": "CANDIDATE", "input_hash": "h", "candidate_sha256": "c"}
        self.assertTrue(RECOVERY.reusable(cp, "h", "c"))
        self.assertFalse(RECOVERY.reusable(cp, "other", "c"))


class ProviderTests(unittest.TestCase):
    def test_env_resolution_and_child_env(self):
        with patch.dict(os.environ, {"OPENSPEC_MODEL_PROVIDER": "anthropic", "OPENSPEC_MODEL_ID": "m",
                                     "OPENSPEC_MODEL_BASE_URL": "https://example.test",
                                     W.PROVIDER.API_KEY_ENV: "secret"}, clear=False):
            cfg = resolve_provider()
            self.assertEqual(cfg.provider, "anthropic")
            self.assertNotIn("secret", json.dumps(cfg.safe()))
            self.assertEqual(cfg.child_env()["OPENSPEC_MODEL_API_KEY"], "secret")

    def test_file_resolution(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "p.json"
            path.write_text(json.dumps({"provider": "anthropic", "model": "m", "baseUrl": "https://x"}))
            cfg = resolve_provider(provider_config=str(path))
            self.assertEqual(cfg.model, "m")
            self.assertIsNone(cfg.api_key)

    def test_role_router_override_and_default(self):
        default = ProviderConfig(provider="anthropic", model="default")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "roles.json"
            path.write_text(json.dumps({"roles": {"engineering-backend-architect": {"model": "big"}}}))
            router = RoleRouter.load(default, str(path))
            self.assertEqual(router.for_role("engineering-backend-architect").model, "big")
            self.assertEqual(router.for_role("unknown").model, "default")


class ContextTests(unittest.TestCase):
    def test_assemble_layers_and_sensitive_skip(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            change = base / "change"
            (change / ".flow").mkdir(parents=True)
            (change / ".flow/rules-phase-3.md").write_text("RULES")
            (change / "contract.md").write_text("CONTRACT")
            role = base / "agents"
            role.mkdir()
            (role / "engineering-backend-architect.md").write_text("ROLE")
            task = {"owner": "engineering-backend-architect",
                    "inputs": [{"artifact": "contract.md"}, {"artifact": ".env"}],
                    "task_id": "T01"}
            result = CTX.assemble(change, base, phase=3, task=task)
            self.assertIn("RULES", result["text"])
            self.assertIn("ROLE", result["text"])
            self.assertIn(".env", result["sensitive_skipped"])
            self.assertFalse(result["truncated"])

    def test_missing_rule_pack_is_not_evaluated(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(Exception):
                CTX.assemble(Path(tmp), Path(tmp), phase=3, task={"owner": "x"})


class TestRunTests(unittest.TestCase):
    def test_pass_fail_and_isolation_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            cwd = Path(tmp)
            ok = TESTRUN.run(f"{sys.executable} -c \"print('1 passed')\"", cwd, timeout=60)
            self.assertEqual(ok["status"], "PASS")
            self.assertIn("isolation", ok)
            bad = TESTRUN.run(f"{sys.executable} -c \"raise SystemExit(1)\"", cwd, timeout=60)
            self.assertEqual(bad["status"], "FAIL")
            self.assertEqual(bad["exit_code"], 1)

    def test_sandbox_confines_writes_and_denies_network(self):
        info = SANDBOX.probe()
        if not info["enforced"]:
            self.skipTest(info.get("note") or "no implemented OS sandbox")
        from wf.sandbox import Sandbox, SandboxSpec
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as outside:
            cwd = Path(tmp)
            spec = SandboxSpec(allow_network=False, write_roots=(cwd,))
            out = Path(outside) / "x"
            with Sandbox(spec, cwd) as box:
                p = box.run(["bash", "-c", f"echo x > {out}"], timeout=30, cwd=str(cwd))
                self.assertNotEqual(p.returncode, 0)
                self.assertFalse(out.exists())
                net = box.run(["bash", "-c", "curl -sS -m 5 https://example.com >/dev/null"], timeout=30, cwd=str(cwd))
                self.assertNotEqual(net.returncode, 0)

    def test_testrun_reports_isolation_honestly(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = TESTRUN.run(f"{sys.executable} -c \"print(1)\"", Path(tmp), timeout=60)
            self.assertEqual(result["status"], "PASS")
            isolation = result["isolation"]
            if not isolation.get("enforced"):
                self.assertTrue(isolation.get("reason") or isolation.get("note"))


class ControllerTests(unittest.TestCase):
    """Phase-3 controller end-to-end in a throwaway git repo (fake worker)."""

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
        self.save_graph()
        self.set_baselines()
        self.run_dir = self.base / "run"

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.target), *args], check=True,
                              capture_output=True, text=True)

    def save_graph(self):
        (self.change / "task-graph.json").write_text(json.dumps(self.graph))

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
        base = dict(target=str(self.target), change_dir=str(self.change), phase="3",
                    run_dir=str(self.run_dir), sandbox="off", codegraph=False,
                    max_tasks=1, max_attempts=1, timeout=30, test_timeout=60, test_network=False,
                    tokens=100, tool_calls=5, budget_tokens=0, budget_cost=0.0,
                    provider="fake", model="fake", provider_config=None, from_zcode=None,
                    base_url=None, role_map=None, json=False)
        base.update(over)
        return argparse.Namespace(**base)

    def fake_worker(self, request, timeout, **_kwargs):
        return {"version": 1, "taskId": request["taskId"], "attemptId": request["attemptId"],
                "status": "CANDIDATE",
                "usage": {"inputTokens": 10, "outputTokens": 5, "usageEvents": 1, "toolCalls": 1},
                "edits": {"src/a.py": "VALUE=2\n"},
                "modelInfo": {"provider": request["provider"], "model": request["model"], "sdk": "0.2.2"},
                "events": [{"type": "usage-updated"}], "stateHash": "0" * 64, "text": "done"}

    def test_forged_reuse_analysis_rejects_before_commit(self):
        forged = {"decision": "NEW", "reason": "none",
                  "target": str(self.target.resolve()), "fingerprint": "0" * 16,
                  "searches": [
                      {"executed": True, "query_id": "q-" + "0" * 16,
                       "query_type": "content-scan", "query": "x", "source": "forged"},
                      {"executed": True, "query_id": "q-" + "1" * 16,
                       "query_type": "path-scan", "query": "y", "source": "forged"},
                  ]}
        (self.change / "evidence").mkdir(exist_ok=True)
        (self.change / "evidence" / "reuse-analysis.json").write_text(json.dumps(forged))
        with patch.object(W, "call_worker", side_effect=self.fake_worker):
            with self.assertRaises(Rejected) as ctx:
                CTL.run_phase3(self.args(), self.target, self.change, self.run_dir)
        self.assertIn("reuse verification failed", str(ctx.exception))
        self.assertEqual((self.target / "src/a.py").read_text(), "VALUE=1\n")

    def test_phase3_produces_candidate_applies_tests_and_stops_at_review(self):
        with patch.object(W, "call_worker", side_effect=self.fake_worker):
            result = CTL.run_phase3(self.args(), self.target, self.change, self.run_dir)
        self.assertEqual(len(result["completed"]), 1)
        task = json.loads((self.change / "task-graph.json").read_text())["tasks"][0]
        self.assertEqual(task["status"], "review")
        candidates = list((self.run_dir / "candidates").glob("T01-*.json"))
        self.assertEqual(len(candidates), 1)
        self.assertTrue(AUDIT.AuditLog(self.run_dir / "audit.jsonl").verify()[0])
        self.assertTrue(AUDIT.EvidenceIndex(self.run_dir / "evidence.json").verify()[0])
        # Base tree is untouched; the change lives on the worktree branch.
        self.assertEqual((self.target / "src/a.py").read_text(), "VALUE=1\n")
        branch = result["completed"][0]["worktree_branch"]
        shown = subprocess.run(["git", "-C", str(self.target), "show", f"{branch}:src/a.py"],
                               capture_output=True, text=True).stdout
        self.assertEqual(shown, "VALUE=2\n")

    def test_isolated_parallel_overlaps_and_uses_separate_worktrees(self):
        import threading, time as _t
        (self.target / "src/b.py").write_text("B=1\n")
        self.git("add", "-A")
        self.git("commit", "-m", "add b")
        t2 = dict(self.task, task_id="T02", title="implement B", outputs=["src/b.py"],
                  write_set=["src/b.py"], collaboration="isolated_parallel",
                  worktree="wt-T02", depends_on=[])
        self.task["collaboration"] = "isolated_parallel"
        self.task["write_set"] = ["src/a.py"]
        self.task["worktree"] = "wt-T01"
        self.graph["collaboration"] = {"mode": "isolated_parallel", "rationale": "two modules",
                                       "platform_supports_parallel": True}
        self.graph["tasks"] = [self.task, t2]
        self.save_graph()
        spans = {}
        lock = threading.Lock()

        def timed_worker(request, timeout, **_kwargs):
            tid = request["taskId"]
            start = _t.time()
            _t.sleep(0.6)
            with lock:
                spans[tid] = (start, _t.time())
            path = request["writePaths"][0]
            value = "A" if path.endswith("a.py") else "B"
            return {"version": 1, "taskId": tid, "attemptId": request["attemptId"],
                    "status": "CANDIDATE",
                    "usage": {"inputTokens": 10, "outputTokens": 5, "usageEvents": 1, "toolCalls": 1},
                    "edits": {path: f"{value}=2\n"},
                    "modelInfo": {"provider": request["provider"], "model": request["model"]},
                    "events": [{"type": "usage-updated"}], "stateHash": "0" * 64, "text": ""}

        started = _t.time()
        with patch.object(W, "call_worker", side_effect=timed_worker):
            result = CTL.run_phase3(self.args(max_tasks=2), self.target, self.change, self.run_dir)
        elapsed = _t.time() - started
        self.assertEqual(len(result["completed"]), 2)
        # The definitive proof is overlapping spans; wall time also stays well
        # below the 2 x 0.6s serial floor plus fixed overhead.
        self.assertLess(max(s[0] for s in spans.values()), min(s[1] for s in spans.values()))
        self.assertLess(elapsed, 3.0)
        statuses = {t["task_id"]: t["status"] for t in json.loads(
            (self.change / "task-graph.json").read_text())["tasks"]}
        self.assertEqual(statuses, {"T01": "review", "T02": "review"})
        branches = {c["worktree_branch"] for c in result["completed"]}
        self.assertEqual(len(branches), 2)
        self.assertEqual((self.target / "src/a.py").read_text(), "VALUE=1\n")
        self.assertEqual((self.target / "src/b.py").read_text(), "B=1\n")

    def test_stale_gate_blocks_before_worker(self):
        path = self.change / "design.md"
        path.write_text(path.read_text() + "\nchanged")
        with patch.object(W, "call_worker") as worker, self.assertRaises(Exception):
            CTL.run_phase3(self.args(), self.target, self.change, self.run_dir)
        worker.assert_not_called()

    def test_failing_tests_block_task(self):
        self.task["test_command"] = f"{sys.executable} -c \"raise SystemExit(1)\""
        self.save_graph()
        with patch.object(W, "call_worker", side_effect=self.fake_worker), self.assertRaises(Exception):
            CTL.run_phase3(self.args(), self.target, self.change, self.run_dir)
        task = json.loads((self.change / "task-graph.json").read_text())["tasks"][0]
        self.assertEqual(task["status"], "blocked")

    def test_verify_command_reports_integrity(self):
        with patch.object(W, "call_worker", side_effect=self.fake_worker):
            code = CTL.cmd_run(self.args())
        self.assertEqual(code, 0)
        code = CTL.main(["verify", "--run-dir", str(self.run_dir), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads((self.run_dir / "run.json").read_text())["status"], "completed")


if __name__ == "__main__":
    unittest.main()
