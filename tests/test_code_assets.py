"""Code asset discovery and reuse decisions with search evidence."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from wf import code_assets as CA  # noqa: E402


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class AssetTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _project(self):
        write(self.tmp / "pom.xml", "<project/>")
        write(self.tmp / "src/main/java/common/IdempotentExecutor.java",
              "public class IdempotentExecutor { public void run() {} }")
        write(self.tmp / "src/main/java/common/CommonResult.java",
              "public class CommonResult<T> {}")
        write(self.tmp / "src/main/java/common/RedisLockManager.java",
              "public class RedisLockManager { boolean tryLock() { return true; } }")
        write(self.tmp / "src/main/java/order/OrderService.java",
              "class OrderService { void export() {} }")

    def test_discover_assets_with_evidence(self):
        self._project()
        reg = CA.discover(self.tmp, ROOT)
        kinds = {a["kind"] for a in reg["assets"]}
        self.assertIn("idempotency", kinds)
        self.assertIn("lock", kinds)
        self.assertIn("result", kinds)
        self.assertTrue(all(a["file"] for a in reg["assets"]))

    def test_asset_callers(self):
        self._project()
        write(self.tmp / "src/main/java/order/ExportService.java",
              "class ExportService { IdempotentExecutor ex; void run(){ ex.run(); } }")
        reg = CA.discover(self.tmp, ROOT)
        asset = next(a for a in reg["assets"] if a["symbol"] == "IdempotentExecutor")
        self.assertTrue(any("ExportService" in c for c in asset["callers"]))

    def test_reuse_when_candidate_exists(self):
        self._project()
        out = CA.analyze("订单导出需要幂等", self.tmp, ROOT)
        self.assertEqual(out["decision"], "REUSE")
        self.assertEqual(out["candidates"][0]["symbol"], "IdempotentExecutor")
        self.assertTrue(out["requires_semantic_review"])
        self.assertGreaterEqual(sum(1 for s in out["searches"] if s.get("executed")), 2)

    def test_new_requires_two_searches(self):
        self._project()
        out = CA.analyze("区块链发票核销", self.tmp, ROOT)
        self.assertEqual(out["decision"], "NEW")
        self.assertGreaterEqual(sum(1 for s in out["searches"] if s.get("executed")), 2)

    def test_deprecated_candidate_is_refactor(self):
        write(self.tmp / "src/main/java/common/OldIdempotentExecutor.java",
              "@Deprecated public class OldIdempotentExecutor { }")
        out = CA.analyze("幂等执行", self.tmp, ROOT, kind_hint="idempotency")
        self.assertEqual(out["decision"], "REFACTOR")
        self.assertIn("deprecated", out["reason"])

    def test_verify_applied_reuse(self):
        self._project()
        out = CA.analyze("订单导出需要幂等", self.tmp, ROOT)
        good = CA.verify_applied(out, "IdempotentExecutor.run();")
        bad = CA.verify_applied(out, "class NewExecutor {}")
        self.assertTrue(good["ok"])
        self.assertFalse(bad["ok"])

    def test_no_terms_blocks_new(self):
        out = CA.analyze("", self.tmp, ROOT)
        self.assertEqual(out["decision"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
