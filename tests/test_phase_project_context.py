"""All phases must persist a real CodeGraph project-context record."""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import _ext_common as C  # noqa: E402
import flow_gate as FG  # noqa: E402
from _legacy_fixture import make_legacy_change  # noqa: E402
from wf import context_governance as GOV  # noqa: E402

DEMO = ROOT / "docs" / "testing" / "evidence" / "risk-profile-demo"


def _assemble_result(phase, owner, codegraph=None):
    return {
        "layers": {
            "rules": {"sha256": "a" * 64, "bytes": 10},
            "role": {"sha256": "b" * 64, "bytes": 20},
        },
        "provenance": {
            "strategy": "ARTIFACT_ONLY",
            "role": owner,
            "phase": str(phase),
        },
        "bytes": 30,
        "codegraph": codegraph or {
            "status": "OK",
            "version": "1.6.4",
            "version_matches_pin": True,
            "hit_count": 20,
            "hits": [{"file": "scripts/flow_gate.py"}],
        },
    }


class PhaseProjectContextTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name) / "repo"
        self.change = self.repo / "openspec" / "changes" / "probe"
        self.change.mkdir(parents=True)
        (self.change / ".openspec.yaml").write_text(
            "name: probe\nstatus: aligned\ncodebase_aware: true\n", encoding="utf-8")

    def _run(self, phase):
        seen = {}

        def fake_assemble(change, root, *, phase, task, target, codegraph_query):
            seen.update({"phase": str(phase), "owner": task["owner"],
                         "query": codegraph_query, "target": str(target)})
            return _assemble_result(phase, task["owner"])

        res = FG.build_res("probe")
        with mock.patch.object(FG, "_codebase_aware", return_value=True), \
                mock.patch.object(GOV, "assemble", side_effect=fake_assemble):
            FG._phase_project_context(str(self.change), str(self.repo), phase, res)
        path = self.change / ".flow" / f"project-context-phase-{phase}.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        return res, payload, seen

    def test_all_phases_write_context_with_expected_owner(self):
        expected = {
            "0": "product-manager",
            "1": "engineering-software-architect",
            "2": "project-manager-senior",
            "3": "engineering-backend-architect",
            "4": "engineering-code-reviewer",
            "5": "engineering-technical-writer",
        }
        for phase, owner in expected.items():
            with self.subTest(phase=phase):
                res, payload, seen = self._run(phase)
                self.assertEqual(res.status, C.PASS, res.lines)
                self.assertEqual(payload["phase"], phase)
                self.assertEqual(payload["owner"], owner)
                self.assertEqual(payload["status"], "OK")
                self.assertEqual(payload["codegraph"]["status"], "OK")
                self.assertGreater(payload["codegraph"]["hit_count"], 0)
                self.assertEqual(seen["phase"], phase)

    def test_phase3_owner_follows_task_graph(self):
        graph = {"tasks": [{"task_id": "T01", "owner": "engineering-frontend-developer"}]}
        (self.change / "task-graph.json").write_text(json.dumps(graph), encoding="utf-8")
        res, payload, _ = self._run("3")
        self.assertEqual(res.status, C.PASS, res.lines)
        self.assertEqual(payload["owner"], "engineering-frontend-developer")

    def test_assemble_failure_fails_phase(self):
        res = FG.build_res("probe")
        with mock.patch.object(FG, "_codebase_aware", return_value=True), \
                mock.patch.object(GOV, "assemble", side_effect=RuntimeError("boom")):
            FG._phase_project_context(str(self.change), str(self.repo), "1", res)
        self.assertEqual(res.status, C.FAIL, res.lines)
        payload = json.loads(
            (self.change / ".flow" / "project-context-phase-1.json").read_text(encoding="utf-8"))
        self.assertEqual(payload["status"], "FAILED")
        self.assertIn("boom", payload["error"])

    def test_missing_codegraph_is_not_evaluated(self):
        res = FG.build_res("probe")

        def fake_assemble(*args, **kwargs):
            owner = kwargs["task"]["owner"]
            return _assemble_result("3", owner, codegraph={
                "status": "NE", "reason": "codegraph not on PATH", "hit_count": 0})

        with mock.patch.object(FG, "_codebase_aware", return_value=True), \
                mock.patch.object(GOV, "assemble", side_effect=fake_assemble):
            FG._phase_project_context(str(self.change), str(self.repo), "3", res)
        self.assertEqual(res.status, C.NOT_EVALUATED, res.lines)
        payload = json.loads(
            (self.change / ".flow" / "project-context-phase-3.json").read_text(encoding="utf-8"))
        self.assertEqual(payload["status"], "DEGRADED")

    def test_phase_zero_non_strict_records_degraded_without_blocking(self):
        res = FG.build_res("probe")

        def fake_assemble(*args, **kwargs):
            owner = kwargs["task"]["owner"]
            return _assemble_result("0", owner, codegraph={
                "status": "NE", "reason": "codegraph not on PATH", "hit_count": 0})

        with mock.patch.object(FG, "_codebase_aware", return_value=True), \
                mock.patch.object(GOV, "assemble", side_effect=fake_assemble):
            FG._phase_project_context(str(self.change), str(self.repo), "0", res,
                                      strict=False)
        self.assertEqual(res.status, C.PASS, res.lines)
        payload = json.loads(
            (self.change / ".flow" / "project-context-phase-0.json").read_text(encoding="utf-8"))
        self.assertEqual(payload["status"], "DEGRADED")

    def test_non_codebase_aware_change_is_skipped(self):
        res = FG.build_res("probe")
        with mock.patch.object(FG, "_codebase_aware", return_value=False), \
                mock.patch.object(GOV, "assemble") as assemble:
            FG._phase_project_context(str(self.change), str(self.repo), "0", res)
        self.assertEqual(res.status, C.PASS, res.lines)
        assemble.assert_not_called()
        self.assertFalse((self.change / ".flow" / "project-context-phase-0.json").exists())

    def test_start_entry_invokes_phase_zero_context(self):
        tmp = tempfile.mkdtemp(prefix="flow-phase0-")
        self.addCleanup(lambda: __import__("shutil").rmtree(tmp, ignore_errors=True))
        change = make_legacy_change(tmp, DEMO, "change")
        with mock.patch.object(FG, "_codebase_aware", return_value=True), \
                mock.patch.object(FG, "_phase_project_context") as context, \
                mock.patch.object(FG, "_project_cognition_note"), \
                mock.patch.object(FG, "_codegraph_lifecycle"), \
                contextlib.redirect_stdout(io.StringIO()):
            rc = FG.main(["start", "--change-dir", str(change), "--phase", "0", "--json"])
        self.assertEqual(rc, 0)
        context.assert_called_once()
        self.assertEqual(context.call_args[0][2], "0")

    def test_phase_zero_ready_requires_ok_record(self):
        res = FG.build_res("probe")
        with mock.patch.object(FG, "_codebase_aware", return_value=True):
            self.assertFalse(FG._phase_zero_context_ready(str(self.change), res))
        self.assertEqual(res.status, C.NOT_EVALUATED)
        path = self.change / ".flow" / "project-context-phase-0.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"status": "DEGRADED"}), encoding="utf-8")
        res = FG.build_res("probe")
        with mock.patch.object(FG, "_codebase_aware", return_value=True):
            self.assertFalse(FG._phase_zero_context_ready(str(self.change), res))
        path.write_text("[]", encoding="utf-8")
        res = FG.build_res("probe")
        with mock.patch.object(FG, "_codebase_aware", return_value=True):
            self.assertFalse(FG._phase_zero_context_ready(str(self.change), res))
        path.write_text(json.dumps({"status": "OK"}), encoding="utf-8")
        res = FG.build_res("probe")
        with mock.patch.object(FG, "_codebase_aware", return_value=True):
            self.assertTrue(FG._phase_zero_context_ready(str(self.change), res))
        self.assertEqual(res.status, C.PASS, res.lines)

    def test_ok_status_with_zero_hits_is_not_evaluated(self):
        res = FG.build_res("probe")

        def fake_assemble(*args, **kwargs):
            owner = kwargs["task"]["owner"]
            return _assemble_result("2", owner, codegraph={
                "status": "OK", "hit_count": 0, "hits": []})

        with mock.patch.object(FG, "_codebase_aware", return_value=True), \
                mock.patch.object(GOV, "assemble", side_effect=fake_assemble):
            FG._phase_project_context(str(self.change), str(self.repo), "2", res)
        self.assertEqual(res.status, C.NOT_EVALUATED, res.lines)
        payload = json.loads(
            (self.change / ".flow" / "project-context-phase-2.json").read_text(encoding="utf-8"))
        self.assertEqual(payload["status"], "DEGRADED")

    def test_malformed_task_graph_falls_back_owner(self):
        (self.change / "task-graph.json").write_text("[]", encoding="utf-8")
        self.assertEqual(FG._phase_context_owner(str(self.change), "3"),
                         "engineering-backend-architect")

    def _seed_flow(self):
        flow = self.change / ".flow"
        flow.mkdir(exist_ok=True)
        (flow / "route.json").write_text("{}", encoding="utf-8")
        (flow / "project-context-phase-0.json").write_text(
            json.dumps({"status": "OK"}), encoding="utf-8")
        return flow

    def test_cmd_phase_writes_phase_one_context(self):
        flow = self._seed_flow()

        def fake_assemble(*args, **kwargs):
            owner = kwargs["task"]["owner"]
            return _assemble_result(kwargs["phase"], owner)

        args = argparse.Namespace(change_dir=str(self.change), phase="1",
                                  repo=str(self.repo), json=False)
        with mock.patch.object(FG, "_codebase_aware", return_value=True), \
                mock.patch.object(FG, "_codebase_aware_gate"), \
                mock.patch.object(FG, "_requirement_gate"), \
                mock.patch.object(FG, "_decision_check", return_value=(True, {"mode": "test"})), \
                mock.patch.object(GOV, "assemble", side_effect=fake_assemble), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(FG.cmd_phase(args), 0)
        payload = json.loads(
            (flow / "project-context-phase-1.json").read_text(encoding="utf-8"))
        self.assertEqual(payload["owner"], "engineering-software-architect")
        self.assertEqual(payload["status"], "OK")

    def test_cmd_phase_blocks_phase_one_without_phase_zero_ok(self):
        flow = self.change / ".flow"
        flow.mkdir(exist_ok=True)
        (flow / "route.json").write_text("{}", encoding="utf-8")
        args = argparse.Namespace(change_dir=str(self.change), phase="1",
                                  repo=str(self.repo), json=False)
        with mock.patch.object(FG, "_codebase_aware", return_value=True), \
                mock.patch.object(FG, "_codebase_aware_gate"), \
                mock.patch.object(FG, "_requirement_gate"), \
                mock.patch.object(FG, "_decision_check", return_value=(True, {"mode": "test"})), \
                mock.patch.object(GOV, "assemble") as assemble, \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(FG.cmd_phase(args), 2)
        assemble.assert_not_called()
        self.assertFalse((flow / "project-context-phase-1.json").exists())

    def test_done_writes_phase_four_context(self):
        flow = self._seed_flow()
        risk_res = mock.Mock(status=C.PASS, lines=[])

        def fake_assemble(*args, **kwargs):
            return _assemble_result(kwargs["phase"], kwargs["task"]["owner"])

        args = argparse.Namespace(change_dir=str(self.change), repo=str(self.repo),
                                  json=False)
        with mock.patch.object(FG, "_codebase_aware", return_value=True), \
                mock.patch.object(FG, "_requirement_gate"), \
                mock.patch.object(FG.RP, "check_change", return_value=risk_res), \
                mock.patch.object(FG, "_apply_baseline"), \
                mock.patch.object(FG, "_decision_check", return_value=(True, {"mode": "test"})), \
                mock.patch.object(GOV, "assemble", side_effect=fake_assemble), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(FG.cmd_done(args), 0)
        payload = json.loads(
            (flow / "project-context-phase-4.json").read_text(encoding="utf-8"))
        self.assertEqual(payload["owner"], "engineering-code-reviewer")
        self.assertEqual(payload["status"], "OK")

    def test_archived_writes_phase_five_context(self):
        flow = self._seed_flow()
        risk_res = mock.Mock(status=C.PASS, lines=[])

        def fake_assemble(*args, **kwargs):
            return _assemble_result(kwargs["phase"], kwargs["task"]["owner"])

        args = argparse.Namespace(change_dir=str(self.change), repo=str(self.repo),
                                  json=False)
        with mock.patch.object(FG, "_codebase_aware", return_value=True), \
                mock.patch.object(FG, "_requirement_gate"), \
                mock.patch.object(FG.RP, "check_change", return_value=risk_res), \
                mock.patch.object(FG, "_apply_baseline"), \
                mock.patch.object(FG, "_release_approval"), \
                mock.patch.object(FG, "_refresh_project_knowledge",
                                  return_value={"assets": 1}), \
                mock.patch.object(GOV, "assemble", side_effect=fake_assemble), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(FG.cmd_archived(args), 0)
        payload = json.loads(
            (flow / "project-context-phase-5.json").read_text(encoding="utf-8"))
        self.assertEqual(payload["owner"], "engineering-technical-writer")
        self.assertEqual(payload["status"], "OK")


if __name__ == "__main__":
    unittest.main()
