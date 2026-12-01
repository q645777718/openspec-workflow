"""人工审批门禁测试：Agent 不能替人类 approve，门禁按状态阻止。"""

from __future__ import annotations

import json
import os
from unittest import mock
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RUNNER = os.path.join(ROOT, "eval", "intent", "runner")
sys.path.insert(0, RUNNER)
sys.path.insert(0, os.path.dirname(__file__))
import intent_gate as GT  # noqa: E402
import intent_score as SC  # noqa: E402
import test_intent_eval_v2 as base  # noqa: E402

REAL_DETECT_HOST = GT.detect_host


def make_ready(tmp, approved=True, same_person=False):
    cases = [base.label("D01", hard_fail=False), base.label("D02", hard_fail=False)]
    ds = base.make_dataset(tmp, cases, approved=approved)
    runs = base.write_runs(tmp, {"D01": base.good_output(), "D02": base.good_output()},
                           cases, isolation_verified=True)
    ind = base.write_independence(tmp, same=same_person)
    human = base.write_human(tmp, {"D01": "PASS", "D02": "PASS"})
    report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                             human_scorecard=human, independence_path=ind)
    report_path = os.path.join(tmp, "score-report.json")
    with open(report_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh)
    fake = {"host": "zcode", "confidence": "high", "evidence": ["test"],
            "parent_chain": [], "popup": "supported",
            "adapter": "zcode-question-tool", "approval_mode": "host-popup",
            "instruction": "test", "fallback": "test",
            "identity": {"suggested_reviewer": "human-2", "identity_verified": False}}
    with mock.patch.object(GT, "detect_host", return_value=fake):
        GT.bootstrap(tmp, "request", runner="test-runner")
        GT.bootstrap(tmp, "confirm", reviewer="human-2", decision="approve",
                     smoke_ok=True, runner="test-runner")
    return ds, runs, report_path


class GateTest(unittest.TestCase):
    def setUp(self):
        # The profile pins a host at bootstrap; make_request/decide re-detect it.
        # Pin detection for the whole test so a CI/other host cannot turn the
        # fixture into a host switch (which would legitimately block the gate).
        self._host_patch = mock.patch.object(
            GT, "detect_host",
            return_value=self._fake_host("zcode", "host-popup", "supported"))
        self._host_patch.start()
        self.addCleanup(self._host_patch.stop)

    def test_request_lists_gates_and_runner(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds, runs, report = make_ready(tmp)
            out = os.path.join(tmp, "gate")
            req = GT.make_request(ds, "dev", runs, report, out)
            self.assertEqual(req["kind"], "human-approval-request")
            self.assertEqual(req["runner"], "test-runner")
            self.assertTrue(req["gates"]["run"]["can_approve"])
            self.assertTrue(req["gates"]["final"]["can_approve"])
            self.assertTrue(os.path.isfile(os.path.join(out, "gate-request.md")))

    def test_agent_cannot_use_runner_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds, runs, report = make_ready(tmp)
            out = os.path.join(tmp, "gate")
            GT.make_request(ds, "dev", runs, report, out)
            res = GT.decide(os.path.join(out, "gate-request.json"), "run",
                            "approve", "test-runner", "self approve", out)
            self.assertEqual(res["status"], "BLOCKED")
            self.assertTrue(any("reviewer == runner" in p for p in res["problems"]))

    def test_final_approve_blocked_when_not_evaluated(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds, runs, report = make_ready(tmp, approved=False)
            out = os.path.join(tmp, "gate")
            GT.make_request(ds, "dev", runs, report, out)
            res = GT.decide(os.path.join(out, "gate-request.json"), "final",
                            "approve", "human-2", "looks good", out)
            self.assertEqual(res["status"], "BLOCKED")

    def test_run_approve_and_reject_are_recorded(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds, runs, report = make_ready(tmp)
            out = os.path.join(tmp, "gate")
            GT.make_request(ds, "dev", runs, report, out)
            req = os.path.join(out, "gate-request.json")
            res1 = GT.decide(req, "run", "approve", "human-2", "9/9 evidence ok", out)
            self.assertEqual(res1["status"], "RECORDED")
            res2 = GT.decide(req, "final", "reject", "human-2",
                             "want independent scoring first", out)
            self.assertEqual(res2["status"], "RECORDED")
            status = GT.show_status(req, out)
            self.assertEqual(len(status["decisions"]), 2)

    def test_reject_requires_reason(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds, runs, report = make_ready(tmp)
            out = os.path.join(tmp, "gate")
            GT.make_request(ds, "dev", runs, report, out)
            res = GT.decide(os.path.join(out, "gate-request.json"), "run",
                            "reject", "human-2", "", out)
            self.assertEqual(res["status"], "BLOCKED")

    def test_detect_host_zcode_cursor_claude_codex_ci_unknown(self):
        cases = [
            ({"ZCODE_ENV": "1"}, [], "zcode", "host-popup", "supported"),
            ({"CURSOR_TRACE_ID": "x"}, [], "cursor", "fallback", "unknown"),
            ({"CLAUDECODE": "1"}, [], "claude-code", "fallback", "unknown"),
            ({"CODEX_HOME": "/tmp/x"}, [], "codex", "fallback", "unknown"),
            ({"CI": "true"}, [], "ci", "blocked", "unsupported"),
            ({}, [], "unknown", "fallback", "unknown"),
        ]
        for env, parents, host, mode, popup in cases:
            with tempfile.TemporaryDirectory() as home:
                got = REAL_DETECT_HOST(environ=env, parents=parents, home=home,
                                       git_name="")
            self.assertEqual(got["host"], host, env)
            self.assertEqual(got["approval_mode"], mode, env)
            self.assertEqual(got["popup"], popup, env)

    def test_request_records_host_and_approval_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds, runs, report = make_ready(tmp)
            out = os.path.join(tmp, "gate")
            fake = {"host": "zcode", "confidence": "high", "evidence": [],
                    "parent_chain": [], "popup": "supported",
                    "adapter": "zcode-question-tool", "approval_mode": "host-popup",
                    "instruction": "x", "fallback": "y",
                    "identity": {"suggested_reviewer": "h", "identity_verified": False}}
            with mock.patch.object(GT, "detect_host", return_value=fake):
                req = GT.make_request(ds, "dev", runs, report, out)
            self.assertEqual(req["host"]["host"], "zcode")
            self.assertEqual(req["approval"]["mode"], "host-popup")
            with open(os.path.join(out, "gate-request.md"), encoding="utf-8") as fh:
                text = fh.read()
            self.assertIn("host: `zcode`", text)

    def test_request_and_decide_block_on_host_change(self):
        # Negative sample: host binding is product behaviour, not fixture noise.
        with tempfile.TemporaryDirectory() as tmp:
            ds, runs, report = make_ready(tmp)
            out = os.path.join(tmp, "gate")
            other = self._fake_host("cursor", "fallback", "unknown")
            with mock.patch.object(GT, "detect_host", return_value=other):
                blocked = GT.make_request(ds, "dev", runs, report, out)
                self.assertEqual(blocked["status"], "BLOCKED")
                self.assertFalse(os.path.isfile(os.path.join(out, "gate-request.json")))
            req = GT.make_request(ds, "dev", runs, report, out)
            self.assertEqual(req["kind"], "human-approval-request")
            with mock.patch.object(GT, "detect_host", return_value=other):
                res = GT.decide(os.path.join(out, "gate-request.json"), "run",
                                "approve", "human-2", "ok", out)
            self.assertEqual(res["status"], "BLOCKED")
            self.assertTrue(any("宿主" in p for p in res["problems"]))

    def test_gate_requires_ready_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds, runs, report = make_ready(tmp)
            out = os.path.join(tmp, "gate")
            profile = os.path.join(tmp, ".flow", "approval-profile.json")
            os.remove(profile)
            req = GT.make_request(ds, "dev", runs, report, out)
            self.assertEqual(req["status"], "BLOCKED")
            self.assertTrue(any("approval-profile" in p for p in req["problems"]))

    def test_decide_requires_ready_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds, runs, report = make_ready(tmp)
            out = os.path.join(tmp, "gate")
            GT.make_request(ds, "dev", runs, report, out)
            os.remove(os.path.join(tmp, ".flow", "approval-profile.json"))
            res = GT.decide(os.path.join(out, "gate-request.json"), "run",
                            "approve", "human-2", "ok", out)
            self.assertEqual(res["status"], "BLOCKED")

    def test_profile_tamper_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds, runs, report = make_ready(tmp)
            out = os.path.join(tmp, "gate")
            GT.make_request(ds, "dev", runs, report, out)
            path = os.path.join(tmp, ".flow", "approval-profile.json")
            with open(path, encoding="utf-8") as fh:
                profile = json.load(fh)
            profile["reviewer"] = "attacker"
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(profile, fh)
            res = GT.decide(os.path.join(out, "gate-request.json"), "run",
                            "approve", "attacker", "ok", out)
            self.assertEqual(res["status"], "BLOCKED")

    def test_profile_identity_policy_is_enforced(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = self._fake_host("zcode", "host-popup", "supported")
            with mock.patch.object(GT, "detect_host", return_value=fake):
                GT.bootstrap(tmp, "request", runner="agent", require_identity=True)
                blocked = GT.bootstrap(tmp, "confirm", reviewer="human-2",
                                       decision="approve", smoke_ok=True,
                                       runner="agent")
            self.assertEqual(blocked["status"], "BLOCKED")
            self.assertTrue(any("强身份" in p for p in blocked["problems"]))

    def test_interactive_decide_refuses_non_tty(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds, runs, report = make_ready(tmp)
            out = os.path.join(tmp, "gate")
            GT.make_request(ds, "dev", runs, report, out)
            rc = GT.main(["decide-interactive",
                          "--request", os.path.join(out, "gate-request.json"),
                          "--out", out])
            self.assertEqual(rc, 2)

    def _fake_host(self, host, mode, popup, adapter=None):
        return {"host": host, "confidence": "high", "evidence": ["test"],
                "parent_chain": [], "popup": popup, "adapter": adapter,
                "approval_mode": mode, "instruction": "test", "fallback": "test",
                "identity": {"suggested_reviewer": "h", "identity_verified": False}}

    def test_bootstrap_zcode_requires_popup_smoke_and_ready(self):
        with tempfile.TemporaryDirectory() as target:
            fake = self._fake_host("zcode", "host-popup", "supported",
                                   "zcode-question-tool")
            with mock.patch.object(GT, "detect_host", return_value=fake):
                req = GT.bootstrap(target, "request", runner="zcode-agent")
                self.assertEqual(req["status"], "PENDING")
                blocked = GT.bootstrap(target, "confirm", reviewer="human-2",
                                       decision="approve", smoke_ok=False,
                                       runner="zcode-agent")
                self.assertEqual(blocked["status"], "BLOCKED")
                same = GT.bootstrap(target, "confirm", reviewer="zcode-agent",
                                    decision="approve", smoke_ok=True,
                                    runner="zcode-agent")
                self.assertEqual(same["status"], "BLOCKED")
                ok = GT.bootstrap(target, "confirm", reviewer="human-2",
                                  decision="approve", smoke_ok=True,
                                  runner="zcode-agent")
            self.assertEqual(ok["status"], "READY")
            self.assertTrue(ok["profile"]["popup_verified"])
            self.assertFalse(ok["profile"]["identity_verified"])
            with open(os.path.join(target, ".flow", "approval-profile.json"),
                      encoding="utf-8") as fh:
                profile = json.load(fh)
            self.assertEqual(profile["status"], "READY")
            self.assertEqual(profile["reviewer"], "human-2")

    def test_bootstrap_fallback_and_blocked(self):
        with tempfile.TemporaryDirectory() as target:
            cursor = self._fake_host("cursor", "fallback", "unknown")
            with mock.patch.object(GT, "detect_host", return_value=cursor):
                GT.bootstrap(target, "request", runner="agent")
                ok = GT.bootstrap(target, "confirm", reviewer="human-2",
                                  decision="approve", runner="agent")
            self.assertEqual(ok["status"], "READY")
            self.assertFalse(ok["profile"]["popup_verified"])

        with tempfile.TemporaryDirectory() as target:
            ci = self._fake_host("ci", "blocked", "unsupported")
            with mock.patch.object(GT, "detect_host", return_value=ci):
                blocked = GT.bootstrap(target, "request", runner="ci-bot")
                again = GT.bootstrap(target, "request", runner="ci-bot")
                confirm = GT.bootstrap(target, "confirm", reviewer="human-2",
                                       decision="approve", runner="ci-bot")
            self.assertEqual(blocked["status"], "BLOCKED")
            self.assertEqual(again["status"], "BLOCKED")
            self.assertEqual(confirm["status"], "BLOCKED")

    def test_bootstrap_reuses_or_requires_force_on_host_change(self):
        with tempfile.TemporaryDirectory() as target:
            zcode = self._fake_host("zcode", "host-popup", "supported")
            with mock.patch.object(GT, "detect_host", return_value=zcode):
                GT.bootstrap(target, "request", runner="agent")
                again = GT.bootstrap(target, "request", runner="agent")
            self.assertEqual(again["status"], "EXISTS")
            cursor = self._fake_host("cursor", "fallback", "unknown")
            with mock.patch.object(GT, "detect_host", return_value=cursor):
                changed = GT.bootstrap(target, "request", runner="agent")
                forced = GT.bootstrap(target, "request", force=True, runner="agent")
            self.assertEqual(changed["status"], "BLOCKED")
            self.assertEqual(forced["status"], "PENDING")

    def test_labels_approve_requires_review_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds, runs, report = make_ready(tmp, approved=False)
            out = os.path.join(tmp, "gate")
            GT.make_request(ds, "dev", runs, report, out)
            res = GT.decide(os.path.join(out, "gate-request.json"), "labels",
                            "approve", "human-2", "labels ok", out)
            self.assertEqual(res["status"], "BLOCKED")
            self.assertTrue(any("review-file" in p for p in res["problems"]))


if __name__ == "__main__":
    unittest.main()
