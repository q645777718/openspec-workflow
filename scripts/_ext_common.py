#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""扩展层共用小工具（仅标准库）。

不引入第二套状态机语义：这里只做解析、哈希、通配匹配与报告输出。
"""

from __future__ import annotations

import hashlib
import json
import os
import re

PASS, FAIL, SKIP, NOT_EVALUATED = "PASS", "FAIL", "SKIP", "NOT EVALUATED"


def read_text(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def norm_text(raw: bytes) -> str:
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    text = raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    lines = [ln.rstrip(" \t") for ln in text.split("\n")]
    text = "\n".join(lines).rstrip("\n")
    return text + "\n" if text else ""


def file_sha256(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(norm_text(fh.read()).encode("utf-8")).hexdigest()


HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")


def headings(text: str):
    """[(line_index, level, title)]，跳过代码围栏内的行。"""
    out = []
    in_fence = False
    for i, line in enumerate(text.split("\n")):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING_RE.match(line)
        if m:
            out.append((i, len(m.group(1)), m.group(2).strip()))
    return out


def extract_section(text: str, heading_prefix: str):
    """按标题前缀（startswith）截取一节，含其子标题；找不到或歧义 => (None, 原因)。"""
    hs = headings(text)
    matches = [(i, lvl, title) for i, lvl, title in hs
               if title == heading_prefix or title.startswith(heading_prefix)]
    if not matches:
        return None, f"未找到标题：{heading_prefix!r}"
    if len(matches) > 1:
        exact = [m for m in matches if m[2] == heading_prefix]
        if len(exact) != 1:
            return None, f"标题有歧义（{len(matches)} 处）：{heading_prefix!r}"
        matches = exact
    start, level, _ = matches[0]
    lines = text.split("\n")
    end = len(lines)
    for i, lvl, _title in hs:
        if i > start and lvl <= level:
            end = i
            break
    return "\n".join(lines[start:end]).strip("\n") + "\n", None


def section_after(text: str, heading_prefix: str):
    body, _err = extract_section(text, heading_prefix)
    return body


def parse_table(body: str):
    """解析第一个 markdown 表格；返回 (headers, rows)，行内 `|` 分隔、去首尾空白。"""
    lines = [ln for ln in (body or "").split("\n") if ln.strip().startswith("|")]
    if len(lines) < 2:
        return [], []
    def cells(line):
        return [c.strip() for c in line.strip().strip("|").split("|")]
    headers = cells(lines[0])
    rows = []
    for line in lines[1:]:
        row = cells(line)
        if not row or all(set(c) <= {"-", ":"} for c in row if c):
            continue
        rows.append(row)
    return headers, rows


def table_first(body: str):
    headers, rows = parse_table(body)
    if not headers:
        return [], []
    return headers, [dict(zip(headers, r)) for r in rows]


def bullet_kv(body: str):
    """解析 `- key: value`（允许反引号包裹值）。"""
    out = {}
    for line in (body or "").split("\n"):
        m = re.match(r"^\s*[-*]\s*([^:：]+)[:：]\s*(.+?)\s*$", line)
        if not m:
            continue
        key = m.group(1).strip().strip("`")
        val = m.group(2).strip().strip("`").strip()
        out[key] = val
    return out


def glob_to_regex(pattern: str):
    """相对路径通配：`**` 跨目录，`*` 不跨 `/`，`?` 单字符。"""
    p = pattern.strip()
    out = []
    i = 0
    while i < len(p):
        ch = p[i]
        if ch == "*":
            if i + 1 < len(p) and p[i + 1] == "*":
                out.append(".*")
                i += 2
                if i < len(p) and p[i] == "/":
                    out.append("/?")
                    i += 1
                continue
            out.append("[^/]*")
        elif ch == "?":
            out.append("[^/]")
        else:
            out.append(re.escape(ch))
        i += 1
    return re.compile("^" + "".join(out) + "$")


def path_matches(pattern: str, path: str) -> bool:
    return bool(glob_to_regex(pattern).match(path.replace(os.sep, "/")))


def is_placeholder(value: str, extra_placeholders=()) -> bool:
    if value is None:
        return True
    v = value.strip().strip("`").strip()
    placeholders = {"", "—", "-", "n/a", "N/A", "todo", "TODO", "待补", "无", "none", "None"}
    placeholders.update(extra_placeholders)
    return v in placeholders


def na_reason(text: str, min_len: int = 8):
    """若文件是合法 N/A 声明，返回理由；否则 None。"""
    stripped = text.strip()
    m = re.match(r"^>\s*N/A\s*[:：]\s*(.+)$", stripped, re.M)
    if not m:
        m = re.match(r"^N/A\s*[:：]\s*(.+)$", stripped, re.M)
    if not m:
        return None
    reason = m.group(1).strip()
    if len(reason) < min_len or is_placeholder(reason):
        return None
    return reason


def load_json(path: str):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def dump_json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2)


# 状态优先级（单调升级，不允许降级）：
# FAIL > NOT EVALUATED > SKIP > PASS。
# 理由：已判定的"未评估"不能被后续"不适用"覆盖；真实失败也不能被未评估/跳过隐藏。
_STATUS_RANK = {PASS: 0, SKIP: 1, NOT_EVALUATED: 2, FAIL: 3}


class Result:
    def __init__(self, name: str):
        self.name = name
        self.status = PASS
        self.lines = []
        self.details = {}

    def _raise_to(self, status: str):
        if _STATUS_RANK[status] > _STATUS_RANK[self.status]:
            self.status = status

    def add(self, ok: bool, message: str):
        if ok:
            self.lines.append(f"  ✓ {message}")
        else:
            self.lines.append(f"  ✗ {message}")
            self._raise_to(FAIL)

    def note(self, message: str):
        self.lines.append(f"  · {message}")

    def skip(self, message: str):
        self._raise_to(SKIP)
        self.lines.append(f"  ⏭ {message}")

    def ne(self, message: str):
        self._raise_to(NOT_EVALUATED)
        self.lines.append(f"  ◻ {message}")

    def print(self):
        print(f"{self.status}: {self.name}")
        for line in self.lines:
            print(line)

    def exit_code(self):
        return 0 if self.status == PASS else 1
