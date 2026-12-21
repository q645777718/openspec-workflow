#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""内置机械评审器 —— 默认冷评审方（可判红，不做语义评分）。

为什么需要它
------------
``osw verify`` 的 ``review`` 项以前在没接 ``--reviewer-cmd`` 时恒为 ``not_evaluated``，
于是默认流程永远到不了 ``verdict=pass``、``osw ship`` 不可达。要求用户先接一个外部
评审命令才能发布，对「刚 clone 下来试一下」的人是硬门槛。

但它**不是**放行器：这里只做**可机判**的缺陷检查，任一条命中就 ``return``。
语义质量（设计是否合理、覆盖是否充分）仍需模型评审或人工抽查，本模块不假装能判。

检查项（都基于 diff 的**新增行**，证据可定位到 ``path:line``）
--------------------------------------------------------------
1. ``conflict-marker``：残留合并冲突标记（``<<<<<<<`` / ``>>>>>>>`` / 独占 ``=======``）
2. ``debug-leftover``：``pdb.set_trace(`` / ``breakpoint()`` / ``import pdb``
3. ``secret``：私钥块、AWS Access Key、``sk-`` 形态密钥
4. ``test-removal``：删除了测试文件却没有任何新增测试
5. ``binary-blob``：diff 里出现 ``GIT binary patch``（无法机械审阅的二进制）

非阻断项（写进 notes，不影响 verdict）：新增 ``TODO`` / ``FIXME`` / ``XXX`` 标记。

两种用法
--------
- 被 ``osw verify`` / ``osw review check`` **内部调用**（``review_packet``）：默认路径；
- 作为独立命令：``--reviewer-cmd "python3 scripts/osw_review_mech.py"``（同一份 JSON 契约）。
"""

from __future__ import annotations

import json
import re
import sys

CONFLICT_HEAD = re.compile(r"^(<{7}|>{7})(\s|$)")
CONFLICT_MID = re.compile(r"^={7}$")
DEBUG = re.compile(r"(pdb\.set_trace\s*\(|(^|\W)breakpoint\s*\(\s*\)|^\s*import\s+pdb\b)")
PRIVATE_KEY = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")
AWS_KEY = re.compile(r"\bAKIA[0-9A-Z]{16}\b")
SK_KEY = re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")
UNFINISHED = re.compile(r"\b(TODO|FIXME|XXX)\b")
TEST_PATH = re.compile(r"(^|/)(tests?|__tests__)/|(^|/)test_[^/]*\.py$|_test\.(py|go|rs)$")

MAX_HITS_PER_KIND = 5


def _iter_added(diff_text: str):
    """产出 (path, lineno, text)：只取新增行，并跟踪当前文件与目标侧行号。"""
    path = ""
    lineno = 0
    for raw in diff_text.splitlines():
        if raw.startswith("+++ b/"):
            path = raw[6:].strip()
            continue
        if raw.startswith("@@"):
            m = re.search(r"\+(\d+)", raw)
            lineno = int(m.group(1)) if m else 0
            continue
        if raw.startswith("+"):
            yield path, lineno, raw[1:]
            lineno += 1
        elif raw.startswith("-"):
            continue
        else:
            lineno += 1


def _iter_removed(diff_text: str):
    path = ""
    for raw in diff_text.splitlines():
        if raw.startswith("+++ b/"):
            path = raw[6:].strip()
        elif raw.startswith("--- a/") and not path:
            path = raw[6:].strip()
        elif raw.startswith("-") and not raw.startswith("---"):
            yield path, raw[1:]


def review_packet(packet: dict) -> dict:
    """按 JSON 契约评审一个 packet，返回 {verdict, blocking, notes}。"""
    diff = packet.get("diff") or ""
    blocking: list[dict] = []
    notes: list[str] = []
    seen: dict[str, int] = {}

    def add(kind: str, why: str, path: str, line: int) -> None:
        if seen.get(kind, 0) >= MAX_HITS_PER_KIND:
            return
        seen[kind] = seen.get(kind, 0) + 1
        blocking.append({
            "id": f"{kind}-{seen[kind]}",
            "why": why,
            "evidence": f"{path or '(unknown)'}:{line or 1}",
        })

    if not diff.strip():
        notes.append("diff 为空：没有可评审的改动（这不代表通过，请确认确实有代码改动）")

    if "GIT binary patch" in diff:
        first = next((p for p in (packet.get("paths") or [])), "")
        blocking.append({"id": "binary-blob-1", "why": "diff 含二进制补丁，机械评审无法核对内容",
                         "evidence": f"{first or '(binary)'}:1"})

    added_tests = 0
    removed_tests = 0
    for path, line, text in _iter_added(diff):
        if TEST_PATH.search(path):
            added_tests += 1
        if CONFLICT_HEAD.match(text) or CONFLICT_MID.match(text):
            add("conflict-marker", "残留合并冲突标记", path, line)
        if DEBUG.search(text):
            add("debug-leftover", "提交里残留调试断点", path, line)
        if PRIVATE_KEY.search(text) or AWS_KEY.search(text) or SK_KEY.search(text):
            add("secret", "疑似密钥/私钥被提交", path, line)
        if UNFINISHED.search(text):
            notes.append(f"{path}:{line} 新增未完成标记：{text.strip()[:80]}")

    for path, text in _iter_removed(diff):
        if TEST_PATH.search(path) and CONFLICT_HEAD.match(text) is None:
            removed_tests += 1

    if removed_tests and not added_tests:
        first = next((p for p, _ in _iter_removed(diff) if TEST_PATH.search(p)), "")
        blocking.append({"id": "test-removal-1",
                         "why": f"删除了测试内容（{removed_tests} 行）但未新增任何测试",
                         "evidence": f"{first or '(tests)'}:1"})

    if blocking:
        notes.append("机械评审只覆盖可机判项；语义质量仍需模型评审或人工抽查")
        return {"verdict": "return", "blocking": blocking, "notes": notes}

    notes.append("机械评审通过：未发现冲突标记/调试残留/密钥/测试净删除")
    notes.append("未覆盖：设计合理性、覆盖充分性、命名与可读性 —— 需模型评审或人工抽查")
    return {"verdict": "pass", "blocking": [], "notes": notes}


def main(argv: list[str] | None = None) -> int:
    raw = sys.stdin.read()
    try:
        packet = json.loads(raw or "{}")
    except json.JSONDecodeError as exc:
        print(json.dumps({"verdict": "return",
                          "blocking": [{"id": "packet-invalid", "why": f"packet 不是合法 JSON：{exc}",
                                        "evidence": "(packet):1"}],
                          "notes": []}, ensure_ascii=False))
        return 0
    print(json.dumps(review_packet(packet), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
