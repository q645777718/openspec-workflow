#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""delta-parity 回归：操作头增量语法 + ship 归档自动合并（路线 b 方言共存）。

对应 plan.md D1–D10：
    D1 操作头识别      D2 Requirement 须带 Scenario/V-ID
    D3 skip_specs 豁免 D4 ship 合并 ADDED + INDEX 登记
    D5 ship 合并 MODIFIED                    D6 ship 合并 REMOVED
    D7 主 spec 缺失时建骨架                  D8 MODIFIED/REMOVED 目标缺失拒绝
    D9 幂等                                 D10 proposal 模板含 Capabilities 节
反向 N1：错拼操作头不静默（按全篇重写诊断）。
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import osw_new as NW  # noqa: E402
import verify as V  # noqa: E402
from wf import spec_merge as SM  # noqa: E402

MAIN_SPEC = """---
capability: demo
status: active
---
# 规约：demo

## Requirements

### R1 既有需求甲

正文甲。

### R2 既有需求乙

正文乙。

## Validation Matrix

| 验证项 ID | 方式 | 输入 | 预期 | 覆盖 | 分级 |
|-----------|------|------|------|------|------|
| `demo-R1-1` | 脚本 | x | y | R1 | fatal |
| `demo-R2-1` | 脚本 | x | y | R2 | fatal |

## Definition of Done

- 甲
"""

DELTA_FULL = """---
capability: demo
change: t1
---
## ADDED Requirements
### Requirement: 全新需求丙

新正文丙。

#### Scenario: 丙触发
- **WHEN** x
- **THEN** y

| `demo-R{}-1` | 脚本 | a | b | R{} | fatal |

## MODIFIED Requirements
### Requirement: 既有需求甲

新正文甲改。

| `demo-R1-2` | 脚本 | a | b | R1 | fatal |

## REMOVED Requirements
### Requirement: 既有需求乙
"""


class _Report:
    """verify.Report 的最小替身（只记录 specs 行）。"""

    def __init__(self):
        self.rows = []

    def add(self, name, status, lines):
        self.rows.append((name, status, list(lines)))


class DeltaMergeTests(unittest.TestCase):
    """合并器单元级（D1/D2/D4–D9 的核心语义）。"""

    def test_added_head_recognized(self):  # D1
        delta = SM.parse_delta(DELTA_FULL, "demo")
        self.assertTrue(delta.has_operations)
        ops = {r.operation for r in delta.requirements}
        self.assertEqual(ops, {"ADDED", "MODIFIED", "REMOVED"})

    def test_full_rewrite_not_operations(self):
        self.assertFalse(SM.parse_delta(MAIN_SPEC, "demo").has_operations)

    def test_head_without_requirement_rejected(self):
        with self.assertRaises(SM.MergeError):
            SM.parse_delta("## ADDED Requirements\n（空）\n", "demo")

    def test_ship_merges_added(self):  # D4 + D7 骨架内含落号
        new, stats = SM.merge(MAIN_SPEC, SM.parse_delta(DELTA_FULL, "demo"))
        self.assertIn("### R3 全新需求丙", new)
        self.assertIn("demo-R3-1", new)
        self.assertNotIn("R{}", new)
        self.assertEqual(stats["added"], 1)

    def test_ship_merges_modified(self):  # D5：保留 R 号 + V-ID 替换
        new, stats = SM.merge(MAIN_SPEC, SM.parse_delta(DELTA_FULL, "demo"))
        self.assertIn("新正文甲改", new)
        self.assertIn("### R1 既有需求甲", new)
        self.assertIn("demo-R1-2", new)
        self.assertEqual(stats["modified"], 1)

    def test_ship_merges_removed(self):  # D6：R 段与矩阵行一并删除
        new, stats = SM.merge(MAIN_SPEC, SM.parse_delta(DELTA_FULL, "demo"))
        self.assertNotIn("### R2 既有需求乙", new)
        self.assertNotIn("demo-R2-1", new)
        self.assertEqual(stats["removed"], 1)

    def test_ship_creates_capability_skeleton(self):  # D7
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            chg = tmp / "changes" / "c1"
            (chg / "specs" / "fresh").mkdir(parents=True)
            (chg / "specs" / "fresh" / "spec.md").write_text(
                "---\ncapability: fresh\n---\n## ADDED Requirements\n"
                "### Requirement: 首条\n正文。\n"
                "| `fresh-R{}-1` | s | i | e | R{} | fatal |\n", encoding="utf-8")
            rep = SM.merge_change_specs(chg, tmp / "specs")
            target = tmp / "specs" / "fresh" / "spec.md"
            self.assertTrue(target.is_file())
            self.assertIn("fresh-R1-1", target.read_text(encoding="utf-8"))
            self.assertFalse(rep["fresh"].get("skipped_full_rewrite"))

    def test_skeleton_satisfies_anchor_contract(self):
        """发布后回归：骨架须含恰好多 1 次 Validation Matrix / Definition of Done。"""
        import re as _re
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            chg = tmp / "changes" / "c1"
            (chg / "specs" / "fresh").mkdir(parents=True)
            (chg / "specs" / "fresh" / "spec.md").write_text(
                "---\ncapability: fresh\n---\n## ADDED Requirements\n"
                "### Requirement: 首条\n正文。\n"
                "| `fresh-R{}-1` | s | i | e | R{} | fatal |\n", encoding="utf-8")
            SM.merge_change_specs(chg, tmp / "specs")
            text = (tmp / "specs" / "fresh" / "spec.md").read_text(encoding="utf-8")
            self.assertEqual(
                len(_re.findall(r"^## Definition of Done$", text, _re.M)), 1)
            self.assertEqual(
                len(_re.findall(r"^## Validation Matrix$", text, _re.M)), 1)
            self.assertIn("- [ ] 首条", text)

    def test_ship_rejects_missing_requirement(self):  # D8 fail closed
        with self.assertRaises(SM.MergeError):
            SM.merge(MAIN_SPEC, SM.parse_delta(
                "## MODIFIED Requirements\n### Requirement: 不存在的标题\n", "demo"))
        with self.assertRaises(SM.MergeError):
            SM.merge(MAIN_SPEC, SM.parse_delta(
                "## REMOVED Requirements\n### Requirement: 不存在的标题\n", "demo"))
        # 主 spec 文件不存在 + MODIFIED ⇒ 目录级也拒绝
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            chg = tmp / "changes" / "c1"
            (chg / "specs" / "demo").mkdir(parents=True)
            (chg / "specs" / "demo" / "spec.md").write_text(
                "## MODIFIED Requirements\n### Requirement: 甲\n", encoding="utf-8")
            with self.assertRaises(SM.MergeError):
                SM.merge_change_specs(chg, tmp / "specs")

    def test_merge_idempotent(self):  # D9：重复 ADDED 同标题同正文 ⇒ 跳过
        d = SM.parse_delta(DELTA_FULL.split("## MODIFIED")[0], "demo")
        once, s1 = SM.merge(MAIN_SPEC, d)
        twice, s2 = SM.merge(once, d)
        self.assertEqual(s1["added"], 1)
        self.assertEqual(s2["skipped_idempotent"], 1)
        self.assertEqual(s2["added"], 0)
        self.assertEqual(once, twice)

    def test_added_conflict_rejected(self):
        with self.assertRaises(SM.MergeError):
            SM.merge(MAIN_SPEC, SM.parse_delta(
                "## ADDED Requirements\n### Requirement: 既有需求甲\n不同正文\n"
                "| `demo-R{}-9` | s | i | e | R{} | fatal |\n", "demo"))

    def test_added_without_matrix_row_rejected(self):
        with self.assertRaises(SM.MergeError):
            SM.merge(MAIN_SPEC, SM.parse_delta(
                "## ADDED Requirements\n### Requirement: 无矩阵行\n正文。\n", "demo"))

    def test_index_registration_idempotent(self):  # D9（INDEX 行）
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            idx = tmp / "INDEX.md"
            idx.write_text(
                "| change | 归档路径 | 同步时间 | 新增 | 更新 | 标注 | 冲突 | 结果 |\n",
                encoding="utf-8")
            rep = {"demo": {"added": 1, "modified": 1, "removed": 0, "target": "x"}}
            self.assertTrue(SM.register_index(tmp, "c1", rep))
            self.assertTrue(SM.register_index(tmp, "c1", rep))
            self.assertEqual(idx.read_text(encoding="utf-8").count("| `c1` |"), 1)

    def test_atomic_write_no_partial(self):  # N2：tmp + os.replace
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            chg = tmp / "changes" / "c1"
            (chg / "specs" / "demo").mkdir(parents=True)
            (chg / "specs" / "demo" / "spec.md").write_text(
                "## ADDED Requirements\n### Requirement: 新\n正文。\n"
                "| `demo-R{}-1` | s | i | e | R{} | fatal |\n", encoding="utf-8")
            (tmp / "specs" / "demo").mkdir(parents=True)
            target = tmp / "specs" / "demo" / "spec.md"
            target.write_text(MAIN_SPEC, encoding="utf-8")
            SM.merge_change_specs(chg, tmp / "specs")
            self.assertFalse(list(tmp.rglob("*.tmp")), "原子写不得留下 tmp")


class DeltaVerifyTests(unittest.TestCase):
    """校验器分支（D1/D2/D3/N1）。"""

    def _check(self, files, skip_decl=None):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "openspec" / "changes" / "c1" / "specs" / "demo").mkdir(parents=True)
            (root / "openspec" / "specs" / "demo").mkdir(parents=True)
            (root / "openspec" / "specs" / "demo" / "spec.md").write_text(
                MAIN_SPEC, encoding="utf-8")
            for name, text in files.items():
                p = root / "openspec" / "changes" / "c1" / "specs" / "demo" / name
                p.write_text(text, encoding="utf-8")
            if skip_decl is not None:
                (root / "openspec" / "changes" / "c1" / ".openspec.yaml").write_text(
                    skip_decl, encoding="utf-8")
            rep = _Report()
            V.check_specs(str(root), {}, rep)
            return rep.rows[0]

    def test_verify_decision_shape(self):  # D1：操作头增量被识别且全绿
        name, status, lines = self._check({"spec.md": DELTA_FULL})
        self.assertEqual(name, "specs")
        self.assertEqual(status, V.PASS)
        self.assertTrue(any("操作头增量" in ln for ln in lines))

    def test_requirement_needs_scenario_or_vid(self):  # D2
        bare = ("## ADDED Requirements\n### Requirement: 裸需求\n正文而已。\n")
        _, status, lines = self._check({"spec.md": bare})
        self.assertEqual(status, V.FAIL)
        self.assertTrue(any("裸需求" in ln for ln in lines))
        # 有 Scenario 无矩阵行 ⇒ 通过（等价规则：≥1 Scenario 即可）
        ok = ("## ADDED Requirements\n### Requirement: 带场景\n正文。\n"
              "#### Scenario: s\n- **WHEN** a\n- **THEN** b\n")
        _, status, _ = self._check({"spec.md": ok})
        self.assertEqual(status, V.PASS)

    def test_skip_specs_exempt(self):  # D3
        _, status, lines = self._check(
            {"spec.md": bare_delta()}, skip_decl="name: c1\nskip_specs: true\n")
        self.assertEqual(status, V.PASS)
        self.assertTrue(any("skip_specs 豁免" in ln for ln in lines))
        # false 不豁免
        _, status, _ = self._check(
            {"spec.md": bare_delta()}, skip_decl="name: c1\nskip_specs: false\n")
        self.assertEqual(status, V.FAIL)

    def test_bad_head_not_silent(self):  # N1
        bad = DELTA_FULL.replace("## ADDED Requirements", "## Added Requirements")
        _, status, lines = self._check({"spec.md": bad})
        self.assertEqual(status, V.FAIL)
        self.assertTrue(any("大小写非法" in ln for ln in lines))


def bare_delta():
    return "## ADDED Requirements\n### Requirement: 裸需求\n正文而已。\n"


class ScaffoldAndTemplateTests(unittest.TestCase):
    """D10：proposal 模板 Capabilities 节 + osw new 写 skip_specs。"""

    def test_proposal_capabilities_section(self):
        text = (REPO_ROOT / "templates" / "proposal.md").read_text(encoding="utf-8")
        self.assertIn("## 2′. Capabilities", text)
        self.assertIn("### New Capabilities", text)
        self.assertIn("### Modified Capabilities", text)
        self.assertIn("skip_specs", text)
        self.assertIn("## 2. Proposed Solution", text)

    def test_spec_delta_template_exists(self):
        text = (REPO_ROOT / "templates" / "spec-delta.md").read_text(encoding="utf-8")
        for head in ("## ADDED Requirements", "## MODIFIED Requirements",
                     "## REMOVED Requirements", "### Requirement:", "#### Scenario:"):
            self.assertIn(head, text)

    def test_osw_new_writes_skip_specs(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            result = NW.create(tmp, "nc1", "标题")
            decl = tmp / "openspec" / "changes" / "nc1" / ".openspec.yaml"
            self.assertTrue(decl.is_file())
            self.assertIn("skip_specs: false", decl.read_text(encoding="utf-8"))
            self.assertEqual(Path(result["change"]).resolve(), decl.parent.resolve())


if __name__ == "__main__":
    unittest.main()
