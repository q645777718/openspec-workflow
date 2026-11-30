"""The real Phase-0 entry must auto-generate a project profile."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import flow_gate as FG  # noqa: E402


class EntryTest(unittest.TestCase):
    def test_start_note_generates_profile(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            import subprocess
            subprocess.run(["git", "-C", str(tmp), "init", "-q"], check=False)
            (tmp / "pom.xml").write_text("<project/>", encoding="utf-8")
            (tmp / "src/main/java").mkdir(parents=True)
            (tmp / "src/main/java/App.java").write_text(
                "public class App { public static void main(String[] a) {} }", encoding="utf-8")
            change = tmp / "openspec/changes/probe"
            change.mkdir(parents=True)
            res = FG.build_res("probe")
            FG._project_cognition_note(str(change), res)
            self.assertTrue((tmp / ".openspec/project-profile.json").is_file())
            self.assertTrue((tmp / ".openspec/architecture-profile.json").is_file())
            FG._refresh_project_knowledge(tmp)
            self.assertTrue((tmp / ".openspec/code-assets.json").is_file())
        finally:
            import shutil
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
