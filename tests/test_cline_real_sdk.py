"""Opt-in real SDK / real model integration test.

This is NOT run by the default suite (no network, no spend). Enable with:

    OPENSPEC_REAL_MODEL=1 python3 -m unittest tests.test_cline_real_sdk -v

and supply a provider via either:
  * OPENSPEC_MODEL_PROVIDER / OPENSPEC_MODEL_ID / OPENSPEC_MODEL_BASE_URL /
    OPENSPEC_MODEL_API_KEY environment variables, or
  * an existing ZCode credential-store provider name:
    OPENSPEC_REAL_FROM_ZCODE=deepseek

The test exercises the real pinned @cline/sdk against the real endpoint: tool
registration, event subscription, usage telemetry, and candidate edits. A cheap
negative sample (1-token budget) asserts the worker refuses rather than lying.
"""
from __future__ import annotations

import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import workflow_run as W  # noqa: E402
from wf import provider as PROVIDER  # noqa: E402

ENABLED = os.environ.get("OPENSPEC_REAL_MODEL") == "1"


def resolve_real():
    if os.environ.get("OPENSPEC_MODEL_PROVIDER") and os.environ.get("OPENSPEC_MODEL_ID"):
        return PROVIDER.resolve()
    name = os.environ.get("OPENSPEC_REAL_FROM_ZCODE", "deepseek")
    return PROVIDER.resolve(from_zcode=name)


@unittest.skipUnless(ENABLED, "set OPENSPEC_REAL_MODEL=1 to run against a real model")
class RealModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.provider = resolve_real()
        if not cls.provider.api_key:
            raise unittest.SkipTest("no real model credential available")

    def request(self, **over):
        base = {
            "version": 1, "taskId": "T01", "attemptId": "real-1",
            "provider": self.provider.provider, "model": self.provider.model,
            "baseUrl": self.provider.base_url,
            "prompt": "Use write_candidate to set src/value.py to exactly 'VALUE = 2\\n'. Then stop.",
            "files": {"src/value.py": "VALUE = 1\n"},
            "writePaths": ["src/value.py"],
            "limits": {"tokens": 4000, "toolCalls": 5, "iterations": 6, "timeoutMs": 120000},
            "systemPrompt": "You are a task-scoped agent. Only the supplied tools exist. "
                            "Propose the edit with write_candidate and stop. Do not claim tests passed.",
        }
        base.update(over)
        return base

    def test_real_candidate_and_usage(self):
        result = W.call_worker(self.request(), 180, env=self.provider.child_env(), sandbox=None)
        self.assertEqual(result["status"], "CANDIDATE", result.get("reason"))
        self.assertEqual(result["edits"]["src/value.py"], "VALUE = 2\n")
        self.assertGreater(result["usage"]["inputTokens"] + result["usage"]["outputTokens"], 0)
        self.assertGreaterEqual(result["usage"]["usageEvents"], 1)
        self.assertEqual(result["modelInfo"]["model"], self.provider.model)
        self.assertTrue(result["modelInfo"].get("sdk"))
        self.assertTrue(any(e.get("type") == "usage-updated" for e in result["events"]))

    def test_real_token_budget_is_rejected_not_ignored(self):
        result = W.call_worker(self.request(limits={"tokens": 1, "toolCalls": 5, "timeoutMs": 120000}),
                               180, env=self.provider.child_env(), sandbox=None)
        self.assertIn(result["status"], ("REJECTED", "NOT_EVALUATED"))
        self.assertNotEqual(result["status"], "CANDIDATE")

    def test_invalid_credential_is_not_evaluated(self):
        env = dict(os.environ)
        env[PROVIDER.API_KEY_ENV] = "invalid-key-for-test"
        result = W.call_worker(self.request(), 120, env=env, sandbox=None)
        self.assertEqual(result["status"], "NOT_EVALUATED")


if __name__ == "__main__":
    unittest.main()
