#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""install-agent-runtime.sh --host sclaw 回归：SCNet 安装须摘除 disable-model-invocation。

为什么：SCNet 客户端把该标记理解为「对模型隐藏」——带标记的技能不会出现在
可用技能列表（对照组：liu-he-xuan-ji 无标记故可见）。Cursor/ZCode 语义不变：
仓库源必须保留标记（缺标记时安装脚本直接报错），仅安装副本摘除。
"""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "install-agent-runtime.sh"
PINNED = ("sdd", "workflow-conductor", "cross-capability-probe",
          "business-closed-loop-check")


class InstallerSclawTests(unittest.TestCase):
    def test_sclaw_mounts_pinned_and_strips_flag(self):
        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            proc = subprocess.run(
                ["bash", str(SCRIPT), "--host", "sclaw"],
                capture_output=True, text=True, timeout=300,
                env={**os.environ, "HOME": str(home)},
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            skills = home / ".sclaw" / "agent" / "skills"
            for slug in PINNED:
                f = skills / slug / "SKILL.md"
                self.assertTrue(f.is_file(), f"缺 pinned 技能：{slug}")
                text = f.read_text(encoding="utf-8")
                self.assertEqual(text.splitlines()[0], "---",
                                 f"{slug}：frontmatter 必须在首行")
                self.assertNotIn("disable-model-invocation", text,
                                 f"{slug}：安装副本须摘除标记（SCNet 对模型可见）")

    def test_source_keeps_flag_for_cursor_zcode(self):
        for slug in PINNED:
            src = REPO / "runtime-skills" / slug / "SKILL.md"
            if not src.is_file():
                src = REPO / ".opencode" / "skills" / slug / "SKILL.md"
            self.assertIn("disable-model-invocation: true",
                          src.read_text(encoding="utf-8"),
                          f"{slug}：仓库源必须保留标记（Cursor/ZCode 斜杠纪律）")


if __name__ == "__main__":
    unittest.main()
