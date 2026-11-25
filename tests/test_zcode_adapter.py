"""ZCode/DeepSeek adapter tests: config resolution, redaction, request shape.

No real network calls and no real API keys are used here.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RUNNER = os.path.join(ROOT, "eval", "intent", "runner")
sys.path.insert(0, RUNNER)
import zcode_model_adapter as ZA  # noqa: E402

SECRET = "sk-test-secret-1234567890"


def write_config(tmp, name="deepseek", base_url="https://api.example.test/anthropic"):
    path = os.path.join(tmp, "config.json")
    payload = {
        "provider": {
            "prov-1": {
                "name": name,
                "kind": "anthropic",
                "options": {"baseURL": base_url, "apiKey": SECRET},
                "models": {"deepseek-flash": {"limit": {"context": 1000}}},
            }
        }
    }
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh)
    return path


class ResolveTest(unittest.TestCase):
    def test_resolves_by_name_and_never_prints_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_config(tmp)
            provider = ZA.resolve_provider(path, "deepseek")
            self.assertEqual(provider["model"], "deepseek-flash")
            self.assertEqual(provider["base_url"], "https://api.example.test/anthropic")
            self.assertEqual(provider["api_key"], SECRET)
            info = ZA.info_payload(provider)
            blob = json.dumps(info, ensure_ascii=False)
            self.assertNotIn(SECRET, blob)
            self.assertTrue(info["api_key_present"])

    def test_missing_provider_is_config_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_config(tmp, name="other")
            with self.assertRaises(ValueError):
                ZA.resolve_provider(path, "deepseek")

    def test_info_cli_output_has_no_secret(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_config(tmp)
            old = os.environ.get("INTENT_ZCODE_CONFIG")
            os.environ["INTENT_ZCODE_CONFIG"] = path
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf):
                    rc = ZA.main(["--info"])
            finally:
                if old is None:
                    os.environ.pop("INTENT_ZCODE_CONFIG", None)
                else:
                    os.environ["INTENT_ZCODE_CONFIG"] = old
            self.assertEqual(rc, 0)
            self.assertNotIn(SECRET, buf.getvalue())


class ShapeTest(unittest.TestCase):
    def test_redact_removes_keys_and_bearer_tokens(self):
        text = f"key={SECRET} header=Bearer abcdefgh12345678"
        out = ZA.redact(text)
        self.assertNotIn(SECRET, out)
        self.assertNotIn("abcdefgh12345678", out)
        self.assertIn("[REDACTED]", out)

    def test_extract_anthropic_and_openai_shapes(self):
        anthropic = json.dumps({"content": [{"type": "text", "text": "a"},
                                            {"type": "text", "text": "b"}]})
        self.assertEqual(ZA.extract_text(anthropic), "ab")
        thinking_only = json.dumps({"content": [{"type": "thinking", "thinking": "why"}]})
        self.assertEqual(ZA.extract_text(thinking_only), "why")
        openai = json.dumps({"choices": [{"message": {"content": "ok"}}]})
        self.assertEqual(ZA.extract_text(openai), "ok")
        with self.assertRaises(ValueError):
            ZA.extract_text("{}")

    def test_post_uses_api_key_header_and_model_payload(self):
        captured = {}

        class FakeResp:
            status = 200

            def read(self):
                return b'{"content":[{"type":"text","text":"ok"}]}'

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

        def fake_urlopen(req, timeout, **kwargs):
            captured["url"] = req.full_url
            captured["headers"] = {k.lower(): v for k, v in req.header_items()}
            captured["body"] = json.loads(req.data.decode())
            captured["has_context"] = "context" in kwargs
            return FakeResp()

        with mock.patch.object(ZA.urllib.request, "urlopen", fake_urlopen):
            status, body, err = ZA._post(
                "https://api.example.test/anthropic/v1/messages",
                ZA.build_payload("deepseek-flash", "hi"), SECRET, 5)
        self.assertEqual(status, 200)
        self.assertEqual(err, "")
        self.assertEqual(captured["headers"]["x-api-key"], SECRET)
        self.assertEqual(captured["body"]["model"], "deepseek-flash")
        self.assertEqual(captured["body"]["messages"][0]["content"], "hi")
        self.assertTrue(captured["has_context"])
        self.assertNotIn(SECRET, body)


if __name__ == "__main__":
    unittest.main()
