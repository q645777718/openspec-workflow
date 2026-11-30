"""Docker isolation backend tests.

Unit tests always run (no daemon required). Integration tests are opt-in with
OPENSPEC_DOCKER_TESTS=1 because they build images and need a running daemon.
"""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from wf import docker as D  # noqa: E402
from wf import testrun as T  # noqa: E402

INTEGRATION = os.environ.get("OPENSPEC_DOCKER_TESTS") == "1"


class ArgvTests(unittest.TestCase):
    def test_worker_argv_has_no_host_mounts_and_is_hardened(self):
        argv = D.worker_argv("openspec-cline-worker:test")
        joined = " ".join(argv)
        self.assertIn("--read-only", argv)
        self.assertIn("--cap-drop", argv)
        self.assertIn("ALL", argv)
        self.assertIn("--network=bridge", argv)
        self.assertIn("--security-opt", argv)
        self.assertIn("no-new-privileges", argv)
        self.assertNotIn("-v", argv)
        self.assertNotIn("--volume", argv)
        self.assertIn("--user", argv)
        self.assertIn("1000:1000", argv)
        self.assertIn(D.API_KEY_ENV, argv)
        self.assertTrue(argv[-1].endswith("worker.mjs"))

    def test_test_argv_denies_network_by_default_and_has_no_mounts(self):
        argv = D.test_argv("openspec-test:test", "python3 -m unittest")
        self.assertIn("--network=none", argv)
        self.assertNotIn("-v", argv)
        self.assertIn("--cap-drop", argv)
        self.assertIn("PYTHONDONTWRITEBYTECODE=1", argv)
        self.assertEqual(argv[-1], "python3 -m unittest")
        net = D.test_argv("openspec-test:test", "true", network=True)
        self.assertIn("--network=bridge", net)

    def test_probe_reports_honestly_without_daemon(self):
        info = D.probe()
        self.assertIn("available", info)
        self.assertEqual(info["mechanism"], "docker")
        if not info["available"]:
            self.assertFalse(info["enforced"])
            self.assertTrue(info.get("reason"))


@unittest.skipUnless(INTEGRATION, "set OPENSPEC_DOCKER_TESTS=1 and start Docker")
class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not D.probe()["available"]:
            raise unittest.SkipTest("docker daemon not available")

    def test_test_runner_passes_in_isolated_container(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "tests").mkdir()
            (root / "tests/__init__.py").write_text("")
            (root / "tests/test_ok.py").write_text(
                "import unittest\nclass T(unittest.TestCase):\n"
                "    def test_ok(self): self.assertEqual(1, 1)\n")
            result = T.run("python3 -m unittest tests.test_ok -v", root,
                           timeout=300, sandbox_mode="docker")
            self.assertEqual(result["status"], "PASS", result.get("output"))
            self.assertTrue(result["isolation"]["enforced"])
            self.assertEqual(result["isolation"]["network"], "none")
            self.assertFalse(result["isolation"]["host_mounts"])

    def test_container_cannot_see_host_only_file_or_write_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Dockerfile").write_text(f"FROM {D.TEST_BASE}\nWORKDIR /w\nCOPY . /w\n")
            built = D.build_test_image(root)
            marker = f"/tmp/hostonly-{os.getpid()}"
            Path(marker).write_text("secret")
            try:
                argv = D.test_argv(built["image"], f"test ! -e {marker}")
                self.assertEqual(D.run(argv, timeout=120).returncode, 0)
                bad = D.test_argv(built["image"], "touch /rootfile")
                self.assertNotEqual(D.run(bad, timeout=120).returncode, 0)
            finally:
                Path(marker).unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
