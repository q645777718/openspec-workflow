"""Project discovery and architecture profiling from real file markers."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from wf import project_discovery as PD  # noqa: E402
from wf import architecture_profiler as AP  # noqa: E402


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class DiscoveryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_java_maven_profile(self):
        write(self.tmp / "pom.xml", "<project><modules><module>order</module></modules></project>")
        write(self.tmp / "order" / "pom.xml", "<project/>")
        write(self.tmp / "order" / "src/main/java/App.java",
              "public class App { public static void main(String[] a) {} }")
        write(self.tmp / "order" / "src/test/java/AppTest.java", "class AppTest {}")
        write(self.tmp / "application.yml", "spring: {}\n")
        write(self.tmp / "README.md", "# demo\n")
        p = PD.discover(self.tmp, ROOT)
        self.assertEqual(p["status"], "OK")
        self.assertIn("Java", p["languages"])
        self.assertIn("maven", p["build"]["kinds"])
        self.assertGreaterEqual(p["modules"]["count"], 1)
        self.assertEqual(p["tests"]["count"], 1)
        self.assertTrue(any(e["kind"] in ("java-main",) for e in p["entry_points"]))
        self.assertIn("README.md", p["conventions"])

    def test_missing_build_is_partial(self):
        write(self.tmp / "a.py", "print('x')\n")
        p = PD.discover(self.tmp, ROOT)
        self.assertEqual(p["status"], "PARTIAL")
        self.assertIn("build", p["reason"])

    def test_profile_is_fresh(self):
        write(self.tmp / "pom.xml", "<project/>")
        write(self.tmp / "src/main/java/A.java", "public static void main(String[] a) {}")
        PD.write_profile(self.tmp, ROOT)
        ok, reason = PD.profile_is_fresh(self.tmp, ROOT)
        self.assertTrue(ok, reason)
        write(self.tmp / "src/main/java/B.java", "class B {}")
        ok, reason = PD.profile_is_fresh(self.tmp, ROOT)
        self.assertFalse(ok)
        self.assertIn("stale", reason)


class ArchitectureTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _mvc(self, base: Path):
        write(base / "controller/UserController.java", "@RestController class UserController {}")
        write(base / "controller/OrderController.java", "@RestController class OrderController {}")
        write(base / "service/UserService.java", "@Service class UserService {}")
        write(base / "service/OrderService.java", "@Service class OrderService {}")
        write(base / "repository/UserRepository.java", "@Repository interface UserRepository {}")
        write(base / "repository/OrderRepository.java", "@Repository interface OrderRepository {}")

    def _ddd(self, base: Path):
        write(base / "domain/Order.java", "@Entity class Order {}")
        write(base / "domain/Customer.java", "@AggregateRoot class Customer {}")
        write(base / "domain/OrderRepository.java", "interface OrderRepository {}")
        write(base / "application/PlaceOrderService.java", "@Service class PlaceOrderService {}")
        write(base / "infrastructure/JpaOrderRepository.java",
              "@Repository class JpaOrderRepository implements OrderRepository {}")

    def test_mvc_detected_from_markers(self):
        self._mvc(self.tmp)
        p = AP.profile(self.tmp, ROOT)
        self.assertEqual(p["project_style"], "mvc")
        self.assertGreater(p["confidence"], 0)
        self.assertEqual(p["basis"], "content markers only; directory names are never sufficient")

    def test_ddd_detected(self):
        self._ddd(self.tmp)
        p = AP.profile(self.tmp, ROOT)
        self.assertEqual(p["project_style"], "ddd")
        self.assertEqual(p["modules"][0]["style"], "ddd")

    def test_dir_name_alone_is_not_enough(self):
        write(self.tmp / "domain/Foo.java", "class Foo {}")
        p = AP.profile(self.tmp, ROOT)
        self.assertEqual(p["project_style"], "unknown")
        self.assertIn(".", p["unknowns"])

    def test_mixed_project(self):
        write(self.tmp / "pom.xml", "<project><modules><module>a</module><module>b</module></modules></project>")
        self._mvc(self.tmp / "a")
        self._ddd(self.tmp / "b")
        p = AP.profile(self.tmp, ROOT)
        self.assertEqual(p["project_style"], "mixed")
        styles = {m["dir"]: m["style"] for m in p["modules"] if m["style"] != "unknown"}
        self.assertEqual(styles.get("a"), "mvc")
        self.assertEqual(styles.get("b"), "ddd")

    def test_conventions_observed(self):
        write(self.tmp / "common/CommonResult.java", "class CommonResult {}")
        write(self.tmp / "web/GlobalExceptionHandler.java",
              "@RestControllerAdvice class GlobalExceptionHandler { @ExceptionHandler void h() {} }")
        write(self.tmp / "service/UserService.java", "@Service class UserService { @Transactional void a() {} }")
        p = AP.profile(self.tmp, ROOT)
        obs = p["engineering_conventions"]["observed"]
        self.assertIn("unified_result", obs)
        self.assertIn("exception_handler", obs)
        self.assertIn("transaction", obs)


if __name__ == "__main__":
    unittest.main()
