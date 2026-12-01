"""身份验证器测试：HMAC / command / 失败关闭 / 重放。"""

from __future__ import annotations

import datetime
import hashlib
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RUNNER = os.path.join(ROOT, "eval", "intent", "runner")
sys.path.insert(0, RUNNER)
sys.path.insert(0, os.path.dirname(__file__))
import identity_verifier as IV  # noqa: E402
import intent_gate as GT  # noqa: E402
import test_intent_eval_v2 as base  # noqa: E402

SECRET = "test-hmac-secret"

_HOST_PATCH = None


def setUpModule():
    # make_request/decide re-detect the host after bootstrap; pin it so the
    # suite behaves the same under CI or an arbitrary developer shell.
    global _HOST_PATCH
    fake = {"host": "zcode", "confidence": "high", "evidence": ["test"],
            "parent_chain": [], "popup": "supported",
            "adapter": "zcode-question-tool", "approval_mode": "host-popup",
            "instruction": "test", "fallback": "test",
            "identity": {"suggested_reviewer": "human-2", "identity_verified": False}}
    _HOST_PATCH = mock.patch.object(GT, "detect_host", return_value=fake)
    _HOST_PATCH.start()


def tearDownModule():
    if _HOST_PATCH is not None:
        _HOST_PATCH.stop()


def iso(delta_seconds=300):
    t = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(
        seconds=delta_seconds)
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def request_sha(path):
    with open(path, encoding="utf-8") as fh:
        req = json.load(fh)
    return hashlib.sha256(json.dumps(req, ensure_ascii=False, sort_keys=True)
                          .encode()).hexdigest()


def make_token(tmp, req_path, gate="run", decision="approve", reviewer="human-2",
               reviewer_id="id-2", expires=300, nonce="n-1", secret=SECRET):
    payload = {
        "token_version": IV.HMAC_TOKEN_VERSION,
        "reviewer": reviewer,
        "reviewer_id": reviewer_id,
        "gate": gate,
        "decision": decision,
        "request_sha256": request_sha(req_path),
        "issued_at": iso(-1),
        "expires_at": iso(expires),
        "nonce": nonce,
    }
    payload["signature"] = IV.sign_payload(payload, secret)
    path = os.path.join(tmp, f"token-{nonce}.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh)
    return path


def ready(tmp):
    cases = [base.label("D01", hard_fail=False)]
    ds = base.make_dataset(tmp, cases)
    runs = base.write_runs(tmp, {"D01": base.good_output()}, cases,
                           isolation_verified=True)
    ind = base.write_independence(tmp)
    human = base.write_human(tmp, {"D01": "PASS"})
    import intent_score as SC
    report = SC.build_report(ds, "dev", runs, SC.DEFAULT_THRESHOLDS,
                             human_scorecard=human, independence_path=ind)
    report_path = os.path.join(tmp, "score.json")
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
    out = os.path.join(tmp, "gate")
    GT.make_request(ds, "dev", runs, report_path, out)
    return out, os.path.join(out, "gate-request.json")


class HmacTest(unittest.TestCase):
    def setUp(self):
        self.old = os.environ.get(IV.HMAC_SECRET_ENV)
        os.environ[IV.HMAC_SECRET_ENV] = SECRET

    def tearDown(self):
        if self.old is None:
            os.environ.pop(IV.HMAC_SECRET_ENV, None)
        else:
            os.environ[IV.HMAC_SECRET_ENV] = self.old

    def test_valid_token_records_verified_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            out, req = ready(tmp)
            token = make_token(tmp, req)
            res = GT.decide(req, "run", "approve", "human-2", "ok", out,
                            identity_token=token, identity_verifier="hmac",
                            require_identity=True)
            self.assertEqual(res["status"], "RECORDED")
            self.assertTrue(res["decision"]["identity_verified"])
            self.assertEqual(res["decision"]["identity"]["reviewer_id"], "id-2")

    def test_wrong_signature_is_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            out, req = ready(tmp)
            token = make_token(tmp, req, secret="other-secret")
            res = GT.decide(req, "run", "approve", "human-2", "ok", out,
                            identity_token=token, identity_verifier="hmac")
            self.assertEqual(res["status"], "BLOCKED")
            self.assertTrue(any("签名" in p for p in res["problems"]))

    def test_expired_and_request_mismatch_are_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            out, req = ready(tmp)
            expired = make_token(tmp, req, expires=-10, nonce="n-exp")
            res = GT.decide(req, "run", "approve", "human-2", "ok", out,
                            identity_token=expired, identity_verifier="hmac")
            self.assertEqual(res["status"], "BLOCKED")
            other = make_token(tmp, req, nonce="n-gate")
            with open(other, encoding="utf-8") as fh:
                data = json.load(fh)
            data["gate"] = "final"
            data["signature"] = IV.sign_payload(data, SECRET)
            with open(other, "w") as fh:
                json.dump(data, fh)
            res2 = GT.decide(req, "run", "approve", "human-2", "ok", out,
                             identity_token=other, identity_verifier="hmac")
            self.assertEqual(res2["status"], "BLOCKED")

    def test_replay_is_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            out, req = ready(tmp)
            token = make_token(tmp, req, nonce="n-replay")
            res1 = GT.decide(req, "run", "approve", "human-2", "ok", out,
                             identity_token=token, identity_verifier="hmac")
            res2 = GT.decide(req, "run", "approve", "human-2", "ok", out,
                             identity_token=token, identity_verifier="hmac")
            self.assertEqual(res1["status"], "RECORDED")
            self.assertEqual(res2["status"], "BLOCKED")
            self.assertTrue(any("重放" in p for p in res2["problems"]))

    def test_reviewer_must_match_token(self):
        with tempfile.TemporaryDirectory() as tmp:
            out, req = ready(tmp)
            token = make_token(tmp, req, reviewer="human-2")
            res = GT.decide(req, "run", "approve", "someone-else", "ok", out,
                            identity_token=token, identity_verifier="hmac")
            self.assertEqual(res["status"], "BLOCKED")

    def test_require_identity_blocks_without_token(self):
        with tempfile.TemporaryDirectory() as tmp:
            out, req = ready(tmp)
            res = GT.decide(req, "run", "approve", "human-2", "ok", out,
                            identity_verifier="none", require_identity=True)
            self.assertEqual(res["status"], "BLOCKED")

    def test_corrupt_nonce_store_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            out, req = ready(tmp)
            token = make_token(tmp, req, nonce="n-corrupt")
            nonce_dir = os.path.join(tmp, ".flow")
            os.makedirs(nonce_dir, exist_ok=True)
            with open(os.path.join(nonce_dir, "identity-nonces.json"), "w") as fh:
                fh.write("{not json")
            res = GT.decide(req, "run", "approve", "human-2", "ok", out,
                            identity_token=token, identity_verifier="hmac")
            self.assertEqual(res["status"], "BLOCKED")
            self.assertTrue(any("nonce" in p for p in res["problems"]))

    def test_missing_secret_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            out, req = ready(tmp)
            token = make_token(tmp, req)
            os.environ.pop(IV.HMAC_SECRET_ENV, None)
            res = GT.decide(req, "run", "approve", "human-2", "ok", out,
                            identity_token=token, identity_verifier="hmac")
            self.assertEqual(res["status"], "BLOCKED")


class CommandVerifierTest(unittest.TestCase):
    def _cmd(self, tmp, verified=True):
        path = os.path.join(tmp, "verify.py")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(
                "import json, sys\n"
                "t = json.load(sys.stdin)\n"
                f"print(json.dumps({{'verified': {str(verified)},"
                " 'reviewer': 'human-2', 'reviewer_id': 'id-cmd',"
                " 'request_sha256': t['request_sha256'], 'gate': t['gate'],"
                " 'decision': t['decision'], 'issued_at': t['issued_at'],"
                " 'expires_at': t['expires_at'], 'nonce': t.get('nonce', 'cmd-nonce'),"
                " 'source': 'test-oidc'}))\n")
        return f"{sys.executable} {path}"

    def test_command_verifier_valid_and_invalid(self):
        with tempfile.TemporaryDirectory() as tmp:
            out, req = ready(tmp)
            token = os.path.join(tmp, "token.json")
            with open(token, "w") as fh:
                json.dump({"request_sha256": request_sha(req), "gate": "run",
                           "decision": "approve", "issued_at": iso(-1),
                           "expires_at": iso(300), "nonce": "cmd-nonce-1"}, fh)
            res = GT.decide(req, "run", "approve", "human-2", "ok", out,
                            identity_token=token, identity_verifier="oidc",
                            identity_cmd=self._cmd(tmp), require_identity=True)
            self.assertEqual(res["status"], "RECORDED")
            self.assertEqual(res["decision"]["identity"]["source"], "test-oidc")

            bad_out = os.path.join(tmp, "gate-bad")
            GT.make_request(os.path.join(tmp, "dataset"), "dev",
                            os.path.join(tmp, "runs"),
                            os.path.join(tmp, "score.json"), bad_out)
            bad_req = os.path.join(bad_out, "gate-request.json")
            res2 = GT.decide(bad_req, "run", "approve", "human-2", "ok", bad_out,
                             identity_token=token, identity_verifier="oidc",
                             identity_cmd=self._cmd(tmp, verified=False))
            self.assertEqual(res2["status"], "BLOCKED")


class ClaimsEqualityTest(unittest.TestCase):
    def _claims(self, reviewer="reviewer-a", reviewer_id="reviewer-a"):
        return {
            "request_sha256": "r", "gate": "decision", "decision": "accept",
            "reviewer": reviewer, "reviewer_id": reviewer_id,
            "expires_at": "2099-01-01T00:00:00Z",
            "issued_at": "2026-01-01T00:00:00Z",
        }

    def test_reviewer_may_equal_reviewer_id(self):
        self.assertEqual(
            IV._check_claims(self._claims(), "r", "decision", "accept", "runner"), [])

    def test_reviewer_may_not_equal_runner(self):
        problems = IV._check_claims(
            self._claims(reviewer="runner", reviewer_id="runner-a"),
            "r", "decision", "accept", "runner")
        self.assertIn("identity.reviewer 等于 runner", problems)


class HostBindingTest(unittest.TestCase):
    def test_ready_request_blocks_decide_after_host_change(self):
        # Negative sample: a host switch after bootstrap invalidates the profile.
        with tempfile.TemporaryDirectory() as tmp:
            out, req = ready(tmp)
            other = {"host": "cursor", "confidence": "high", "evidence": ["test"],
                     "parent_chain": [], "popup": "unknown", "adapter": None,
                     "approval_mode": "fallback", "instruction": "test",
                     "fallback": "test",
                     "identity": {"suggested_reviewer": "human-2",
                                  "identity_verified": False}}
            with mock.patch.object(GT, "detect_host", return_value=other):
                res = GT.decide(req, "run", "approve", "human-2", "ok", out)
            self.assertEqual(res["status"], "BLOCKED")
            self.assertTrue(any("宿主" in p for p in res["problems"]))


if __name__ == "__main__":
    unittest.main()
