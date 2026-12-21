"""Spec 增量合并器：把 change 规约的操作头增量翻译进主 spec（路线 b）。

上游（Fission-AI/OpenSpec）语义：
    change 内 specs/<cap>/spec.md 用操作头声明差异：
        ## ADDED Requirements / ## MODIFIED Requirements / ## REMOVED Requirements
        ### Requirement: <标题>
            #### Scenario: <名>  (WHEN/THEN)
    openspec archive 把增量合并回主 spec。

本仓库方言（路线 b，保持不动）：
    主 spec = `### R<n> <标题>` 段 + `## Validation Matrix`（V-ID 逐条覆盖）。

翻译规则（delta-parity/design.md「关键设计」）：
    ADDED    → Requirements 节末尾追加 R<max+1> 段（Scenario 降级为要点行）；
               正文内的矩阵行（`-R{}-` 占位）落号后并入主 Validation Matrix
    MODIFIED → 按标题定位 R 段整段替换（保留原 R 号），正文矩阵行按 V-ID 合并
    REMOVED  → 按标题定位并删除 R 段 + 该 R 号的全部矩阵行

V-ID 行写法：Requirement 正文里直接放主 spec 同格式表格行，R 号用 `-R{}-`
占位（ADDED）/ 真实 R 号（MODIFIED）。合并器按所在 Requirement 落号或替换。

fail closed：MODIFIED/REMOVED 目标不存在、ADDED 同名已存在 ⇒ MergeError，ship 拒绝。
幂等：ADDED 同名且正文归一化后相同 ⇒ 跳过（skipped_idempotent）。
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path

OPERATION_HEADS = ("ADDED", "MODIFIED", "REMOVED")
_HEAD_RE = re.compile(r"^## (ADDED|MODIFIED|REMOVED) Requirements\s*$", re.M)
_REQ_RE = re.compile(r"^### Requirement:\s*(.+?)\s*$", re.M)
_SCENARIO_RE = re.compile(r"^#### Scenario:\s*(.+?)\s*$", re.M)
_LOCAL_REQ_RE = re.compile(r"^### (R\d+)\s+(.+?)\s*$", re.M)
_FRONTMATTER_RE = re.compile(r"^---\n.*?\n---\n", re.S)
_TABLE_ROW_RE = re.compile(r"^\s*\|(.+)\|\s*$")
_PLACEHOLDER = "-R{}-"


class MergeError(Exception):
    """合并被拒绝（fail closed）：目标缺失、冲突无法自动解决。"""


@dataclass
class RequirementDelta:
    operation: str                # ADDED / MODIFIED / REMOVED
    title: str
    body: str                     # Requirement 正文（含 Scenario 与 V-ID 表行）
    scenarios: list[str] = field(default_factory=list)
    matrix_rows: list[str] = field(default_factory=list)  # 原始 |…| 行（含 -R{}-）


@dataclass
class SpecDelta:
    capability: str
    requirements: list[RequirementDelta] = field(default_factory=list)

    @property
    def has_operations(self) -> bool:
        return bool(self.requirements)


def _norm(title: str) -> str:
    return re.sub(r"\s+", " ", title).strip().lower()


def parse_delta(text: str, capability: str) -> SpecDelta:
    """解析增量文本。只认三种严格操作头；其他 ## 头不视作增量（N1）。"""
    delta = SpecDelta(capability=capability)
    heads = list(_HEAD_RE.finditer(text))
    if not heads:
        return delta  # 全篇重写型：调用方自行诊断
    for i, head in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        chunk = text[head.end():end]
        reqs = list(_REQ_RE.finditer(chunk))
        if not reqs:
            raise MergeError(
                f"操作头 ## {head.group(1)} Requirements 下没有任何 "
                f"### Requirement: 条目（capability={capability}）")
        for j, req in enumerate(reqs):
            r_end = reqs[j + 1].start() if j + 1 < len(reqs) else len(chunk)
            body = chunk[req.end():r_end].strip()
            rows = [ln.strip() for ln in body.splitlines()
                    if _TABLE_ROW_RE.match(ln)]
            delta.requirements.append(RequirementDelta(
                operation=head.group(1), title=req.group(1), body=body,
                scenarios=[m.group(1) for m in _SCENARIO_RE.finditer(body)],
                matrix_rows=rows))
    return delta


def _split_frontmatter(text: str) -> tuple[str, str]:
    m = _FRONTMATTER_RE.match(text)
    return (text[:m.end()], text[m.end():]) if m else ("", text)


def _sections(body: str) -> dict[str, tuple[int, int]]:
    """顶层 ## 节 → (start 含头, end)。"""
    heads = list(re.finditer(r"^## .+$", body, re.M))
    out: dict[str, tuple[int, int]] = {}
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(body)
        out[h.group(0)[3:].strip()] = (h.start(), end)
    return out


def _local_reqs(body: str) -> list[tuple[str, str, int, int]]:
    """主 spec 的 (R 号, 标题, start, end) 列表（按 R 段切）。"""
    heads = list(_LOCAL_REQ_RE.finditer(body))
    out = []
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else _next_top_section(body, h.end())
        out.append((h.group(1), h.group(2), h.start(), end))
    return out


def _next_top_section(body: str, pos: int) -> int:
    m = re.search(r"^## ", body[pos:], re.M)
    return pos + m.start() if m else len(body)


def _render_scenarios(req: RequirementDelta) -> str:
    """上游 Scenario 块 → 本地方言要点行（场景名清单；WHEN/THEN 留在正文原文）。"""
    if not req.scenarios:
        return ""
    lines = ["", "场景（源自增量 Scenario，方言归一）："]
    lines += [f"- {s}" for s in req.scenarios]
    return "\n" + "\n".join(lines) + "\n"


def _body_prose(body: str) -> str:
    """正文去掉矩阵表行（矩阵行只住 Validation Matrix 节，不入 R 段）。"""
    return "\n".join(ln for ln in body.splitlines()
                     if not _TABLE_ROW_RE.match(ln)).strip()


def _cells(row: str) -> list[str]:
    return [c.strip() for c in row.strip().strip("|").split("|")]


def _vid_of(row: str) -> str:
    cells = _cells(row)
    return cells[0].strip("`") if cells else ""


def _matrix_section(body: str) -> tuple[str, int, int] | None:
    secs = _sections(body)
    key = next((k for k in secs if k.startswith("Validation Matrix")), None)
    if key is None:
        return None
    return key, *secs[key]


def _upsert_matrix_rows(body: str, rows: list[str], old_vids: set[str] | None = None) -> str:
    """把行并入 Validation Matrix：V-ID 相同则替换，其余追加。"""
    if not rows:
        return body
    sec = _matrix_section(body)
    if sec is None:
        table = ["", "## Validation Matrix", "",
                 "| 验证项 ID | 验证方式 | 输入 | 预期 | 覆盖 | 分级 |"]
        table += rows
        return body.rstrip("\n") + "\n" + "\n".join(table) + "\n"
    _, start, end = sec
    section = body[start:end]
    kept = [ln for ln in section.splitlines()
            if not (_TABLE_ROW_RE.match(ln)
                    and (old_vids is None and False or _vid_of(ln) in (old_vids or set())))]
    lines = kept
    # 去掉尾部空行后接新行
    while lines and not lines[-1].strip():
        lines.pop()
    lines += list(rows)
    return body[:start] + "\n".join(lines) + "\n\n" + body[end:].lstrip("\n")


def _drop_matrix_rows(body: str, r_num: str) -> str:
    sec = _matrix_section(body)
    if sec is None:
        return body
    _, start, end = sec
    section = body[start:end]
    kept = [ln for ln in section.splitlines()
            if not (_TABLE_ROW_RE.match(ln) and f"-{r_num}-" in _vid_of(ln))]
    return body[:start] + "\n".join(kept) + "\n\n" + body[end:].lstrip("\n")


def _materialize_rows(req: RequirementDelta, r_num: str | None) -> list[str]:
    """R{} 占位落号：先替换带连字符的 V-ID（`demo-R{}-1`），再替换裸 `R{}`（覆盖列）。"""
    if not r_num:
        return list(req.matrix_rows)
    out = []
    for row in req.matrix_rows:
        row = row.replace(_PLACEHOLDER, f"-{r_num}-").replace("R{}", r_num)
        out.append(row)
    return out


def _merge_added(body: str, req: RequirementDelta) -> str:
    match = next(((rn, t, s, e) for rn, t, s, e in _local_reqs(body)
                  if _norm(t) == _norm(req.title)), None)
    if match:
        rn, _, s, e = match
        seg = body[s:e]
        seg = re.sub(r"^### R\d+\s+.*?\n", "", seg, count=1)  # 剥标题行再比正文
        seg = re.sub(r"场景（源自增量 Scenario，方言归一）：[\s\S]*$", "", seg)
        if _norm(_body_prose(seg)) == _norm(_body_prose(req.body)):
            return body  # 幂等：同标题同正文 ⇒ 已应用
        raise MergeError(
            f"ADDED 但主 spec 已存在同名且内容不同的 Requirement：{req.title!r}"
            "（如为修改请用 ## MODIFIED Requirements）")
    nums = [int(rn[1:]) for rn, _, _, _ in _local_reqs(body)]
    nxt = f"R{(max(nums) + 1) if nums else 1}"
    entry = (f"### {nxt} {req.title}\n\n{_body_prose(req.body)}"
             f"{_render_scenarios(req)}\n")
    secs = _sections(body)
    if "Requirements" in secs:
        s, e = secs["Requirements"]
        body = body[:e].rstrip("\n") + "\n\n" + entry.rstrip("\n") + "\n\n" + body[e:]
    else:
        body = body.rstrip("\n") + "\n\n## Requirements\n\n" + entry.rstrip("\n") + "\n"
    rows = _materialize_rows(req, nxt)
    if not rows:
        raise MergeError(
            f"ADDED 缺 V-ID 矩阵行（正文须含 `-R{{}}-` 占位表格行，"
            f"否则合并后主 spec R↔V 覆盖变红）：{req.title!r}")
    return _upsert_matrix_rows(body, rows)


def _merge_modified(body: str, req: RequirementDelta) -> str:
    for rn, title, start, end in _local_reqs(body):
        if _norm(title) == _norm(req.title):
            old_vids = {_vid_of(ln) for ln in body[start:end].splitlines()
                        if _TABLE_ROW_RE.match(ln)}
            entry = (f"### {rn} {req.title}\n\n{_body_prose(req.body)}"
                     f"{_render_scenarios(req)}\n")
            body = body[:start] + entry.rstrip("\n") + "\n\n" + body[end:].lstrip("\n")
            rows = _materialize_rows(req, rn)
            return _upsert_matrix_rows(body, rows, old_vids)
    raise MergeError(
        f"MODIFIED 目标不存在于主 spec：{req.title!r}"
        "（如为新增请用 ## ADDED Requirements）")


def _merge_removed(body: str, req: RequirementDelta) -> str:
    for rn, title, start, end in _local_reqs(body):
        if _norm(title) == _norm(req.title):
            body = body[:start].rstrip("\n") + "\n\n" + body[end:].lstrip("\n")
            return _drop_matrix_rows(body, rn)
    raise MergeError(
        f"REMOVED 目标不存在于主 spec：{req.title!r}（可能已删除）")


_OPERATIONS = {"ADDED": _merge_added, "MODIFIED": _merge_modified,
               "REMOVED": _merge_removed}


def merge(main_text: str, delta: SpecDelta) -> tuple[str, dict]:
    """把增量翻译进主 spec 文本。返回 (新文本, 统计)。"""
    fm, body = _split_frontmatter(main_text)
    stats = {"added": 0, "modified": 0, "removed": 0, "skipped_idempotent": 0}
    for op in OPERATION_HEADS:
        for req in (r for r in delta.requirements if r.operation == op):
            before = body
            body = _OPERATIONS[op](body, req)
            if body == before:
                stats["skipped_idempotent"] += 1
            else:
                stats[op.lower()] += 1
    return fm + body, stats


def merge_change_specs(change_dir: Path, specs_root: Path) -> dict:
    """ship 阶段入口：扫描 change 的 specs/*/spec.md，逐能力合并。

    返回 {capability: stats + target + skipped_full_rewrite}；
    无操作头的能力记为 skipped_full_rewrite（不自动合并，design 第 3 步）。
    MergeError 直接抛出（ship 拒绝发布，MANIFEST 不落盘）。
    """
    change_dir, specs_root = Path(change_dir), Path(specs_root)
    report: dict = {}
    specs_dir = change_dir / "specs"
    if not specs_dir.is_dir():
        return report
    for cap_dir in sorted(p for p in specs_dir.iterdir() if p.is_dir()):
        delta_path = cap_dir / "spec.md"
        if not delta_path.is_file():
            continue
        text = delta_path.read_text(encoding="utf-8")
        m = re.search(r"^capability:\s*(\S+)\s*$", text, re.M)
        cap = m.group(1) if m else cap_dir.name
        delta = parse_delta(text, cap)
        if not delta.has_operations:
            report[cap] = {"skipped_full_rewrite": True, "target": ""}
            continue
        target = specs_root / cap / "spec.md"
        if target.is_file():
            main_text = target.read_text(encoding="utf-8")
        else:
            if any(r.operation != "ADDED" for r in delta.requirements):
                raise MergeError(
                    f"capability {cap!r} 主 spec 不存在，但增量含 "
                    "MODIFIED/REMOVED（fail closed）")
            # 骨架须满足主 spec 锚定契约（verify.py specs：MATRIX/DoD 各恰好 1 次）：
            # 由 ADDED 内容生成 DoD 勾选项，否则合并产物会立刻变红（发布后回归发现）。
            dod_items = "\n".join(
                f"- [ ] {r.title}（`{cap}-R{n + 1}-*` 通过）。"
                for n, r in enumerate((x for x in delta.requirements
                                       if x.operation == "ADDED")))
            main_text = (
                f"---\ncapability: {cap}\nchange: {change_dir.name}\n"
                "status: active\n---\n\n"
                f"# 规约：{cap}\n\n> 由增量合并创建（osw ship）。\n\n"
                "## Definition of Done\n\n"
                f"{dod_items}\n")
        new_text, stats = merge(main_text, delta)
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(".md.tmp")
        tmp.write_text(new_text, encoding="utf-8")
        os.replace(tmp, target)
        report[cap] = {**stats, "target": str(target)}
    return report


def register_index(specs_root: Path, change_name: str, report: dict) -> str | None:
    """INDEX.md 幂等登记：同 change 已有行则替换；返回写入的行。"""
    index = specs_root / "INDEX.md"
    if not index.is_file():
        return None
    from datetime import datetime, timezone
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    added = sum(r.get("added", 0) for r in report.values() if not r.get("skipped_full_rewrite"))
    updated = sum(r.get("modified", 0) + r.get("removed", 0)
                  for r in report.values() if not r.get("skipped_full_rewrite"))
    line = (f"| `{change_name}` | `openspec/changes/{change_name}/` | {today} "
            f"| **{added}** | {updated} |  |  | 自动合并（路线 b） |")
    rows = index.read_text(encoding="utf-8").splitlines()
    rows = [r for r in rows if not (r.startswith("|") and f"| `{change_name}` |" in r)]
    rows.append(line)
    tmp = index.with_suffix(".md.tmp")
    tmp.write_text("\n".join(rows) + "\n", encoding="utf-8")
    os.replace(tmp, index)
    return line
