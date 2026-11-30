"""Project profile cache: repeated runs must not rescan a fresh tree."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import targetctl as TC  # noqa: E402


class CacheTest(unittest.TestCase):
    def test_second_run_is_cached(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / "pom.xml").write_text("<project/>", encoding="utf-8")
            (tmp / "src/main/java").mkdir(parents=True)
            (tmp / "src/main/java/A.java").write_text("class A { void f() {} }", encoding="utf-8")
            first = TC._profile_target(str(tmp))
            self.assertFalse(first.get("cached", False))
            second = TC._profile_target(str(tmp))
            self.assertTrue(second.get("cached", False))
            (tmp / "src/main/java/B.java").write_text("class B {}", encoding="utf-8")
            third = TC._profile_target(str(tmp))
            self.assertFalse(third.get("cached", False))
        finally:
            import shutil
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
