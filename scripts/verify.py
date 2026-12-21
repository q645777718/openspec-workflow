#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
openspec-workflow 可复跑校验器

把此前靠人工临场命令（且证据落在 /tmp）的 5 类判据，变成仓库内可复跑的一条命令。
纪律出处：AGENTS.md「可复跑优先」；缺口来源：归档 review-report.md 的遗留 L-12。

用法：
    python3 scripts/verify.py all            # 跑全部检查；汇总 PASS/FAIL/SKIP；双结论；任一 FAIL → 退出码 1
    python3 scripts/verify.py revision       # revision 复算 + 与两份副本派生标记比对
    python3 scripts/verify.py copies         # 两份副本逐字节一致
    python3 scripts/verify.py skills         # 技能库 vs 基线
    python3 scripts/verify.py experts        # 专家边界段不变量（清单与文件数一致）
    python3 scripts/verify.py delivery-chain # 交付链：拆解模板/契约条件/联调槽/三新专家
    python3 scripts/verify.py closed-loop    # 业务闭环：活动 change hop 证据表形状
    python3 scripts/verify.py refactor-log   # TDD 可读性：companion + RGR 覆盖 + 收口行形状
    python3 scripts/verify.py human-brief    # 人读层：模板扫读节 + 活动 human-brief 形状
    python3 scripts/verify.py constituent-depth  # 构成深度：表/N/A/种子/deep·shallow/证据形状
    python3 scripts/verify.py business-landing   # 业务落地：映射表/候选/条件架构探深（与构成深度正交）
    python3 scripts/verify.py pinned-skills  # 固定斜杠：/sdd 等源文件+挂载点
    python3 scripts/verify.py skill-count    # 允许清单法（技能计数漂移扫描）
    python3 scripts/verify.py specs          # 规约的 Validation Matrix / DoD / R↔V / 无路径无代码片段
    python3 scripts/verify.py workpad        # 台账核对：字段齐备 / 基准哈希复算（drift）/ mode / attempt / 时间戳
    python3 scripts/verify.py reports        # 报告形状核对：头部字段 / 结论取值域 / 返工模式必填 / 被审产物集非空
    python3 scripts/verify.py commands       # 命令表完整性：子命令集合 ↔ 命令表行（判据可达性入口①）
    python3 scripts/verify.py scope          # 范围闭包：源条目清单 vs 范围表（双向差集）/ 叶子粒度 / 交付落点 / 推迟升级 / 原理上限登记
    python3 scripts/verify.py architecture   # 架构：design QAS fitness / ADR 生命周期
    python3 scripts/verify.py architecture-fitness  # 架构适应度：QAS/Seam/ADR（advisory；--strict 升 FAIL）
    python3 scripts/verify.py test-evidence  # 测试执行证据：test-results ↔ coverage passing（advisory；--strict）
    python3 scripts/verify.py quality-metrics  # 质量度量：lint/复杂度等行（advisory；--strict）
    python3 scripts/verify.py guard          # 护栏：context manifest / W0 DoD 层
    python3 scripts/verify.py metrics        # 台账派生聚合
    python3 scripts/verify.py test-quality   # 测试质量接线
    python3 scripts/verify.py acceptance-coverage  # 验收覆盖完备度接线
    python3 scripts/verify.py acceptance-closure   # 验收闭包接线（引擎/正式入口；advisory）
    python3 scripts/verify.py completion     # 完整性对账
    python3 scripts/verify.py record-skills  # 记录技能库基线（有意同步上游后重录）
    python3 scripts/verify.py selftest       # 量具自证：好样本必须过、坏样本必须被抓

可选参数：
    --root PATH          指定仓库根（默认 = 本脚本上一级目录）
    --change NAME        只扫描该活动 change 目录（未传 = 全扫；未知名 ⇒ FAIL）
    --strict             ADVISORY_CHECKS（intake/trace/architecture-fitness/test-evidence/quality-metrics 等）有缺口时升 FAIL；默认仅 ADVISORY: 行 + PASS
    --json               只输出机器可读 JSON 摘要

运行时副本路径可从环境变量 OPENSPEC_RUNTIME_COPIES 覆盖（路径分隔符分隔）。
副本不存在时报 SKIP 而非 FAIL —— 模板被他人克隆时那些路径本就不存在。
汇总纪律：SKIP 不计通过；分组三态 = pass / fail / NOT EVALUATED（空组或全 SKIP）；
退出码 0=两组皆 pass，1=任一 FAIL，2=无 FAIL 但至少一组未评估；同次打印
「OpenSpec 产物齐全」与「业务门禁通过」。CI 不得把 2 当 pass。

依赖：Python 3 标准库，无需安装任何东西。
"""

import argparse
import glob
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from datetime import datetime

# ---------------------------------------------------------------------------
# 基础：§4.2 的内容哈希算法（与 docs/glossary.md「workpad 环境戳」同一套）
# ---------------------------------------------------------------------------


def norm_text(raw: bytes) -> str:
    """规范化：去 BOM / 行尾归一 / 去行尾空白 / 末尾空行压成一个 LF。

    仅用于可严格 UTF-8 解码的文本成员。调用方在二进制路径上不得调用本函数。
    """
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    text = raw.decode("utf-8")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [ln.rstrip(" \t") for ln in text.split("\n")]
    text = "\n".join(lines).rstrip("\n")
    return text + "\n" if text else ""


def _is_raw_byte_hash_path(path: str) -> bool:
    """``.bundle`` and other non-UTF-8 members use raw content hashes."""
    return path.lower().endswith(".bundle")


def file_hash(path: str) -> str:
    """单文件哈希（全 64 位 hex）。

    - 路径以 ``.bundle`` 结尾，或正文不可严格 UTF-8 解码 → ``sha256(raw_bytes)``
      （原始字节，不做 norm；跨检出一致，改 1 字节即变）。
    - 其余可 UTF-8 文本 → ``sha256(norm_text(raw))``（与历史基线兼容）。
    """
    with open(path, "rb") as fh:
        raw = fh.read()
    if _is_raw_byte_hash_path(path):
        return hashlib.sha256(raw).hexdigest()
    try:
        return hashlib.sha256(norm_text(raw).encode("utf-8")).hexdigest()
    except UnicodeDecodeError:
        return hashlib.sha256(raw).hexdigest()


def aggregate(rel_paths, root: str) -> str:
    """聚合哈希前 12 位。路径用「仓库相对路径」（既定约定），字典序。"""
    parts = []
    for rel in sorted(rel_paths):
        parts.append(rel + "\n" + file_hash(os.path.join(root, rel)) + "\n")
    return hashlib.sha256("".join(parts).encode("utf-8")).hexdigest()[:12]


# ---------------------------------------------------------------------------
# 报告
# ---------------------------------------------------------------------------

PASS, FAIL, SKIP, NA = "PASS", "FAIL", "SKIP", "N/A"

# 分组级三态（只用于汇总出口；per-check 仍是 PASS/FAIL/SKIP）。
# 空组或全 SKIP ⇒ NOT EVALUATED —— 不得表述为「业务门禁通过」。
GROUP_PASS = "pass"
GROUP_FAIL = "fail"
GROUP_NOT_EVALUATED = "not_evaluated"

# 新语义门禁：默认 advisory（非 strict → PASS + ADVISORY: 行；--strict → FAIL）。
# 不引入 WARN；保持 PASS/FAIL/SKIP 三分计。
_strict = False
ADVISORY_CHECKS = frozenset({
    "intake",
    "trace",
    "architecture-fitness",
    "test-evidence",
    "quality-metrics",
    "ambiguity-scan",
    "implement-trace",
    "selection-order",
    "fault-derivation",
    "decision-consistency",
    "acceptance-closure",
})


def set_strict(enabled):
    """设置 / 清除 --strict 全局。"""
    global _strict
    _strict = bool(enabled)


def _advisory_status(check, problems):
    """有问题且 check ∈ ADVISORY_CHECKS：非 strict → PASS；strict → FAIL。"""
    if not problems:
        return PASS
    if check in ADVISORY_CHECKS and not _strict:
        return PASS
    return FAIL


def _advisory_prefix(lines):
    """行首加 ADVISORY:（已有前缀则不重复）。"""
    out = []
    for ln in lines:
        s = str(ln)
        out.append(s if s.startswith("ADVISORY:") else f"ADVISORY: {s}")
    return out


# 双结论分段（检查名集合）。与 ALL_CHECKS 共用清单；任段含 FAIL ⇒ 退出 ≠0。
OPENSPEC_SEGMENT = frozenset({
    "revision", "copies", "skills", "experts", "delivery-chain", "skill-count",
    "pinned-skills", "specs", "commands", "test-quality",
    "acceptance-coverage", "change-filter",
    # 仓库级接线不变量：无活动 change 时仍然有对象可验（模板/技能/规则句），
    # 归入「OpenSpec 产物齐全」；活动 change 的对象部分由同一检查内分支处理。
    # 空闲态（无活动 change）下，混合检查只核仓库接线，以 `-wiring` 名归入本段；
    # 活动态仍以原名归业务段（证据类判据不能被挤出「业务门禁通过」）。
    "closed-loop-wiring", "refactor-log-wiring", "human-brief-wiring",
    "constituent-depth-wiring", "business-landing-wiring", "standards",
    "decision",
})
BUSINESS_SEGMENT = frozenset({
    "workpad", "reports", "scope", "architecture", "guard", "metrics",
    "completion", "gate-binding",
    "closed-loop", "refactor-log", "human-brief", "constituent-depth",
    "business-landing",
    "clarify", "assumptions", "selection", "coverage",
    "presence",
    "intake", "trace", "architecture-fitness",
    "test-evidence", "quality-metrics",
    "ambiguity-scan",
    "implement-trace",
    "selection-order",
    "fault-derivation",
    "decision-consistency",
    "acceptance-closure",
})

# 活动 change 作用域过滤（CLI `--change` / selftest 隔离夹具）；None = 全扫。
_change_filter = None


def set_change_filter(name):
    """设置 / 清除活动 change 过滤（传 None 恢复全扫）。"""
    global _change_filter
    _change_filter = name


class Report:
    def __init__(self):
        self.rows = []          # (check, status, lines)

    def add(self, check, status, lines=None):
        self.rows.append((check, status, lines or []))

    def failed(self):
        return [r for r in self.rows if r[1] == FAIL]

    def counts(self):
        """四分计：PASS / FAIL / SKIP（未生成，可行动）/ N/A（设计性不适用）。"""
        n_pass = sum(1 for _, s, _ in self.rows if s == PASS)
        n_fail = sum(1 for _, s, _ in self.rows if s == FAIL)
        n_skip = sum(1 for _, s, _ in self.rows if s == SKIP)
        n_na = sum(1 for _, s, _ in self.rows if s == NA)
        return n_pass, n_fail, n_skip, n_na

    def _segment(self, names):
        """分组三态汇总。FAIL 优先；无适用检查（空组 / 全 SKIP）⇒ NOT EVALUATED。"""
        segs = [(c, s) for c, s, _ in self.rows if c in names]
        failed = [c for c, s in segs if s == FAIL]
        skipped = [c for c, s in segs if s == SKIP]
        na = [c for c, s in segs if s == NA]
        evaluated = [c for c, s in segs if s not in (SKIP, NA)]
        if failed:
            status = GROUP_FAIL
        elif not evaluated:
            status = GROUP_NOT_EVALUATED
        else:
            status = GROUP_PASS
        return {
            "status": status,
            "pass": sum(1 for _, s in segs if s == PASS),
            "fail": len(failed),
            "skip": len(skipped),
            "not_applicable": len(na),
            "evaluated": len(evaluated),
            "failed_checks": failed,
            "skipped_checks": skipped,
        }

    def segments(self):
        return {
            "openspec": self._segment(OPENSPEC_SEGMENT),
            "business": self._segment(BUSINESS_SEGMENT),
        }

    def overall_status(self, scoped=False):
        """整体三态：任一 FAIL ⇒ fail；否则任一组未评估 ⇒ not_evaluated。

        scoped=True 时只聚合「实际产生了检查行」的分组（单检查子命令用）；
        `all` 用 scoped=False，两段都参与 —— 空闲态业务段未评估即退出 2。
        """
        if self.failed():
            return GROUP_FAIL
        segs = self.segments()
        if scoped:
            segs = {k: v for k, v in segs.items()
                    if (v["pass"] + v["fail"] + v["skip"]) > 0}
        if any(v["status"] == GROUP_FAIL for v in segs.values()):
            return GROUP_FAIL
        if any(v["status"] == GROUP_NOT_EVALUATED for v in segs.values()):
            return GROUP_NOT_EVALUATED
        return GROUP_PASS

    def exit_code(self, scoped=False):
        status = self.overall_status(scoped=scoped)
        if status == GROUP_FAIL:
            return 1
        if status == GROUP_NOT_EVALUATED:
            return 2
        return 0

    def json_payload(self, change_filter=None, scoped=False):
        """机器可读摘要：整体三态 + 分组三态 + 计数 + 每行检查结果。"""
        n_pass, n_fail, n_skip, n_na = self.counts()
        return {
            "change_filter": change_filter,
            "overall": self.overall_status(scoped=scoped),
            "segments": self.segments(),
            "pass": n_pass,
            "fail": n_fail,
            "skip": n_skip,
            "not_applicable": n_na,
            "rows": [
                {"check": c, "status": s, "lines": list(lines)}
                for c, s, lines in self.rows
            ],
        }

    def print(self, verbose=True):
        for check, status, lines in self.rows:
            mark = {"PASS": "  ✅", "FAIL": "  ❌", "SKIP": "  ⏭️ ", "N/A": "  · "}[status]
            print(f"{mark} {check}: {status}")
            if verbose and (status == FAIL or lines):
                for ln in lines:
                    print(f"       {ln}")

    def print_summary(self, scoped=False):
        """三分计 + 双结论（分组三态）。SKIP 不计通过；0=全过 / 1=有失败 / 2=未评估。"""
        n_pass, n_fail, n_skip, n_na = self.counts()
        tail = f" N/A={n_na}" if n_na else ""
        print(f"\nPASS={n_pass} FAIL={n_fail} SKIP={n_skip}{tail}")

        def _label(seg):
            if seg["status"] == GROUP_FAIL:
                suffix = (f"（失败：{seg['failed_checks']}）"
                          if seg["failed_checks"] else "")
                return "fail" + suffix
            if seg["status"] == GROUP_NOT_EVALUATED:
                bits = []
                if seg.get("skip"):
                    bits.append(f"{seg['skip']} 项 SKIP")
                if seg.get("not_applicable"):
                    bits.append(f"{seg['not_applicable']} 项 N/A")
                detail = "；".join(bits) or "0 项适用检查"
                return f"NOT EVALUATED（{detail}）"
            return "pass"

        segs = self.segments()
        print(f"「OpenSpec 产物齐全」: {_label(segs['openspec'])}")
        print(f"「业务门禁通过」: {_label(segs['business'])}")
        return self.exit_code(scoped=scoped)


# ---------------------------------------------------------------------------
# 配置
# ---------------------------------------------------------------------------


def load_cfg(root: str):
    with open(os.path.join(root, "scripts", "invariants.json"), encoding="utf-8") as fh:
        return json.load(fh)


def runtime_copies(cfg):
    env = os.environ.get("OPENSPEC_RUNTIME_COPIES")
    paths = [p for p in env.split(os.pathsep) if p] if env else list(cfg.get("runtime_copies", []))
    return [os.path.expanduser(p) for p in paths]


REVISION_RE = re.compile(r"派生自\s*`revision`\s*=\s*`([0-9a-f]{12})`")


def copy_revision(path: str):
    try:
        with open(path, encoding="utf-8") as fh:
            m = REVISION_RE.search(fh.read())
            return m.group(1) if m else None
    except OSError:
        return None


# ---------------------------------------------------------------------------
# 检查 1：revision 复算 + 与副本派生标记比对
# ---------------------------------------------------------------------------


def check_revision(root, cfg, report):
    copies = runtime_copies(cfg)
    existing = [p for p in copies if os.path.isfile(p)]
    try:
        want = aggregate(cfg["revision_set"], root)
    except OSError as exc:
        report.add("revision", FAIL, [f"关键文档集不可读 ⇒ revision 取不到：{exc}"])
        return None, existing
    lines = [f"关键文档集 = {' + '.join(cfg['revision_set'])}", f"复算 revision = {want}"]
    if not existing:
        report.add("revision", SKIP, lines + ["运行时副本不存在 ⇒ 无法比对（模板被克隆属正常）"])
        return want, []
    bad = []
    for path in existing:
        got = copy_revision(path)
        lines.append(f"{path} → {got or '（无标记 / 格式不符）'}")
        if got != want:
            bad.append(
                f"{path}: 派生标记 "
                + (got if got else "无法解析（缺标记，或反引号/格式不符）")
                + f" ≠ 复算值 {want}"
            )
    report.add("revision", FAIL if bad else PASS, lines + bad)
    return want, existing


# ---------------------------------------------------------------------------
# 检查 2：两份副本逐字节一致
# ---------------------------------------------------------------------------


def check_copies(root, cfg, report):
    copies = [p for p in runtime_copies(cfg) if os.path.isfile(p)]
    if len(copies) < 2:
        report.add("copies", SKIP, [f"可用副本 < 2（找到 {len(copies)} 个）⇒ 跳过逐字节比对"])
        return
    data = []
    for path in copies:
        with open(path, "rb") as fh:
            data.append((path, fh.read()))
    first_path, first = data[0]
    bad = [
        f"{path} 与 {first_path} 不一致（{len(blob)} vs {len(first)} 字节）"
        for path, blob in data[1:]
        if blob != first
    ]
    lines = [f"{path}: sha256 {hashlib.sha256(blob).hexdigest()[:16]}…" for path, blob in data]
    report.add("copies", FAIL if bad else PASS, lines + bad)


# ---------------------------------------------------------------------------
# 检查 3：技能库 vs 基线（跨 change 可复验 —— 遗留 L-12 的修法）
# ---------------------------------------------------------------------------


def scan_dir_hashes(base_dir: str):
    """返回 {相对路径: sha256}，跳过 node_modules。"""
    out = {}
    for dirpath, dirnames, filenames in os.walk(base_dir):
        dirnames[:] = [d for d in dirnames if d != "node_modules"]
        for name in filenames:
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, base_dir).replace(os.sep, "/")
            with open(full, "rb") as fh:
                out[rel] = hashlib.sha256(fh.read()).hexdigest()
    return out


def load_baseline(path: str):
    if not os.path.isfile(path):
        return None
    out = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            digest, rel = line.split("  ", 1)
            out[rel] = digest
    return out


def check_skills(root, cfg, report):
    skills_dir = os.path.join(root, cfg["skills_dir"])
    baseline_path = os.path.join(root, cfg["baseline_file"])
    if not os.path.isdir(skills_dir):
        report.add("skills", FAIL, [f"{cfg['skills_dir']} 不存在"])
        return
    baseline = load_baseline(baseline_path)
    current = scan_dir_hashes(skills_dir)
    if baseline is None:
        report.add("skills", SKIP, [f"基线不存在：{cfg['baseline_file']}（用 record-skills 记录）"])
        return
    added = sorted(set(current) - set(baseline))
    removed = sorted(set(baseline) - set(current))
    changed = sorted(p for p in set(current) & set(baseline) if current[p] != baseline[p])
    lines = [f"基线文件数 = {len(baseline)}，当前 = {len(current)}"]
    lines += [f"新增: {p}" for p in added]
    lines += [f"删除: {p}" for p in removed]
    lines += [f"改动: {p}" for p in changed]
    report.add("skills", FAIL if (added or removed or changed) else PASS, lines)


def record_skills(root, cfg):
    skills_dir = os.path.join(root, cfg["skills_dir"])
    baseline_path = os.path.join(root, cfg["baseline_file"])
    os.makedirs(os.path.dirname(baseline_path), exist_ok=True)
    current = scan_dir_hashes(skills_dir)
    with open(baseline_path, "w", encoding="utf-8") as fh:
        for rel in sorted(current):
            fh.write(f"{current[rel]}  {rel}\n")
    print(f"已记录技能库基线：{cfg['baseline_file']}（{len(current)} 个文件）")


# ---------------------------------------------------------------------------
# 检查 4：13 个专家边界段的不变量
# ---------------------------------------------------------------------------


def boundary_text(text: str, marker: str):
    idx = text.find(marker)
    return text[idx:] if idx >= 0 else None


def check_experts(root, cfg, report):
    spec = cfg["expert_boundary"]
    agents_dir = os.path.join(root, spec["dir"])
    files = sorted(f for f in os.listdir(agents_dir) if f.endswith(".md"))
    problems = []
    variants = {c["id"]: {} for c in spec["classes"]}
    scopes = {c["id"]: c.get("files") for c in spec["classes"]}

    for name in files:
        with open(os.path.join(agents_dir, name), encoding="utf-8") as fh:
            text = fh.read()
        section = boundary_text(text, spec["section_marker"])
        if section is None:
            problems.append(f"{name}: 找不到边界段标记「{spec['section_marker']}」")
            continue

        for token in spec["structural"]:
            if token not in section:
                problems.append(f"{name}: 边界段缺结构项 {token}")

        for cls in spec["classes"]:
            cid = cls["id"]
            # 按文件限定作用域的类：不在 files 内的文件不承担该义务（不判失败）
            if cls.get("files") and name not in cls["files"]:
                continue
            if cls["kind"] == "byte-identical":
                if cls["line"] not in section:
                    problems.append(f"{name}: 类 {cid} 未逐字节命中（应为他文件同款整行）")
                else:
                    variants[cid][name] = "byte-identical"
                continue

            missing = [t for t in cls.get("all_of", []) if t not in section]
            if missing:
                problems.append(f"{name}: 类 {cid} 缺短语 {missing}")
                continue
            any_of = cls.get("any_of", [])
            if any_of:
                hits = [t for t in any_of if t in section]
                if len(hits) < cls.get("min_any", 1):
                    problems.append(f"{name}: 类 {cid} 的 any_of 命中 {len(hits)} < {cls['min_any']}")
                    continue
                variants[cid][name] = "|".join(hits)
            else:
                variants[cid][name] = "ok"

            cond = cls.get("conditional")
            if cond:
                # 有条件的类：变体 = 「不适用」（豁免形态）或「适用」，使规约要求的形态分布可见
                variants[cid][name] = "不适用" if cond["when_contains"] in section else "适用"
                if cond["when_contains"] in section:
                    lack = [t for t in cond["require"] if t not in section]
                    if lack:
                        problems.append(f"{name}: 类 {cid} 声明『{cond['when_contains']}』但缺 {lack}")

    lines = [f"专家文件数 = {len(files)}"]
    for cid, hits in variants.items():
        scope = scopes.get(cid)
        total = len([f for f in files if not scope or f in scope])
        tag = f"（仅 {len(scope)} 个文件承担）" if scope else ""
        lines.append(f"类 {cid}: {len(hits)}/{total} 命中{tag}"
                     + (f"（措辞变体 {len(set(hits.values()))} 种）" if hits else ""))
    lines += problems
    report.add("experts", FAIL if problems else PASS, lines)


# ---------------------------------------------------------------------------
# 检查：交付链（agent-delivery-chain）
# ---------------------------------------------------------------------------


def _cross_capability_shape_ok(text: str):
    """活动需求拆解：交互表 ≥1 非占位数据行，或勾选「无跨能力联动」且含理由。

    返回 (ok: bool, detail: str)。
    """
    # 勾选无联动：`- [x]` / `- [X]` 且同行或邻近含「无跨能力联动」与「理由」
    no_link = re.search(
        r"^[\t ]*[-*][\t ]*\[[xX]\][^\n]*无跨能力联动[^\n]*理由[^\n]*\S",
        text, re.M,
    )
    if no_link:
        # 理由不得只是占位省略号
        line = no_link.group(0)
        reason = re.search(r"理由[：:]\s*(.+)$", line)
        if reason and reason.group(1).strip() not in ("…", "...", "", "—", "-"):
            return True, "无跨能力联动已声明"

    # 交互数据行：| IX… | 非占位 WHEN/THEN |
    data_rows = []
    for m in re.finditer(r"^\|\s*(IX\d+)\s*\|(.+)\|\s*$", text, re.M):
        body = m.group(2)
        cells = [c.strip() for c in body.split("|")]
        if not cells:
            continue
        # 跳过表头分隔行（---）
        if all(re.fullmatch(r":?-{3,}:?", c or "") for c in cells if c):
            continue
        # 占位：全是 … / ... / 空
        placeholders = {"…", "...", "", "—", "-", "<…>", "… "}
        if all(c in placeholders for c in cells):
            continue
        # 至少 WHEN 与 THEN 两格非占位
        if len(cells) >= 2 and cells[0] not in placeholders and cells[1] not in placeholders:
            data_rows.append(m.group(1))

    if data_rows:
        return True, f"交互行 {', '.join(data_rows)}"

    if "跨能力业务交互" not in text:
        return False, "缺「跨能力业务交互」节"
    return False, "无 IX 数据行，且未勾选「无跨能力联动」并写非空理由"


def check_delivery_chain(root, cfg, report):
    """需求拆解模板 / 契约条件强制 / 联调槽 / 三新专家 / AGENTS 清单计数。

    失败输出含 ERROR / WHY / FIX。
    """
    problems = []
    lines = []

    def fail(err, why, fix):
        problems.append(f"ERROR: {err}\nWHY: {why}\nFIX: {fix}")

    # 1) 需求拆解模板（含跨能力业务交互强制节）
    rd = os.path.join(root, "templates", "requirements-decomposition.md")
    if not os.path.isfile(rd):
        fail("缺少需求拆解模板", "Phase0 出口强制产物无模板可复制",
             "创建 templates/requirements-decomposition.md（含需求源模式）")
    else:
        with open(rd, encoding="utf-8") as fh:
            text = fh.read()
        if "需求拆解" not in text or "需求源模式" not in text:
            fail("需求拆解模板缺关键句", "须含「需求拆解」与「需求源模式」",
                 "按 templates/requirements-decomposition.md 形状补齐")
        else:
            lines.append("需求拆解模板: OK")
        ix_need = ["跨能力业务交互", "WHEN", "THEN", "源能力", "目标能力", "失败策略",
                   "无跨能力联动"]
        ix_missing = [k for k in ix_need if k not in text]
        if ix_missing:
            fail(f"需求拆解模板缺跨能力交互字段 {ix_missing}",
                 "G0 须强制 WHEN→THEN 或合法无联动声明，否则两能力易并列无触发",
                 "在 templates/requirements-decomposition.md 增加「跨能力业务交互」节"
                 "（含 WHEN/THEN/源能力/目标能力/失败策略 与「无跨能力联动」）")
        else:
            lines.append("需求拆解跨能力交互节: OK")

    # 1b) 活动 change 的需求拆解：交互表 ≥1 数据行 或「无跨能力联动」+ 理由
    for change_dir in change_dirs(root):
        name = os.path.basename(change_dir)
        rd_active = os.path.join(change_dir, "requirements-decomposition.md")
        if not os.path.isfile(rd_active):
            continue
        with open(rd_active, encoding="utf-8") as fh:
            atext = fh.read()
        ok_ix, detail = _cross_capability_shape_ok(atext)
        if ok_ix:
            lines.append(f"活动拆解 {name} 跨能力交互形状: OK ({detail})")
        else:
            fail(f"活动拆解 {name} 跨能力交互形状不成立",
                 detail,
                 "补 IX 数据行（WHEN→THEN），或勾选「无跨能力联动」并写理由")

    # 2) design 条件强制
    design = os.path.join(root, "templates", "design.md")
    if not os.path.isfile(design):
        fail("缺少 design 模板", "契约左移条件强制无处落点", "恢复 templates/design.md")
    else:
        with open(design, encoding="utf-8") as fh:
            dtext = fh.read()
        need = ["条件强制", "契约左移", "DDL"]
        missing = [k for k in need if k not in dtext]
        if missing:
            fail(f"design 模板缺条件强制关键词 {missing}",
                 "跨端契约与持久化草案须可机械检索",
                 "在 §7/§8 写入条件强制与 N/A 理由句")
        else:
            lines.append("design 条件强制: OK")

    # 3) 联调迭代槽（契约模板）
    contract = os.path.join(root, "templates", "execution-contract.md")
    if not os.path.isfile(contract):
        fail("缺少 execution-contract 模板", "联调回修样板缺失",
             "恢复 templates/execution-contract.md")
    else:
        with open(contract, encoding="utf-8") as fh:
            ctext = fh.read()
        if "联调" not in ctext or "迭代" not in ctext:
            fail("契约模板缺联调迭代槽样板", "联调回修环无法复制到新 change",
                 "在 execution-contract 模板增加联调回修节与迭代上限")
        else:
            lines.append("契约联调样板: OK")
        if "testing-integration" not in ctext and "测试一体化" not in ctext:
            fail("契约模板缺测试一体化票样板", "Phase3 无法按模板派发",
                 "增加测试一体化票节")
        else:
            lines.append("契约测试一体化样板: OK")
        if "release-verification" not in ctext and "发布校验" not in ctext:
            fail("契约模板缺发布校验样板", "声明触发的发布票无处复制",
                 "增加发布校验票节（含 N/A）")
        else:
            lines.append("契约发布校验样板: OK")

    # 4) 三新专家文件
    agents_dir = os.path.join(root, cfg["expert_boundary"]["dir"])
    for slug in ("testing-integration.md", "integration-diagnosis.md",
                 "release-verification.md"):
        path = os.path.join(agents_dir, slug)
        if not os.path.isfile(path):
            fail(f"缺专家文件 {slug}", "交付链角色未落地",
                 f"在 {cfg['expert_boundary']['dir']}/ 创建并含职责边界段")
        else:
            with open(path, encoding="utf-8") as fh:
                atext = fh.read()
            if "🚧 OpenSpec Workflow 职责边界" not in atext:
                fail(f"{slug} 缺边界段", "experts 检查会失败", "补齐边界硬约束段")
            elif "verified" not in atext and slug == "testing-integration.md":
                fail(f"{slug} 未提及禁止 verified", "Maker≠Checker 未成文",
                     "边界段写明不得自填 verified")
            else:
                lines.append(f"专家 {slug}: OK")

    # 5) AGENTS 清单计数与文件数一致
    agents_md = os.path.join(root, "AGENTS.md")
    n_files = len([f for f in os.listdir(agents_dir) if f.endswith(".md")])
    if os.path.isfile(agents_md):
        with open(agents_md, encoding="utf-8") as fh:
            am = fh.read()
        m = re.search(r"专家清单（(\d+)\s*个）", am)
        if not m:
            fail("AGENTS.md 无「专家清单（N 个）」", "计数权威句缺失",
                 "在专家清单标题写明数量")
        else:
            listed = int(m.group(1))
            if listed != n_files:
                fail(f"清单计数 {listed} ≠ 专家文件数 {n_files}",
                     "会稀释匹配或漏装角色",
                     "同步 AGENTS.md 标题计数与 .opencode/agents/*.md")
            else:
                lines.append(f"专家清单计数={listed} 与文件数一致: OK")
        for slug in ("testing-integration", "integration-diagnosis",
                     "release-verification"):
            if slug not in am:
                fail(f"AGENTS.md 未列出 {slug}", "路由表权威缺失",
                     "写入专家清单表")
    else:
        fail("缺少 AGENTS.md", "专家权威清单不存在", "恢复 AGENTS.md")

    lines += problems
    report.add("delivery-chain", FAIL if problems else PASS, lines)


# ---------------------------------------------------------------------------
# 检查：业务闭环 hop 证据形状（closed-loop）
# ---------------------------------------------------------------------------


_HOP_ROW = re.compile(
    r"^\|\s*(H\d+)\s*\|\s*([^|]+)\|\s*([^|]*)\|\s*([^|]*)\|\s*(WIRED|BROKEN|N/A)\s*\|",
    re.M | re.I,
)


def _closed_loop_na(text: str) -> bool:
    """合法 N/A：含闭环 N/A 或整节不适用声明。"""
    if re.search(r"闭环\s*N/A|闭环门闩[^\n]*N/A|业务闭环[^\n]*N/A", text, re.I):
        return True
    if re.search(r"N/A\s*\+\s*理由[^\n]{0,80}非跨\s*seam", text, re.I):
        return True
    return False


def _parse_closed_loop_blob(text: str):
    """返回 (hops: list[dict], has_broken_unhandled: bool)。"""
    hops = []
    for m in _HOP_ROW.finditer(text):
        hops.append({
            "id": m.group(1),
            "edge": m.group(2).strip(),
            "verdict": m.group(5).upper().replace("N/A", "N/A"),
        })
    # normalize N/A casing
    for h in hops:
        if h["verdict"].upper() == "N/A":
            h["verdict"] = "N/A"
        else:
            h["verdict"] = h["verdict"].upper()
    has_broken = any(h["verdict"] == "BROKEN" for h in hops)
    accepted = "ACCEPT_WITH_RISKS" in text
    return hops, has_broken and not accepted


def check_closed_loop(root, cfg, report):
    """活动 change 闭环 hop 证据形状；模板须含 hop 节。不做 CodeGraph 语义真值。"""
    problems = []
    lines = []

    def fail(err, why, fix):
        problems.append(f"ERROR: {err}\nWHY: {why}\nFIX: {fix}")

    # 模板形状
    as_tpl = os.path.join(root, "templates", "acceptance-samples.md")
    if not os.path.isfile(as_tpl):
        fail("缺少 acceptance-samples 模板", "闭环 hop 节无处复制",
             "恢复 templates/acceptance-samples.md")
    else:
        with open(as_tpl, encoding="utf-8") as fh:
            t = fh.read()
        need = ["闭环 hop 证据", "hop-id", "WIRED", "BROKEN", "business-closed-loop-check"]
        missing = [k for k in need if k not in t]
        if missing:
            fail(f"AS 模板缺闭环字段 {missing}",
                 "G3 闭环门闩须可判定 Existence≠Integration",
                 "按 templates/acceptance-samples.md 闭环 hop 证据节补齐")
        else:
            lines.append("AS 模板闭环 hop 节: OK")

    skill = os.path.join(root, ".opencode", "skills", "business-closed-loop-check", "SKILL.md")
    if not os.path.isfile(skill):
        fail("缺技能 business-closed-loop-check", "闭环取证无技能可挂载",
             "创建 .opencode/skills/business-closed-loop-check/SKILL.md")
    else:
        lines.append("技能 business-closed-loop-check: OK")

    checked_any = False
    for change_dir in change_dirs(root):
        name = os.path.basename(change_dir)
        contract = os.path.join(change_dir, "execution-contract.md")
        as_path = os.path.join(change_dir, "acceptance-samples.md")
        ev_path = os.path.join(change_dir, "evidence", "closed-loop.md")
        blobs = []
        for p in (contract, as_path, ev_path):
            if os.path.isfile(p):
                with open(p, encoding="utf-8") as fh:
                    blobs.append(fh.read())
        if not blobs:
            continue
        joined = "\n".join(blobs)
        if _closed_loop_na(joined):
            lines.append(f"活动 change {name}: 闭环 N/A — OK")
            continue
        # 适用：证据含 hop 数据、或 AS/契约声明闭环且非 N/A
        applicable = (
            ("| H" in joined and "WIRED" in joined.upper().replace("wired", "WIRED"))
            or ("闭环 hop 证据" in joined)
            or (
                "闭环门闩" in joined
                and ("跨 seam" in joined or "跨进程" in joined)
            )
        )
        # 证据文件存在且含 hop 表头也适用
        if os.path.isfile(ev_path):
            with open(ev_path, encoding="utf-8") as fh:
                ev_preview = fh.read()
            if _HOP_ROW.search(ev_preview) or "hop-id" in ev_preview:
                applicable = True
        if not applicable:
            lines.append(f"活动 change {name}: 未适用闭环形状核对 — OK")
            continue
        checked_any = True
        if not os.path.isfile(ev_path) and "闭环 hop 证据" not in joined:
            fail(f"{name} 缺闭环 hop 证据",
                 "跨 seam/适用闭环须有 evidence/closed-loop.md 或 AS hop 表",
                 "运行 business-closed-loop-check 写入 hop 表")
            continue
        hops, broken_bad = _parse_closed_loop_blob(joined)
        # also parse evidence file alone for clearer rows
        if os.path.isfile(ev_path):
            with open(ev_path, encoding="utf-8") as fh:
                ev = fh.read()
            hops_e, broken_e = _parse_closed_loop_blob(ev)
            if hops_e:
                hops = hops_e
                broken_bad = broken_e
        if not hops:
            fail(f"{name} hop 表无有效数据行",
                 "须有 H* 行且结论 ∈ {WIRED,BROKEN,N/A}",
                 "补全 evidence/closed-loop.md 数据行（非占位）")
            continue
        if broken_bad:
            fail(f"{name} 存在未处理 BROKEN hop",
                 "主路径 BROKEN 未 ACCEPT_WITH_RISKS",
                 "回流修复标 WIRED，或写入 ACCEPT_WITH_RISKS 并登记风险")
        else:
            ids = ", ".join(h["id"] for h in hops)
            lines.append(f"活动 change {name} 闭环 hop: OK ({ids})")

    if not checked_any:
        lines.append("无适用的活动闭环证据（仅模板/技能核对）")

    lines += problems
    name = "closed-loop" if change_dirs(root) else "closed-loop-wiring"
    if name.endswith("-wiring"):
        lines.append("无活动 change ⇒ 仅核仓库接线（NOT EVALUATED）")
    report.add(name, FAIL if problems else PASS, lines)


# ---------------------------------------------------------------------------
# 检查：TDD Refactor 收口行（refactor-log）
# ---------------------------------------------------------------------------

_REFACTOR_SECTION = re.compile(
    r"^###\s*Refactor 收口\s*\n(.*?)(?=^### |\Z)", re.M | re.S
)
_REFACTOR_ROW = re.compile(
    r"^\|\s*(T\d+)\s*\|\s*(done|N/A)\s*\|\s*([^|]*)\|",
    re.M | re.I,
)
_TASK_DONE = re.compile(r"^- \[[xX]\]\s+(T\d+)\b", re.M)


def check_refactor_log(root, cfg, report):
    """companion 存在 + 规则层覆盖句 + 已完成实现票的收口行形状。"""
    problems = []
    lines = []

    def fail(err, why, fix):
        problems.append(f"ERROR: {err}\nWHY: {why}\nFIX: {fix}")

    skill = os.path.join(root, ".opencode", "skills", "tdd-readability", "SKILL.md")
    if not os.path.isfile(skill):
        fail("缺技能 tdd-readability", "Phase 3 可读性 companion 无法加载",
             "创建 .opencode/skills/tdd-readability/SKILL.md")
    else:
        lines.append("技能 tdd-readability: OK")

    agents = os.path.join(root, "AGENTS.md")
    if os.path.isfile(agents):
        with open(agents, encoding="utf-8") as fh:
            am = fh.read()
        need = ["Refactoring is not part of the loop", "有意覆盖", "Refactor 收口", "tdd-readability"]
        missing = [k for k in need if k not in am]
        if missing:
            fail(f"AGENTS.md 缺 RGR 覆盖要件 {missing}",
                 "上游 no-refactor 句与流水线指令会打架",
                 "在门禁分级节写入 TDD 循环可读性覆盖声明")
        else:
            lines.append("AGENTS.md RGR 覆盖声明: OK")
    else:
        fail("缺少 AGENTS.md", "覆盖声明无处落地", "恢复 AGENTS.md")

    wf = os.path.join(root, "WORKFLOW.md")
    if os.path.isfile(wf):
        with open(wf, encoding="utf-8") as fh:
            wt = fh.read()
        if "refactor-log" not in wt:
            fail("WORKFLOW.md 命令表/检查项未含 refactor-log",
                 "判据不可达", "命令表与 Phase 3 出口检查项均写入 refactor-log")
        else:
            lines.append("WORKFLOW.md 含 refactor-log: OK")
        if "### Refactor 收口" not in wt and "Refactor 收口" not in wt:
            fail("WORKFLOW.md 未提及 Refactor 收口",
                 "执行者不知台账形状", "Phase 3 规程写明收口节")
    else:
        fail("缺少 WORKFLOW.md", "操作步骤权威缺失", "恢复 WORKFLOW.md")

    # pinned 不得含 tdd-readability
    pinned = cfg.get("pinned_slash_skills") or []
    for row in pinned:
        if row.get("slug") == "tdd-readability" or row.get("slash") == "/tdd-readability":
            fail("tdd-readability 误入 pinned", "违反 Non-Goals / 扩大安装面",
                 "从 invariants.json pinned_slash_skills 移除")
            break
    else:
        lines.append("pinned 不含 tdd-readability: OK")

    checked_any = False
    for change_dir in change_dirs(root):
        name = os.path.basename(change_dir)
        tasks_path = os.path.join(change_dir, "tasks.md")
        workpad_path = os.path.join(change_dir, "workpad.md")
        done_ids = []
        if os.path.isfile(tasks_path):
            with open(tasks_path, encoding="utf-8") as fh:
                done_ids = _TASK_DONE.findall(fh.read())
        if not done_ids:
            lines.append(f"活动 change {name}: 无已完成实现票，跳过收口行核")
            continue
        checked_any = True
        if not os.path.isfile(workpad_path):
            fail(f"{name}: 缺 workpad", "收口行无处落地", "创建 workpad 并写 Refactor 收口节")
            continue
        with open(workpad_path, encoding="utf-8") as fh:
            wp = fh.read()
        sec = _REFACTOR_SECTION.search(wp)
        if not sec:
            fail(f"{name}: 缺「### Refactor 收口」节",
                 "已完成票无收口证据", "在 workpad 增加该节与数据行")
            continue
        rows = {m.group(1): (m.group(2).lower(), m.group(3).strip())
                for m in _REFACTOR_ROW.finditer(sec.group(1))}
        for tid in done_ids:
            if tid not in rows:
                fail(f"{name}: {tid} 已完成但无收口行",
                     "G3 fatal 形状不成立", f"为 {tid} 写 done(自述) 或 N/A(理由)")
                continue
            kind, note = rows[tid]
            if not note or note in ("—", "-", "…", "..."):
                fail(f"{name}: {tid} 收口行为空自述/空理由",
                     "禁止空 done / 空 N/A", "填写最短自述或 N/A 理由")
            else:
                # 空泛自述：记 ADVISORY，不单独 FAIL
                vague = re.fullmatch(
                    r"(ok|done|refactored|整理|收口|完成|好了|同上|n/?a)",
                    note.strip(), re.I,
                )
                has_metric = bool(re.search(r"度量|理由|lint|复杂度|重复|覆盖|证据|N/A", note, re.I))
                if kind == "done" and (vague or (len(note.strip()) < 4 and not has_metric)):
                    lines.append(
                        f"ADVISORY: {name} {tid} 收口自述偏空泛（宜含度量/理由）；"
                        f"当前={note!r}"
                    )
                else:
                    lines.append(f"{name} {tid} refactor={kind}: OK")

    if not checked_any:
        lines.append("无已完成实现票的活动 change（仅技能/规则层核对）")

    lines += problems
    name = "refactor-log" if change_dirs(root) else "refactor-log-wiring"
    if name.endswith("-wiring"):
        lines.append("无活动 change ⇒ 仅核仓库接线（NOT EVALUATED）")
    report.add(name, FAIL if problems else PASS, lines)


# ---------------------------------------------------------------------------
# 检查：人读层（human-brief · 形状 fatal，文笔不判）
# ---------------------------------------------------------------------------

_HB_REQUIRED_HEADINGS = (
    "一句话问题",
    "关键决策",
    "不做",
    "验收一句话",
    "任务依赖概览",
)


def _hb_section_body(text: str, heading: str) -> str:
    """取 `## …heading…` 到下一 `##` 之间的正文（去空白）。"""
    pat = re.compile(rf"^##[^\n]*{re.escape(heading)}[^\n]*\n(.*?)(?=^## |\Z)", re.M | re.S)
    m = pat.search(text)
    return (m.group(1) if m else "").strip()


def _hb_body_empty(body: str) -> bool:
    if not body:
        return True
    # 去掉引用说明；代码围栏保留内侧文本再并入
    cleaned = re.sub(r"^>\s.*$", "", body, flags=re.M)
    fences = re.findall(r"```(?:\w+)?\n?(.*?)```", cleaned, flags=re.S)
    cleaned = re.sub(r"```.*?```", "", cleaned, flags=re.S)
    cleaned = (cleaned + "\n" + "\n".join(fences)).strip()
    if not cleaned:
        return True
    # 去掉表格线后看是否只剩占位符
    compact = re.sub(r"[\s\|\-:`]+", "", cleaned)
    if not compact:
        return True
    if re.fullmatch(r"[<\u2026.…]+", compact):
        return True
    # 典型模板占位整段
    if "<" in cleaned and ">" in cleaned:
        without = re.sub(r"<[^>]+>", "", cleaned).strip()
        if len(re.sub(r"[\s\|\-]+", "", without)) < 4:
            return True
    return False


def check_human_brief(root, cfg, report):
    """模板扫读节 + 活动 change（已有 design）的 human-brief 必填节形状。"""
    problems = []
    lines = []

    def fail(err, why, fix):
        problems.append(f"ERROR: {err}\nWHY: {why}\nFIX: {fix}")

    hb_tpl = os.path.join(root, "templates", "human-brief.md")
    if not os.path.isfile(hb_tpl):
        fail("缺 templates/human-brief.md", "人读摘要无权威形状",
             "恢复 templates/human-brief.md")
    else:
        with open(hb_tpl, encoding="utf-8") as fh:
            t = fh.read()
        miss = [h for h in _HB_REQUIRED_HEADINGS if h not in t]
        if miss:
            fail(f"human-brief 模板缺必填节 {miss}",
                 "G2 形状核对依赖固定节名",
                 "按 templates/human-brief.md 补齐五节")
        else:
            lines.append("human-brief 模板: OK")

    for rel, needle in (
        ("templates/proposal.md", "扫读摘要"),
        ("templates/design.md", "扫读摘要"),
        ("templates/tasks.md", "扫读摘要"),
    ):
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            fail(f"缺 {rel}", "模板扫读节无处复制", f"恢复 {rel}")
            continue
        with open(path, encoding="utf-8") as fh:
            body = fh.read()
        if needle not in body:
            fail(f"{rel} 缺「{needle}」节",
                 "源头文档须可扫读",
                 f"在 {rel} 增加扫读摘要节")
        else:
            lines.append(f"{rel} 扫读节: OK")

    checked = 0
    for change_dir in change_dirs(root):
        name = os.path.basename(change_dir)
        design = os.path.join(change_dir, "design.md")
        if not os.path.isfile(design):
            lines.append(f"活动 change {name}: 尚无 design → 暂不要求 human-brief")
            continue
        checked += 1
        hb = os.path.join(change_dir, "human-brief.md")
        if not os.path.isfile(hb):
            fail(f"{name} 缺 human-brief.md",
                 "Phase 1 与 design 同轮须产人读摘要",
                 "按 templates/human-brief.md 填写 change 根 human-brief.md")
            continue
        with open(hb, encoding="utf-8") as fh:
            text = fh.read()
        before = len(problems)
        for h in _HB_REQUIRED_HEADINGS:
            if h not in text:
                fail(f"{name} human-brief 缺节「{h}」",
                     "形状 fatal：五节齐备",
                     f"补齐「{h}」节")
                continue
            body = _hb_section_body(text, h)
            if _hb_body_empty(body):
                fail(f"{name} human-brief「{h}」为空或仍是占位",
                     "格式上人须能基本读懂（非空实质内容）",
                     f"用非占位短句填写「{h}」")
        if len(problems) == before:
            lines.append(f"活动 change {name} human-brief 形状: OK")

    if checked == 0:
        lines.append("无已进入 design 的活动 change（仅模板核对）")

    lines += problems
    name = "human-brief" if change_dirs(root) else "human-brief-wiring"
    if name.endswith("-wiring"):
        lines.append("无活动 change ⇒ 仅核仓库接线（NOT EVALUATED）")
    report.add(name, FAIL if problems else PASS, lines)


# ---------------------------------------------------------------------------
# 检查：固定斜杠技能（pinned-skills · gstack 式）
# ---------------------------------------------------------------------------


def _expand_home(path: str) -> str:
    return os.path.expanduser(path)


def check_pinned_skills(root, cfg, report):
    """固定斜杠源文件形状 +（若存在）Agent 技能根挂载点。"""
    problems = []
    lines = []

    def fail(err, why, fix):
        problems.append(f"ERROR: {err}\nWHY: {why}\nFIX: {fix}")

    pinned = cfg.get("pinned_slash_skills") or []
    if not pinned:
        fail("invariants 缺 pinned_slash_skills",
             "安装后必须暴露的固定斜杠无机器可读清单",
             "在 scripts/invariants.json 写入 pinned_slash_skills")
        report.add("pinned-skills", FAIL, lines + problems)
        return

    pin_doc = os.path.join(root, "runtime-skills", "PINNED.md")
    if not os.path.isfile(pin_doc):
        fail("缺 runtime-skills/PINNED.md", "人读固定斜杠清单缺失",
             "恢复 runtime-skills/PINNED.md")
    else:
        lines.append("PINNED.md: OK")

    install = os.path.join(root, "scripts", "install-agent-runtime.sh")
    if not os.path.isfile(install):
        fail("缺 install-agent-runtime.sh", "无法把固定斜杠挂到 Agent 工具",
             "恢复 scripts/install-agent-runtime.sh")
    else:
        lines.append("install-agent-runtime.sh: OK")

    for row in pinned:
        slash = row.get("slash", "")
        slug = row.get("slug", "")
        src = row.get("source", "")
        skill_md = os.path.join(root, src, "SKILL.md")
        if not os.path.isfile(skill_md):
            fail(f"缺源技能 {src}/SKILL.md", f"{slash} 无法安装",
                 f"创建 {src}/SKILL.md 且含 disable-model-invocation: true")
            continue
        with open(skill_md, encoding="utf-8") as fh:
            text = fh.read()
        if "disable-model-invocation: true" not in text.replace("'", ""):
            # allow YAML true with spaces
            if not re.search(r"disable-model-invocation:\s*true", text):
                fail(f"{slash} 源缺 disable-model-invocation",
                     "无此标记则斜杠菜单不稳定（对照 gstack / grill-with-docs）",
                     f"在 {src}/SKILL.md frontmatter 加 disable-model-invocation: true")
                continue
        if slash and slash.lstrip("/") not in text and slash not in text:
            # description should mention slash for discoverability
            if f"`{slash}`" not in text and slash not in text:
                fail(f"{slash} 源正文未提及斜杠名",
                     "用户无法从技能描述确认入口",
                     f"在 description 或正文写明 {slash}")
                continue
        lines.append(f"源 {slash} ({slug}): OK")

    # 挂载点：存在则必须齐；全不存在则 SKIP 提示跑安装脚本
    roots = [_expand_home(p) for p in (cfg.get("pinned_skill_roots") or [])]
    existing_roots = [p for p in roots if os.path.isdir(p)]
    if not existing_roots:
        lines.append("挂载点：本机无 Cursor/ZCode 技能根 ⇒ SKIP 挂载核对"
                     "（跑 ./scripts/install-agent-runtime.sh）")
    else:
        for root_skills in existing_roots:
            for row in pinned:
                slug = row["slug"]
                path = os.path.join(root_skills, slug, "SKILL.md")
                if not os.path.isfile(path):
                    fail(f"未挂载 {slug} @ {root_skills}",
                         "工作流已拉到本机但固定斜杠未暴露",
                         "运行 ./scripts/install-agent-runtime.sh")
                else:
                    with open(path, encoding="utf-8") as fh:
                        mt = fh.read()
                    if not re.search(r"disable-model-invocation:\s*true", mt):
                        fail(f"挂载副本 {slug} 缺 disable-model-invocation",
                             path, "重跑 install-agent-runtime.sh")
                    else:
                        lines.append(f"挂载 {slug} @ {root_skills}: OK")

    lines += problems
    report.add("pinned-skills", FAIL if problems else PASS, lines)


# ---------------------------------------------------------------------------
# 检查 5：允许清单法（技能计数漂移扫描）
# ---------------------------------------------------------------------------

FRAGMENT_RE = re.compile(r"\d+\s*个[^\n]{0,20}?技能")


def check_skill_count(root, cfg, report):
    al = cfg["allowlist"]
    allow = set(al["skill_counts"])
    targets = [os.path.join(root, p) for p in al["scan_targets"]]
    if al.get("scan_runtime_copies"):
        targets += [p for p in runtime_copies(cfg) if os.path.isfile(p)]

    checked, offenders = [], []
    for path in targets:
        if not os.path.isfile(path):
            continue
        checked.append(os.path.relpath(path, root) if path.startswith(root) else path)
        with open(path, encoding="utf-8") as fh:
            for lineno, line in enumerate(fh, 1):
                for m in FRAGMENT_RE.finditer(line):
                    frag = m.group(0)
                    if frag not in allow:
                        offenders.append(f"{os.path.basename(path)}:{lineno} 清单外片段 {frag!r}")
    report.add("skill-count", FAIL if offenders else PASS,
               [f"扫描 {len(checked)} 个文件，允许清单 = {sorted(allow)}"] + offenders)


# ---------------------------------------------------------------------------
# 检查 6：规约集结构（Validation Matrix / DoD / R↔V 覆盖差集）
# ---------------------------------------------------------------------------

MATRIX_HEAD = re.compile(r"^## Validation Matrix$", re.M)
DOD_HEAD = re.compile(r"^## Definition of Done$", re.M)
# delta-parity：上游对齐的操作头增量（路线 b）——严格大小写；错拼头给出显式诊断（N1 不静默）
OP_HEAD = re.compile(r"^## (ADDED|MODIFIED|REMOVED) Requirements\s*$", re.M)
BAD_OP_HEAD = re.compile(r"^## (Added|Modified|Removed) Requirements\s*$", re.M)
DELTA_REQ = re.compile(r"^### Requirement:\s*(.+?)\s*$", re.M)
DELTA_SCENARIO = re.compile(r"^#### Scenario:\s*(.+?)\s*$", re.M)
DELTA_TABLE_ROW = re.compile(r"^\s*\|.+\|\s*$")
R_HEAD = re.compile(r"^### R(\d+)", re.M)
ROW_RE = re.compile(r"^(\|\s*V\S+.*\|)\s*$", re.M)


def spec_files(root):
    """共享规约 + 活动 change 的 delta 规约（不含归档；尊重 `--change` 过滤）。"""
    out = []
    shared = os.path.join(root, "openspec", "specs")
    if os.path.isdir(shared):
        for dirpath, _dirnames, filenames in os.walk(shared):
            for name in filenames:
                if name == "spec.md":
                    out.append(os.path.join(dirpath, name))
    for change_dir in change_dirs(root):
        specs_root = os.path.join(change_dir, "specs")
        if not os.path.isdir(specs_root):
            continue
        for dirpath, _dirnames, filenames in os.walk(specs_root):
            for name in filenames:
                if name == "spec.md":
                    out.append(os.path.join(dirpath, name))
    return sorted(out)


def _skip_specs_declared(root, rel):
    """change 的 `.openspec.yaml` 声明 `skip_specs: true` ⇒ 该 change 的增量免检（D3）。

    纯重构/工具/文档类变更零 delta；声明是作者的责任，校验器只认声明。
    """
    parts = rel.replace(os.sep, "/").split("/")
    if "changes" not in parts:
        return False
    i = parts.index("changes")
    if i + 1 >= len(parts) or parts[i + 1] == "archive":
        return False
    decl = os.path.join(root, "openspec", "changes", parts[i + 1], ".openspec.yaml")
    try:
        with open(decl, encoding="utf-8") as fh:
            for raw in fh:
                code = raw.split("#", 1)[0].strip()
                if code.startswith("skip_specs:"):
                    return code.split(":", 1)[1].strip().lower() in ("true", "yes", "1")
    except OSError:
        pass
    return False


def _check_delta_ops(text, rel, problems):
    """操作头增量语法（D1/D2）：每个 Requirement 须 ≥1 Scenario 或 ≥1 V-ID 矩阵行。"""
    heads = list(OP_HEAD.finditer(text))
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        chunk = text[h.end():end]
        reqs = list(DELTA_REQ.finditer(chunk))
        if not reqs:
            problems.append(
                f"{rel}: ## {h.group(1)} Requirements 下没有 ### Requirement: 条目")
            continue
        for j, r in enumerate(reqs):
            r_end = reqs[j + 1].start() if j + 1 < len(reqs) else len(chunk)
            body = chunk[r.end():r_end]
            if h.group(1) == "REMOVED":
                continue  # 删除条目正文可省略（模板约定），不做 D2 检查
            has_scen = bool(DELTA_SCENARIO.search(body))
            has_vid = any("-R" in ln for ln in body.splitlines()
                          if DELTA_TABLE_ROW.match(ln))
            if not has_scen and not has_vid:
                problems.append(
                    f"{rel}: Requirement「{r.group(1)}」无 Scenario 且无 V-ID 行"
                    "（需 ≥1 个 #### Scenario: 或 1 行含 `-R{}-`/`-R<n>-` 的矩阵行）")


def check_specs(root, cfg, report):
    files = spec_files(root)
    if not files:
        report.add("specs", SKIP, ["未找到任何 spec（openspec/specs/ 与 openspec/changes/*/specs/）"])
        return
    problems, checked = [], 0
    delta_count, exempted = 0, []
    for path in files:
        rel = os.path.relpath(path, root)
        checked += 1
        with open(path, encoding="utf-8") as fh:
            text = fh.read()

        # ⓪ 上游对齐分支（delta-parity）：change 内操作头增量走增量语法，不走主规约锚定
        rel_posix = rel.replace(os.sep, "/")
        if "/changes/" in rel_posix and "/archive/" not in rel_posix:
            if _skip_specs_declared(root, rel):
                exempted.append(rel)
                continue
            if BAD_OP_HEAD.search(text):
                # 错拼头即使与合法头混排也必须点名——否则该节内容会被静默漏检（N1）
                problems.append(
                    f"{rel}: 增量头大小写非法（须为 ## ADDED/MODIFIED/REMOVED "
                    "Requirements），已按全篇重写规约诊断——不静默合并")
            if OP_HEAD.search(text):
                _check_delta_ops(text, rel, problems)
                delta_count += 1
                continue

        # ① 章节存在性：行首锚定，各恰好 1 次
        for label, pat in (("Validation Matrix", MATRIX_HEAD), ("Definition of Done", DOD_HEAD)):
            n = len(pat.findall(text))
            if n != 1:
                problems.append(f"{rel}: 行首锚定 `## {label}` 出现 {n} 次（应为 1）")

        # ② 矩阵结构 + ID 方案
        m = MATRIX_HEAD.search(text)
        d = DOD_HEAD.search(text)
        if not (m and d):
            continue
        section = text[m.end():d.start()]
        ids, rows_bad = [], []
        for line in section.split("\n"):
            if not line.startswith("|") or re.match(r"^\|\s*[-:|\s]+\|$", line):
                continue
            if "验证项 ID" in line:
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) != 6:
                rows_bad.append(f"{rel}: 矩阵行 {len(cells)} 列（应 6）：{line.strip()[:60]}…")
                continue
            vid, grade = cells[0], cells[5].strip("`")
            ids.append(vid)
            if grade not in ("fatal", "advisory"):
                rows_bad.append(f"{rel}: {vid} 分级 {grade!r} ∉ {{fatal, advisory}}")
            if "-X-" in vid and grade != "advisory":
                rows_bad.append(f"{rel}: 跨能力核对行 {vid} 必须为 advisory，实为 {grade}")
        problems += rows_bad
        dupes = {i for i in ids if ids.count(i) > 1}
        if dupes:
            problems.append(f"{rel}: 验证项 ID 重复 {sorted(dupes)}")

        # ③ R↔V 覆盖差集（正反向）
        reqs = {int(x) for x in R_HEAD.findall(text)}
        seen = {int(x) for x in re.findall(r"-R(\d+)-", " ".join(ids))}
        only_r = sorted(reqs - seen)
        only_v = sorted(seen - reqs)
        if only_r:
            problems.append(f"{rel}: R↔V 差集非空 —— 无验证行的 Requirement {only_r}")
        if only_v:
            problems.append(f"{rel}: 验证行引用了不存在的 Requirement {only_v}")

    lines = [f"检查 {checked} 份规约（共享 + 各 change delta，不含归档）"]
    if delta_count:
        lines.append(f"· {delta_count} 份为操作头增量（上游对齐语法：每 Requirement ≥1 Scenario 或 V-ID 行）")
    if exempted:
        lines.append(f"· skip_specs 豁免：{', '.join(exempted)}")
    lines += [f"✗ {p}" for p in problems]
    report.add("specs", FAIL if problems else PASS, lines)


# ---------------------------------------------------------------------------
# selftest：量具先自证（good 必须过、bad 必须被抓）
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# 台账（workpad）与报告：把此前只以散文形式存在的判据变成可复跑的核对
#
# 纪律出处：AGENTS.md「证据形态（可复跑优先）」——"凡判据能写成仓库内脚本的，必须写成脚本"。
# 本段不是新增机制：基准哈希的规范化算法已由执行文档逐字给出并标注"可按文复算"，
# "缺基准哈希即门禁不成立"与"缺模式字段的报告不成立"也都已被反复声明，但此前**无任何脚本读台账/报告**。
# 原则与既有子命令一致：只做形态核对，不做语义判断。
# ---------------------------------------------------------------------------

GATE_ROW_RE = re.compile(r"^\|\s*(G[A-Z0-9]+)\s*\|")
GATE_VERDICTS = ("pass", "return", "blocked")
REWORK_MODES = ("微调回流", "推倒重来")
NO_MODE = "—"

REPORT_ENUMS = {
    "qc-report.md": ("pass", "return-to-phase-1", "return-to-phase-0"),
    "review-report.md": ("pass", "return-to-phase-3"),
}
REPORT_REQUIRED_FIELDS = ("结论", "返工模式", "attempt", "被审产物集")


def _cells(line: str):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _field(text: str, name: str):
    """取 `**name**：value` 或 `**name**（说明）：value`；值为反引号包裹时取反引号内首个记号。

    字段名必须是加粗段的完整内容（允许可选括号说明），避免 `**原被审产物集**` 误匹配 `被审产物集`。
    """
    pat = (
        r"\*\*\s*`?" + re.escape(name) + r"`?\s*\*\*"
        r"(?:\s*[（(][^）\n]*[）)])?"
        r"\s*[：:]\s*(.+)"
    )
    m = re.search(pat, text)
    if not m:
        return None
    raw = m.group(1).strip()
    bt = re.match(r"`([^`]+)`", raw)
    return (bt.group(1) if bt else raw).strip()


def change_dirs(root):
    """活动 change 目录（不含归档 —— 归档是只读历史，不纳入核对）。

    已发布（current==S6，osw ship 冻结）的 change 同样只读，不纳入活动核对；
    显式核对单个 change 用 `--change NAME`（state freeze 后 archive 子命令另证）。
    若已 `set_change_filter(name)`，只返回该目录（未命中则空列表）。
    """
    base = os.path.join(root, "openspec", "changes")
    if not os.path.isdir(base):
        return []
    dirs = [os.path.join(base, n) for n in sorted(os.listdir(base))
            if os.path.isdir(os.path.join(base, n)) and n != "archive"
            and n != "acc-closure-fixture"  # harness 验收 fixture（自检种子源），非受审 change
            and not n.startswith(".")]
    if _change_filter is not None:
        dirs = [d for d in dirs if os.path.basename(d) == _change_filter]
    else:
        dirs = [d for d in dirs if not _shipped(d)]
    return dirs


def _shipped(change_dir):
    """已发布冻结 ⇒ 只读，不纳入活动核对。

    判据以**被跟踪的声明**（`.openspec.yaml` 的 `current: S6`）为准；
    `.harness/state.json` 是运行期派生态（`.gitignore` 忽略，不随仓库分发），仅作回退。
    为什么不能只读 `.harness`：新 clone 里它必然缺失 ⇒ 已发布 change 复活成活动
    change ⇒ 再因缺 `status` 级联 presence/human-brief/completion 等红项，
    形成「只有源机器能验过」的不可复现缺陷。

    为什么不用 `status: archived` 判：archived 恰恰是 G5 归档门禁仍需核的对象
    （见 tests/test_gate_binding.py::test_g5_without_release_decision_fails），
    把它当「已发布就跳过」会静默放过缺决策的发布。
    """
    decl = os.path.join(change_dir, ".openspec.yaml")
    if os.path.isfile(decl):
        try:
            text = open(decl, encoding="utf-8").read()
        except OSError:
            text = ""
        if _SHIPPED_DECL_RE.search(text):
            return True
    path = os.path.join(change_dir, ".harness", "state.json")
    if not os.path.isfile(path):
        return False
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh).get("current") == "S6"
    except (OSError, json.JSONDecodeError):
        return False


def load_gate_paths(root):
    """从**配置清单**读取各门禁的被审产物集文件集合（glob）—— 复算基准哈希的前提。

    为什么不用 YAML 库：本脚本的承诺 = **仅标准库、无需安装任何东西**。故只解析本仓库声明的**固定形状**
    （`gates:` → 两空格缩进的门禁 id → 四空格 `paths:` → 六空格 `- <glob>`）。

    为什么不去别处取真值：门禁的被审产物集的**字段形状权威落点 = 配置清单**。把它另存一份（例如放进
    invariants.json）会造出**第二定义点**，与 doc-config-governance 的单一所有权直接冲突。

    安全的失败模式：形状不符或未声明 ⇒ 该项按"**未声明**"处理（报"不可复算"），**不判失败**。
    """
    path = os.path.join(root, "openspec", "config.yaml")
    if not os.path.isfile(path):
        return {}
    out, in_gates, cur, in_paths = {}, False, None, False
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            if re.match(r"^gates:\s*$", line):
                in_gates, cur, in_paths = True, None, False
                continue
            if in_gates and re.match(r"^\S", line):        # 回到顶层键 ⇒ gates 段结束
                break
            if not in_gates:
                continue
            m = re.match(r"^  ([A-Za-z0-9_]+):\s*$", line)  # 门禁 id
            if m:
                cur, in_paths = m.group(1), False
                out.setdefault(cur, [])
                continue
            if cur and re.match(r"^    paths:\s*$", line):
                in_paths = True
                continue
            if cur and in_paths:
                m = re.match(r"^      -\s*(\S+)\s*$", line)
                if m:
                    out[cur].append(m.group(1))
                else:
                    in_paths = False
    return {k: v for k, v in out.items() if v}


def _change_rel(root, name):
    """Resolve an active change or its dated archive directory."""
    active = os.path.join("openspec", "changes", name)
    archived = os.path.join("openspec", "changes", "archive", name)
    if (not os.path.isdir(os.path.join(root, active))
            and os.path.isdir(os.path.join(root, archived))):
        return archived
    return active


def _contract_landing_files(root, name):
    """解析契约『落地文件集』，使 G3/G4 从不可复算变为可复算。"""
    contract = os.path.join(root, _change_rel(root, name), "execution-contract.md")
    if not os.path.isfile(contract):
        return None
    files, in_landing = [], False
    for raw in open(contract, encoding="utf-8"):
        s = raw.strip()
        if "落地文件集" in s:
            in_landing = True
            continue
        if not in_landing:
            continue
        if s.startswith("## ") or s.startswith("- **") or (s and not s.startswith("- ")):
            in_landing = False
            continue
        m = re.search(r"`([^`]+)`", s)
        if m:
            files.append(m.group(1).strip())
    out = sorted({f for f in files if f})
    return out or None


def _expand_landing_paths(root, name, landing):
    """契约落地路径 → 真实文件相对路径；展开 `*`/`**` glob，丢弃非文件字面量。"""
    if not landing:
        return []
    out = set()
    for raw in landing:
        pat = raw.replace("{name}", name)
        if any(ch in pat for ch in "*?["):
            for h in glob.glob(os.path.join(root, pat), recursive=True):
                if os.path.isfile(h):
                    out.add(os.path.relpath(h, root))
            continue
        abs_p = os.path.join(root, pat)
        if os.path.isfile(abs_p):
            out.add(os.path.relpath(abs_p, root))
    return sorted(out)


_BUILD_NOISE = ("__pycache__/", ".pytest_cache/", ".mypy_cache/", ".ruff_cache/")


def _is_build_artifact(rel):
    """路径是否属于构建/缓存产物（不参与被审产物集与哈希）。"""
    norm = rel.replace(os.sep, "/")
    if any(part in norm for part in _BUILD_NOISE):
        return True
    return norm.endswith((".pyc", ".pyo", ".DS_Store", ".swp"))


def gate_files(gate_paths, gate_id, name, root):
    """按该门禁声明的 glob 展开被审产物集。

    G3：配置 paths 并集 + 契约落地文件集；**永不**含 workpad.md。
    G4：无 paths 时仍仅用契约落地（不变）。
    """
    pats = gate_paths.get(gate_id)
    landing = _contract_landing_files(root, name) if gate_id in ("G3", "G4") else None
    landing_files = _expand_landing_paths(root, name, landing) if landing else []

    def _drop_workpad(rels):
        return [r for r in rels
                if os.path.basename(r) != "workpad.md"]

    if not pats:
        if gate_id in ("G3", "G4"):
            if not landing_files and landing is None:
                return None
            return _drop_workpad(landing_files) or None if gate_id == "G3" else (landing_files or None)
        return None

    base = _change_rel(root, name)
    hits = []
    for pat in pats:
        resolved = pat.replace("openspec/changes/{name}", base).replace("{name}", name)
        hits.extend(glob.glob(os.path.join(root, resolved), recursive=True))
    rels = sorted(os.path.relpath(h, root) for h in hits if os.path.isfile(h))
    # 构建产物不是「被审产物」：一份 __pycache__/*.pyc 就能让归档哈希对不上，
    # 而这种噪声由 .gitignore 掩盖，git status 看不出来（真实踩过，见 2026-12-21 归档回归）。
    rels = [r for r in rels if not _is_build_artifact(r)]

    if gate_id == "G3":
        union = set(rels)
        union.update(landing_files)
        out = _drop_workpad(sorted(union))
        return out or None
    if gate_id == "G5":
        # The workpad is the single authoritative state, not archive content;
        # including it would make the G5 hash depend on the row recording it.
        return _drop_workpad(rels) or None

    return rels or None


def check_workpad(root, cfg, report):
    """台账核对：字段齐备 / 哈希复算（drift）/ mode 与结论一致 / attempt 语义 / 时间戳单调不减。"""
    check_gate_binding(root, cfg, report)
    problems, notes, checked, unrecomputable = [], [], 0, []
    gate_paths = load_gate_paths(root)
    pads = [os.path.join(d, "workpad.md") for d in change_dirs(root)]
    pads = [p for p in pads if os.path.isfile(p)]
    if not pads:
        report.add("workpad", SKIP, ["未找到活动 change 的台账（workpad.md）"])
        return

    for pad in pads:
        name = os.path.basename(os.path.dirname(pad))
        rel_pad = os.path.relpath(pad, root)
        rows = []
        with open(pad, encoding="utf-8") as fh:
            for ln in fh:
                if GATE_ROW_RE.match(ln):
                    rows.append(ln.rstrip("\n"))
        if not rows:
            notes.append(f"{rel_pad}：无门禁记录行（尚未过门禁）")
            continue
        # 同一门禁可有多行（重过门禁 ⇒ 追加新行，历史行保留供追溯）。
        # 只有**每个门禁的最新一行**是当前生效的基准；历史行不复算（否则重过后历史行会被永久误报为 drift）。
        latest = {}
        for i, ln in enumerate(rows):
            g = _cells(ln)[0]
            latest[g] = i
        prev_ts = None
        for i, ln in enumerate(rows):
            cells = _cells(ln)
            checked += 1
            if len(cells) < 7:
                problems.append(f"{rel_pad}：门禁记录行字段不足 7 列 —— {ln}")
                continue
            gate, _audited, recorded, verdict, mode, attempt, ts = cells[:7]
            # ⑥ 独立验证位（completion-verification R2）：必填列 verified ∈ {true,false}；pass 行必须 true
            if len(cells) < 8:
                problems.append(f"{rel_pad}：{gate} 缺 `verified` 列（独立验证位）⇒ 该行无效")
            else:
                vflag = cells[7].strip().lower()
                if vflag not in ("true", "false"):
                    problems.append(f"{rel_pad}：{gate} 的 `verified` 取值越域 {cells[7]!r}（允许 true / false）")
                elif verdict == "pass" and vflag != "true":
                    problems.append(f"{rel_pad}：{gate} 结论为 pass 但 `verified != true` ⇒ 该门禁不成立（五门未全部核对）")
            superseded = latest.get(gate) != i
            if superseded:
                notes.append(f"{gate}（{rel_pad}）：历史行（已被同门禁的后续行取代）⇒ 不复算哈希")
            # ① 字段齐备（空值即缺）
            if not recorded or recorded.upper() == "PENDING":
                problems.append(f"{rel_pad}：{gate} 的 baseline-hash 为空/未写 ⇒ 该门禁不成立")
            if not ts or ts.upper() == "PENDING":
                problems.append(f"{rel_pad}：{gate} 的时间戳为空/未写")
            # ③ 结论取值域 + mode 一致性
            if verdict not in GATE_VERDICTS:
                problems.append(f"{rel_pad}：{gate} 结论取值越域 {verdict!r}（允许 {list(GATE_VERDICTS)}）")
            elif verdict == "return" and mode not in REWORK_MODES:
                problems.append(f"{rel_pad}：{gate} 结论为 return 但返工模式无效 {mode!r}（缺模式字段的报告不成立）")
            elif verdict == "pass" and mode != NO_MODE:
                problems.append(f"{rel_pad}：{gate} 结论为 pass 但 mode 非 {NO_MODE}（{mode!r}）")
            # ④ attempt 语义
            if not re.fullmatch(r"\d+", attempt):
                problems.append(f"{rel_pad}：{gate} 的 attempt 非整数 {attempt!r}")
            # ⑤ 时间戳单调不减
            t = None
            for fmt in ("%Y-%m-%dT%H:%M%z", "%Y-%m-%dT%H:%M:%S%z"):
                try:
                    t = datetime.strptime(ts, fmt)
                    break
                except ValueError:
                    continue
            if t is None:
                problems.append(f"{rel_pad}：{gate} 的时间戳不可解析 {ts!r}（期望 ISO 8601 带时区）")
            if t is not None and prev_ts is not None and t < prev_ts:
                problems.append(f"{rel_pad}：{gate} 的时间戳较前行回退（{ts} < {prev_ts:%Y-%m-%dT%H:%M%z}）")
            if t is not None:
                prev_ts = t
            # ② 哈希复算（复算的前提 = 配置清单为该门禁声明了文件集合）
            if superseded:
                continue
            if verdict != "pass":
                notes.append(f"{gate}（{rel_pad}）：结论={verdict} ⇒ 未建立基准，不复算哈希")
                continue
            files = gate_files(gate_paths, gate, name, root)
            if files is None:
                unrecomputable.append(f"{gate}（{rel_pad}）")
                continue
            expect = aggregate(files, root)
            if recorded and recorded != expect:
                problems.append(
                    f"{rel_pad}：{gate} 复算哈希不一致 —— 台账 {recorded} ≠ 复算 {expect}"
                    f" ⇒ drift（被审产物集在门禁通过后被改动）")

    lines = [f"核对 {checked} 行门禁记录（{len(pads)} 份台账）"]
    if unrecomputable:
        lines.append(f"不可复算（配置清单未声明文件集合，按语义如实报告，不判失败）：{'、'.join(unrecomputable)}")
    lines += notes + problems
    report.add("workpad", FAIL if problems else PASS, lines)


def check_reports(root, cfg, report):
    """报告形状核对：头部字段齐备 / 结论取值域 / return 时返工模式必填 / 被审产物集非空。

    R3：活动 change 已有 design.md 却零份质检/审查报告 ⇒ FAIL（非 SKIP）。
    全仓无 design 且无报告 ⇒ SKIP 允许。
    """
    problems, notes, checked = [], [], 0
    found = []
    designs = []
    for d in change_dirs(root):
        if os.path.isfile(os.path.join(d, "design.md")):
            designs.append(d)
        for fname in REPORT_ENUMS:
            p = os.path.join(d, fname)
            if os.path.isfile(p):
                found.append(p)
    if not found:
        if designs:
            names = ", ".join(os.path.basename(d) for d in designs)
            report.add("reports", FAIL, [
                f"活动 change 有 design.md 但未找到质检/审查报告（{names}）"
                " ⇒ 缺必需证据不得放行（R3）"])
        else:
            report.add("reports", SKIP, ["未找到活动 change 的质检/审查报告"])
        return

    for p in found:
        fname = os.path.basename(p)
        enum = REPORT_ENUMS[fname]
        rel = os.path.relpath(p, root)
        checked += 1
        with open(p, encoding="utf-8") as fh:
            text = fh.read()
        missing = [f for f in REPORT_REQUIRED_FIELDS if not _field(text, f)]
        if missing:
            problems.append(f"{rel}：头部字段缺失/为空 {missing} ⇒ 报告不成立"
                            f"（唯一后续动作 = 按 return 等价处置并计入 attempt）")
            continue
        verdict = _field(text, "结论")
        review_mode = _field(text, "review_mode")
        if review_mode == "delegated-no-memory-subagent":
            missing_delegation = [f for f in
                                  ("delegation_decision", "context_inheritance", "shared_inputs")
                                  if not _field(text, f)]
            if missing_delegation:
                problems.append(
                    f"{rel}：delegated 审核缺字段 {missing_delegation} ⇒ 报告不成立")
            if (_field(text, "context_inheritance") or "").lower() != "none":
                problems.append(f"{rel}：delegated 审核 context_inheritance 必须为 none")
        if verdict not in enum:
            problems.append(f"{rel}：结论取值越域 {verdict!r}（允许 {list(enum)}）")
        if verdict and verdict.startswith("return"):
            if _field(text, "返工模式") not in REWORK_MODES:
                problems.append(f"{rel}：结论为 return 但返工模式无效 ⇒ 报告不成立")
        if not _field(text, "被审产物集"):
            problems.append(f"{rel}：被审产物集为空 ⇒ 报告不成立")
        if fname == "review-report.md" and "Architecture & Risk" in text:
            iso = re.search(r"(?im)^.*(隔离状态|isolation).*$", text)
            if iso is None:
                problems.append(f"{rel}：Architecture & Risk 轴缺隔离状态声明")
            elif re.search(r"未独立|not independent|degraded|降级|\b否\b", iso.group(0), re.I):
                notes.append(f"{rel}：第三轴未独立（已显式降级）——不得据本报告宣称独立验证")

    lines = [f"核对 {checked} 份报告（{len(found)} 份命中）"] + notes + problems
    report.add("reports", FAIL if problems else PASS, lines)



# ---------------------------------------------------------------------------
# 检查 9：范围闭包（源材料 -> 范围）
#
# 本检查的存在理由：只声明"可机械核对"而不脚本化，就是复现它所诊断的缺陷本身。
# 真值全部取自被审变更**自己的产物**（提案的清单节与映射表节），不硬编码任何源材料路径
# —— 因为源材料可能位于仓库之外。原则与既有子命令一致：只做形态与集合核对，不做语义判断。
# ---------------------------------------------------------------------------

MANIFEST_HEAD = "源材料条目清单"        # 清单节标题（行首锚定用常量拼，避免与正文说明混淆）
MAPPING_HEAD = "全量映射表"
STATE_DELIVERED, STATE_OOS, STATE_INSCOPE = "已交付", "显式范围外", "本次纳入"
UPGRADE_MARKERS = ("升级", "已知边界", "显式裁决请求")
FAKE_COVERAGE = ("已由判据覆盖", "已由闭包判据覆盖", "该风险已覆盖", "已被判据覆盖")
_CHANGE_RE = re.compile(r"`([a-z][a-z0-9]*(?:-[a-z0-9]+)+)`")
_ITEM_RE = re.compile(r"\b(T\d+|V\d+-R\d+-\d+)\b")
_ID_ANY = re.compile(r"\b([A-Z]\d+[a-z]?|L-\d+)\b")


def _section(text, keyword, next_prefix="##"):
    """取以 `### ...<keyword>...` 开头的节内容（到下一个同级或更高级标题为止）。"""
    lines = text.split("\n")
    start = None
    for i, l in enumerate(lines):
        if l.startswith("### ") and keyword in l:
            start = i + 1
            break
    if start is None:
        return None
    out = []
    for l in lines[start:]:
        if l.startswith("##") or (l.startswith("### ") and keyword not in l):
            break
        out.append(l)
    return "\n".join(out)


def _manifest_ids(text):
    """清单条目 = 以 `- `<ID>`：` 开头的行，只取行首那个 ID。

    缺陷修复记录：初版对整个节做 findall，把**条目内容里提到**的其它大写编号（例如某条源
    条目的标题里含门禁编号）也当成了源条目 ⇒ 双向差集出现假"静默丢失"。改为**行首锚定**。
    """
    sec = _section(text, MANIFEST_HEAD)
    if sec is None:
        return None
    ids = set()
    for l in sec.split("\n"):
        m = re.match(r"^\s*-\s*`([A-Z]\d+[a-z]?|L-\d+)`", l)
        if m:
            ids.add(m.group(1))
    return ids


def _mapping_rows(text):
    sec = _section(text, MAPPING_HEAD)
    if sec is None:
        return None
    rows = []
    for l in sec.split("\n"):
        if not l.startswith("|") or l.startswith("|---") or "源条目" in l.split("|")[1:2]:
            continue
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if len(cells) >= 4 and _ID_ANY.fullmatch(cells[0]):
            rows.append({"id": cells[0], "body": cells[2], "where": cells[3]})
    return rows or None


def all_proposals(root):
    """全部提案（含归档 —— R1d 的推迟计数必须跨 change，归档不能漏）。"""
    out = []
    base = os.path.join(root, "openspec", "changes")
    for dirpath, dirnames, filenames in os.walk(base):
        for fn in filenames:
            if fn == "proposal.md":
                out.append(os.path.join(dirpath, fn))
    return sorted(out)


def check_scope(root, cfg, report):
    """R1a–R1e：闭包判定 / 叶子粒度 / 交付核对 / 推迟升级 / 原理上限登记。"""
    problems, notes, audited = [], [], 0
    all_props = all_proposals(root)
    # 跨 change 的"范围外"计数（R1d 的输入）—— 必须跨全部提案（含归档）
    oos_count = {}
    for p in all_props:
        with open(p, encoding="utf-8") as fh:
            rows = _mapping_rows(fh.read())
        for r in (rows or []):
            if STATE_OOS in r["body"]:
                oos_count[r["id"]] = oos_count.get(r["id"], 0) + 1

    # 审计范围按活动 change 过滤（R6 作用域隔离）；无活动 change ⇒ 空集 ⇒ SKIP。
    active = {os.path.abspath(d) for d in change_dirs(root)}
    props = [p for p in all_props
             if os.path.abspath(os.path.dirname(p)) in active]

    for p in props:
        rel = os.path.relpath(p, root)
        with open(p, encoding="utf-8") as fh:
            text = fh.read()
        man, rows = _manifest_ids(text), _mapping_rows(text)
        if man is None and rows is None:
            continue                      # 未声明外部范围权威 ⇒ 本条不适用
        if man is None or not man:
            problems.append(f"{rel}：有范围表但**源条目清单缺失或为空** ⇒ 闭包左集合不可得（R1a）")
            continue
        if rows is None:
            problems.append(f"{rel}：有源条目清单但**范围表缺失或为空** ⇒ 右集合不可得（R1a）")
            continue
        audited += 1
        got = {r["id"] for r in rows}
        # R1a 双向差集
        lost, invented = sorted(man - got), sorted(got - man)
        if lost:
            problems.append(f"{rel}：**静默丢失** {len(lost)} 条 —— 源材料有而范围表无：{lost}（R1a）")
        for i in invented:
            parent = re.fullmatch(r"([A-Z]\d+)[a-z]", i)
            if not (parent and parent.group(1) in man):
                problems.append(f"{rel}：**凭空新增/无父编号** `{i}` —— 既不在源清单、也不是清单内条目的子项（R1b）")
        # 叶子粒度：子项必须在范围表内独立成行（不得只在父项行内以散文描述拆分）
        for r in rows:
            if "拆" in r["where"] and r["id"] in man:
                notes.append(f"{rel}：`{r['id']}` 的落点提到拆分 —— 请确认子项已独立编号成行（R1b 需人工复核）")
        # R1c 交付核对
        for r in rows:
            if STATE_DELIVERED in r["body"]:
                if not (_CHANGE_RE.search(r["where"]) and _ITEM_RE.search(r["where"])):
                    problems.append(f"{rel}：`{r['id']}` 标为已交付但**落点缺 change 名或编号** ⇒ 自述不可核对：{r['where'][:60]!r}（R1c）")
        # R1d 推迟升级（源条目 + 遗留项 L-<n>）
        for r in rows:
            if STATE_OOS in r["body"]:
                n = oos_count.get(r["id"], 0)
                upgraded = any(m in r["where"] for m in UPGRADE_MARKERS)
                if n >= 2 and not upgraded:
                    problems.append(f"{rel}：`{r['id']}` 已被标范围外 **{n} 次**且**无升级标记** ⇒ 不得再标范围外，须升级为显式裁决请求或已知边界（R1d）")
        # R1e 原理上限登记 + 禁止伪装
        if "输入不可枚举" not in text or "源材料自身不完整" not in text:
            problems.append(f"{rel}：**两条原理上限未显式登记**（须同时出现「输入不可枚举」与「源材料自身不完整」及其触发条件）（R1e）")
        # 自指防护：判据自身必须引用被禁形态才能描述它 ⇒ 排除处于禁令语境中的出现
        fake = []
        for k in FAKE_COVERAGE:
            for m in re.finditer(re.escape(k), text):
                window = text[max(0, m.start() - 30):m.start()]
                if not any(x in window for x in ("不得", "禁止", "非")):
                    fake.append(k); break
        if fake:
            problems.append(f"{rel}：出现**把原理上限伪装为已覆盖**的表述 {fake} ⇒ 把未知的未知伪装成已覆盖（R1e）")

    if audited == 0 and not problems:
        report.add("scope", NA, ["无声明外部范围权威的活动变更 ⇒ 本条设计性不适用"])
        return
    lines = [f"核对 {audited} 份提案的闭包（跨 {len(all_props)} 份提案统计推迟次数）"] + notes + problems
    report.add("scope", FAIL if problems else PASS, lines)



# ---------------------------------------------------------------------------
# 检查 10：命令表完整性（判据可达性的入口 ①）
#
# 存在理由：判据做齐"规则层 + 校验器 + 规约"三层，仍可能一次也不被执行 ——
# 因为没人被告知去跑它。实证：两个 change 都写了"接入入口"的 ticket，却都没接进命令表，
# 且没有任何判据核对接线 ⇒ 同一缺陷类复发两次。本检查把"接线"变成机械判据。
#
# 关键设计：左集合**动态提取**（取自本模块的子命令清单），不得硬编码 ——
# 硬编码会使本判据在新增子命令时漏检（它比的仍是旧清单）。
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# 架构工作检查（sdd-architecture-work）
# ---------------------------------------------------------------------------

ARCH_CANDIDATE_RE = re.compile(r"^## .*(候选方案|Candidate Options)", re.M)
ARCH_QAS_RE = re.compile(r"^## .*(质量属性|Quality Attribute|\bQAS\b)", re.M)
ARCH_W0_RE = re.compile(r"^## .*(Walking Skeleton|走通骨架|\bW0\b)", re.M)
ARCH_CROSS_SEAM_RE = re.compile(r"跨\s*seam|跨进程|新中间件|新基础设施|部署拓扑", re.I)


def _section_after(pattern, text):
    m = pattern.search(text)
    if not m:
        return None
    tail = text[m.end():]
    n = re.search(r"^## ", tail, re.M)
    return tail[: n.start()] if n else tail


def _table_data_rows(section):
    rows = []
    for ln in section.splitlines():
        s = ln.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if not cells or all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
            continue
        if cells[0] in ("候选", "QAS", "QAS ID", "选项", "方案", "决策", "字段"):
            continue
        rows.append(cells)
    return rows


def check_architecture(root, cfg, report):
    designs = [os.path.join(d, "design.md") for d in change_dirs(root)
               if os.path.isfile(os.path.join(d, "design.md"))]
    if not designs:
        report.add("architecture", SKIP, ["未找到活动 change 的 design.md"])
        return
    problems, notes, checked = [], [], 0
    legacy_allow = set(cfg.get("architecture_legacy_allow", []))
    for path in designs:
        rel = os.path.relpath(path, root)
        name = os.path.basename(os.path.dirname(path))
        if name in legacy_allow:
            notes.append(f"{rel}：既有 change 豁免（触发条件 = 下次修改 design.md 时补齐）")
            continue
        text = open(path, encoding="utf-8").read()
        checked += 1

        cand = _section_after(ARCH_CANDIDATE_RE, text)
        if cand is None:
            problems.append(f"{rel}：缺「候选方案与取舍」章节（至少两个候选 + 决策因素 + 可逆性 + 否决理由 + 改选触发）")
        else:
            rows = [r for r in _table_data_rows(cand) if len(r) >= 3 and not any("<" in c for c in r)]
            if len(rows) < 2:
                problems.append(f"{rel}：候选方案不足两个（非占位数据行 {len(rows)} 行）")

        qas = _section_after(ARCH_QAS_RE, text)
        if qas is None:
            problems.append(f"{rel}：缺「质量属性 / QAS」章节（刺激 / 响应 / 度量 / 机制 / fitness check）")
        else:
            rows = [r for r in _table_data_rows(qas) if len(r) >= 3 and not any("<" in c for c in r)]
            if not rows:
                problems.append(f"{rel}：质量属性章节无可解析的数据行")
            else:
                for i, row in enumerate(rows, 1):
                    check = row[-1].strip()
                    if not check or check in ("—", "-"):
                        problems.append(f"{rel}：QAS 第 {i} 行缺 fitness check")
                        continue
                    if check.upper().startswith("N/A"):
                        if "理由" not in check:
                            problems.append(f"{rel}：QAS 第 {i} 行 N/A 缺理由")
                        continue
                    if not re.search(r"`|fitness|verify|test|grep|mvn|python|java|curl|assert|检查|验证|断言|单测|基准|指标|spike", check, re.I):
                        problems.append(f"{rel}：QAS 第 {i} 行的 fitness check 不可执行（需命令/测试/指标/断言）")

        adr_dir = os.path.join(root, "docs", "adr")
        if os.path.isdir(adr_dir):
            adrs = [p for p in glob.glob(os.path.join(adr_dir, "*.md"))
                    if os.path.basename(p) not in ("INDEX.md", "0000-template.md")]
            if adrs and not os.path.isfile(os.path.join(adr_dir, "INDEX.md")):
                problems.append("docs/adr/ 有 ADR 但缺 INDEX.md")
            for adr in adrs:
                atext = open(adr, encoding="utf-8").read()
                arel = os.path.relpath(adr, root)
                # 接受：## Status / - Status: / YAML frontmatter status:
                has_status = (
                    re.search(r"^##\s+(Status|状态)\s*$", atext, re.M)
                    or re.search(r"^[-*]\s*(\*\*)?(Status|状态)(\*\*)?\s*[:：]", atext, re.M)
                    or re.search(r"(?m)^---\s*\n(?:.*\n)*?status\s*:\s*\S+", atext)
                )
                if not has_status:
                    problems.append(f"{arel}：ADR 缺 Status/状态 段")
                if re.search(r"^##\s+(Options Considered|候选方案)\s*$", atext, re.M):
                    for label, pat in {
                        "Decision Factors": r"^##\s+(Decision Factors|决策因素)\s*$",
                        "Consequences": r"^##\s+(Consequences|后果)\s*$",
                        "Revisit Triggers": r"^##\s+(Revisit Triggers|复评触发)\s*$",
                    }.items():
                        if not re.search(pat, atext, re.M):
                            problems.append(f"{arel}：架构关键 ADR 缺 {label}")

        if ARCH_CROSS_SEAM_RE.search(text) and _section_after(ARCH_W0_RE, text) is None:
            problems.append(f"{rel}：设计声明跨 seam/跨进程/新基础设施，但缺 W0 走通骨架（或显式 N/A）")

    lines = [f"核对 {checked} 份活动 design.md"] + notes
    report.add("architecture", FAIL if problems else PASS, lines + problems)


# 整格（或命令格）以「人工对照/检查」冒充 fitness 才算违规；叙述「禁止人工对照」不算。
FIT_MANUAL_RE = re.compile(
    r"^(?:仅)?人工(对照|检查|核对)\b|^(?:only\s+)?manual\s*(check|review)\b",
    re.I,
)
FIT_CMD_RE = re.compile(r"`([^`]+)`|(?:codegraph|verify\.py|python3|pytest|mvn|npm|curl|rg\b|grep\b)\b", re.I)
FIT_WHOLE_NA_RE = re.compile(r"^-\s*\[[xX]\]\s*本 change 适用整表 N/A", re.M)
ADR_FILE_RE = re.compile(r"ADR-?(\d{4})", re.I)
FIT_PRINT_FAKE_RE = re.compile(
    r"""python3?\s+-c\s+['\"].*?\bprint\s*\(""",
    re.I | re.S,
)
FIT_SELF_REF_RE = re.compile(r"verify\.py\s+architecture-fitness\b", re.I)
FIT_POINTER_RE = re.compile(
    r"(evidence/|verify-|scripts/|templates/|docs/|openspec/|\.md\b|PASS=|FAIL=|exit=|✅|❌)",
    re.I,
)
FIT_TOY_SUMMARY_RE = re.compile(
    r"^[`'\"]?(seam-ok|adr-shape-ok|review-tpl-ok|ok|1)[`'\"]?$",
    re.I,
)


def _fit_extract_cmd(cell):
    m = re.search(r"`([^`]+)`", cell or "")
    return (m.group(1) if m else (cell or "")).strip()


def _fit_cmd_problems(label, cmd_cell):
    out = []
    cmd = _fit_extract_cmd(cmd_cell)
    if not cmd or cmd in ("—", "-"):
        out.append(f"{label}：缺可执行命令")
        return out
    if FIT_MANUAL_RE.search(cmd):
        out.append(f"{label}：命令为人工对照/检查（禁止）")
    if FIT_PRINT_FAKE_RE.search(cmd) or FIT_PRINT_FAKE_RE.search(cmd_cell or ""):
        out.append(f"{label}：禁止 python3 -c print(...) 占位证据")
    if FIT_SELF_REF_RE.search(cmd) or FIT_SELF_REF_RE.search(cmd_cell or ""):
        out.append(f"{label}：禁止命令自指 verify.py architecture-fitness")
    if not FIT_CMD_RE.search(cmd_cell or cmd):
        out.append(f"{label}：缺可执行命令（反引号命令或已声明工具）")
    return out


def _fit_pointer_problems(label, evid_cell, summary_cell=None):
    out = []
    evid = (evid_cell or "").strip()
    summary = (summary_cell or "").strip()
    blob = f"{evid} {summary}".strip()
    if not evid or evid in ("—", "-"):
        out.append(f"{label}：缺结果证据指针")
        return out
    if FIT_TOY_SUMMARY_RE.match(evid) or (summary and FIT_TOY_SUMMARY_RE.match(summary)):
        out.append(f"{label}：证据摘要不得仅为手写占位串（如 seam-ok）")
    if not FIT_POINTER_RE.search(blob):
        out.append(f"{label}：证据须指向文件路径或可复跑输出（evidence/、PASS=/FAIL=、.md 等）")
    return out


def _fit_data_rows(section, min_cols=3):
    """跳过表头行（ID/QAS/Seam/引用 ADR）。"""
    skip = {"id", "qas", "seam", "引用 adr", "引用adr"}
    out = []
    for r in _table_data_rows(section or ""):
        if len(r) < min_cols:
            continue
        if any("<" in c for c in r[:min(4, len(r))]):
            continue
        head = r[0].strip().lower().replace(" ", "")
        if head in skip or head.startswith("引用"):
            continue
        out.append(r)
    return out


def _fit_has_triggers(design_text, fitness_text):
    qas = _section_after(ARCH_QAS_RE, design_text) or ""
    for row in _table_data_rows(qas):
        if len(row) < 2 or any("<" in c for c in row):
            continue
        cell = row[-1].strip()
        if cell.upper().startswith("N/A"):
            continue
        return True
    seams = _section_after(re.compile(r"^##\s+4\.\s*Seams\b|^##\s+Seams\b", re.M), design_text) or ""
    for row in _table_data_rows(seams):
        if len(row) >= 1 and row[0].strip() and "<" not in row[0]:
            return True
    if fitness_text and ADR_FILE_RE.search(fitness_text):
        return True
    return False


def check_architecture_fitness(root, cfg, report):
    """架构适应度表：§1 约束 / §2 QAS / §3 Seam / §4 ADR；拒假证据；默认 advisory。"""
    dirs = change_dirs(root)
    if not dirs:
        report.add("architecture-fitness", SKIP, ["未找到活动 change"])
        return
    problems, notes, checked = [], [], 0
    for d in dirs:
        name = os.path.basename(d)
        rel_fit = f"openspec/changes/{name}/architecture-fitness.md"
        fit_path = os.path.join(root, rel_fit)
        design_path = os.path.join(d, "design.md")
        design_text = open(design_path, encoding="utf-8").read() if os.path.isfile(design_path) else ""
        fitness_text = open(fit_path, encoding="utf-8").read() if os.path.isfile(fit_path) else ""
        triggers = _fit_has_triggers(design_text, fitness_text)
        checked += 1

        if not os.path.isfile(fit_path):
            if triggers:
                problems.append(f"{rel_fit}：design 有高优 QAS/Seam 触发但缺 architecture-fitness.md")
            else:
                notes.append(f"{name}：无触发项且无适应度文件 ⇒ 跳过")
            continue

        whole_na = bool(FIT_WHOLE_NA_RE.search(fitness_text))
        if whole_na and triggers:
            problems.append(f"{rel_fit}：存在触发项却勾选整表 N/A（仅无触发时允许）")
            continue
        if whole_na and not triggers:
            notes.append(f"{rel_fit}：整表 N/A（无触发）合法")
            continue

        csec = _section_after(re.compile(r"^##\s+1\.\s*架构约束", re.M), fitness_text)
        if csec is None:
            problems.append(f"{rel_fit}：缺「## 1. 架构约束」节")
        else:
            crows = _fit_data_rows(csec, 4)
            if not crows:
                problems.append(f"{rel_fit}：§1 架构约束无数据行")
            for row in crows:
                cid = row[0].strip()
                cmd_cell = row[3].strip() if len(row) > 3 else ""
                freq = row[4].strip() if len(row) > 4 else ""
                label = f"{rel_fit}：约束 {cid}"
                problems.extend(_fit_cmd_problems(label, cmd_cell))
                if not freq or freq in ("—", "-"):
                    problems.append(f"{label}：缺频率")

        qsec = _section_after(re.compile(r"^##\s+2\.\s*QAS fitness", re.M), fitness_text)
        if qsec is None:
            qsec = _section_after(re.compile(r"^##\s+.*QAS fitness", re.M), fitness_text)
        qrows = _fit_data_rows(qsec, 3)
        design_qas = _section_after(ARCH_QAS_RE, design_text) or ""
        design_hi = []
        for row in _table_data_rows(design_qas):
            if len(row) < 6 or any("<" in c for c in row):
                continue
            cell = row[-1].strip()
            if cell.upper().startswith("N/A"):
                continue
            design_hi.append((row[0].strip(), cell))
            if FIT_MANUAL_RE.search(cell):
                problems.append(f"{name}/design.md：高优 {row[0].strip()} fitness 为人工对照/检查（禁止）")
            if FIT_PRINT_FAKE_RE.search(cell) or FIT_SELF_REF_RE.search(cell):
                problems.append(
                    f"{name}/design.md：高优 {row[0].strip()} fitness 为占位 print 或自指 architecture-fitness"
                )
        if design_hi and not qrows:
            problems.append(f"{rel_fit}：design 有高优 QAS 但 §2 QAS fitness 无数据行")
        for row in qrows:
            qid, cmd, thresh = row[0].strip(), row[1].strip(), row[2].strip()
            label = f"{rel_fit}：{qid}"
            if FIT_MANUAL_RE.search(thresh or ""):
                problems.append(f"{label}：断言含人工对照（禁止）")
            problems.extend(_fit_cmd_problems(label, cmd))
            if not thresh or thresh in ("—", "-"):
                problems.append(f"{label}：缺频率/断言")
            evid = row[3].strip() if len(row) > 3 else ""
            problems.extend(_fit_pointer_problems(label, evid))

        ssec = _section_after(re.compile(r"^##\s+3\.\s*Seam", re.M), fitness_text)
        srows = _fit_data_rows(ssec, 3)
        for row in srows:
            sid = row[0].strip()
            trig = row[1].strip() if len(row) > 1 else ""
            cmd = row[2].strip() if len(row) > 2 else ""
            out = row[3].strip() if len(row) > 3 else ""
            na = row[4].strip() if len(row) > 4 else ""
            label = f"{rel_fit}：Seam {sid}"
            if trig.upper().startswith("N/A"):
                if not na and "理由" not in trig:
                    problems.append(f"{label}：为 N/A 但缺理由")
                continue
            if not (trig.startswith("是") or trig.lower() in ("yes", "y", "true") or "是" in trig):
                if not cmd or cmd in ("—", "-"):
                    continue
            problems.extend(_fit_cmd_problems(label, cmd))
            if not out or out in ("—", "-"):
                problems.append(f"{label}：缺输出摘要（须为实际命令输出或证据文件指针）")
            else:
                if FIT_TOY_SUMMARY_RE.match(out):
                    problems.append(f"{label}：输出摘要不得仅为手写占位串")
                elif not FIT_POINTER_RE.search(out):
                    problems.append(
                        f"{label}：输出摘要须含实际输出标记或证据路径（PASS=/FAIL=/evidence/ 等）"
                    )

        asec = _section_after(re.compile(r"^##\s+4\.\s*ADR", re.M), fitness_text)
        arows = _fit_data_rows(asec, 3)
        for row in arows:
            ref = row[0].strip()
            resolvable = row[1].strip() if len(row) > 1 else ""
            cons = row[2].strip() if len(row) > 2 else ""
            rev = row[3].strip() if len(row) > 3 else ""
            note = row[4].strip() if len(row) > 4 else ""
            if resolvable.upper().startswith("N/A") or ref.upper().startswith("N/A") or "无新难回退" in note:
                if "理由" not in (note + resolvable + ref) and not note:
                    problems.append(f"{rel_fit}：ADR 行 {ref} N/A 缺理由")
                continue
            if resolvable.startswith("否"):
                problems.append(f"{rel_fit}：ADR {ref} 标记不可解析")
                continue
            m = ADR_FILE_RE.search(ref)
            if m:
                num = m.group(1)
                hits = glob.glob(os.path.join(root, "docs", "adr", f"*{num}*.md"))
                hits = [h for h in hits if os.path.basename(h) not in ("INDEX.md", "0000-template.md")]
                if not hits:
                    problems.append(f"{rel_fit}：ADR {ref} 无法解析到 docs/adr 文件")
                else:
                    atext = open(hits[0], encoding="utf-8").read()
                    has_cons = (
                        re.search(r"^##\s+(Consequences|后果)\s*$", atext, re.M)
                        or re.search(r"^\*\*(Consequences|后果)\*\*", atext, re.M)
                    )
                    has_rev = (
                        re.search(r"^##\s+(Revisit Triggers|复评触发)\s*$", atext, re.M)
                        or re.search(r"^\*\*(Revisit Triggers|复评触发)\*\*", atext, re.M)
                    )
                    if not has_cons:
                        problems.append(f"{rel_fit}：{os.path.relpath(hits[0], root)} 缺 Consequences/后果")
                    if not has_rev:
                        problems.append(f"{rel_fit}：{os.path.relpath(hits[0], root)} 缺 Revisit Triggers/复评触发")
            if cons.startswith("无") or rev.startswith("无"):
                problems.append(f"{rel_fit}：ADR {ref} 缺 Consequences 或 Revisit Triggers 标记")

        cand = _section_after(ARCH_CANDIDATE_RE, design_text) or ""
        low_adopted = False
        for row in _table_data_rows(cand):
            if len(row) < 6 or any("<" in c for c in row):
                continue
            rev_c = row[4].strip() if len(row) > 4 else ""
            verdict = " ".join(row[5:]).lower()
            if "低" in rev_c and ("采纳" in verdict or "adopt" in verdict):
                low_adopted = True
        if low_adopted:
            dec = _section_after(re.compile(r"^##\s+5\.\s*Decision|^##\s+.*Decision", re.M), design_text) or ""
            has_adr = any(
                len(row) >= 5 and re.search(r"ADR-?\d+", row[-1], re.I)
                for row in _table_data_rows(dec)
            )
            if not has_adr:
                problems.append(f"{name}/design.md：可逆性=低且采纳的候选缺少 ADR 链接")

    status = _advisory_status("architecture-fitness", problems)
    lines = [f"核对 {checked} 个活动 change"] + notes
    if problems:
        lines += _advisory_prefix(problems) if status == PASS else problems
    report.add("architecture-fitness", status, lines)


# ---------------------------------------------------------------------------
# 执行护栏（guard）
# ---------------------------------------------------------------------------

GUARD_FIELDS = ("Title", "What it delivers", "Blocked by", "Status",
                "attempt", "Acceptance criteria")


def _contract_in_progress(text):
    count = 0
    for ln in text.splitlines():
        s = ln.strip()
        if re.match(r"^-\s*\*\*Status\*\*:\s*`?in-progress`?", s, re.I):
            count += 1
        elif s.startswith("|"):
            cells = [c.strip().strip("`") for c in s.strip("|").split("|")]
            if "in-progress" in cells:
                count += 1
    return count


def check_guard(root, cfg, report):
    dirs = change_dirs(root)
    if not dirs:
        report.add("guard", SKIP, ["未找到活动 change"])
        return
    problems, notes, checked = [], [], 0
    manifest_candidates = ("openspec/context-manifest.yaml",
                           "openspec/templates/context-manifest.yaml",
                           "templates/context-manifest.yaml")
    if not any(os.path.isfile(os.path.join(root, p)) for p in manifest_candidates):
        problems.append("缺 per-phase context manifest")
    legacy_allow = set(cfg.get("guard_legacy_allow", []))
    for d in dirs:
        rel = os.path.relpath(d, root)
        name = os.path.basename(d)
        checked += 1
        if not os.path.isfile(os.path.join(d, ".openspec.yaml")):
            problems.append(f"{rel}：缺 .openspec.yaml（manifest）")
        if not os.path.isfile(os.path.join(d, "workpad.md")):
            problems.append(f"{rel}：缺 workpad.md（单一权威台账）")
        contract = os.path.join(d, "execution-contract.md")
        design = os.path.join(d, "design.md")
        if not os.path.isfile(contract):
            notes.append(f"{rel}：尚无执行契约（Phase 1 前属正常）")
            continue
        text = open(contract, encoding="utf-8").read()
        if _contract_in_progress(text) > 1:
            problems.append(f"{rel}：契约出现多处 in-progress ⇒ 违反 WIP=1")
        missing = [f for f in GUARD_FIELDS if f not in text]
        if missing:
            problems.append(f"{rel}：契约缺字段 {missing}")
        if name in legacy_allow:
            notes.append(f"{rel}：既有 change 豁免 W0/L3 检查（触发条件 = 下次修改契约时补齐）")
            continue
        if os.path.isfile(design):
            dtext = open(design, encoding="utf-8").read()
            w0 = _section_after(ARCH_W0_RE, text)
            if ARCH_CROSS_SEAM_RE.search(dtext) and w0 is None:
                problems.append(f"{rel}：设计声明跨 seam/跨进程/新基础设施，但契约无 W0 走通骨架票")
            elif w0 is not None:
                if "N/A" in w0:
                    notes.append(f"{rel}：W0 声明 N/A（需在验收时核对理由）")
                else:
                    m = re.search(r"-\s*\*\*DoD 层\*\*\s*[:：]\s*([^\n]+)", w0)
                    val = (m.group(1) if m else "").replace("*", "").replace("`", "").strip()
                    if not val.startswith("L3"):
                        problems.append(f"{rel}：W0 存在但 DoD 层不是 L3（跨 seam change 的 W0 必须是端到端层）")
    lines = [f"核对 {checked} 个活动 change"] + notes
    report.add("guard", FAIL if problems else PASS, lines + problems)


# ---------------------------------------------------------------------------
# 流水线遥测（metrics）
# ---------------------------------------------------------------------------

METRICS_PROGRESS_RE = re.compile(r"^## 进度", re.M)
METRICS_GATE_RE = re.compile(r"^## 门禁记录", re.M)


def _metrics_cells(line):
    s = line.strip()
    if not s.startswith("|"):
        return None
    cells = [c.strip() for c in s.strip("|").split("|")]
    if not cells or all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
        return None
    return cells


def check_metrics(root, cfg, report):
    pads = [os.path.join(d, "workpad.md") for d in change_dirs(root)]
    pads = [p for p in pads if os.path.isfile(p)]
    if not pads:
        report.add("metrics", SKIP, ["未找到活动 change 的台账"])
        return
    lines = []
    for pad in pads:
        rel = os.path.relpath(pad, root)
        text = open(pad, encoding="utf-8").read()
        prog = _section_after(METRICS_PROGRESS_RE, text) or ""
        entries = duration = retries = findings = 0
        for ln in prog.splitlines():
            cells = _metrics_cells(ln)
            if not cells or len(cells) < 5 or cells[0] == "change":
                continue
            entries += 1
            if len(cells) >= 7 and re.fullmatch(r"\d+", cells[6]):
                duration += int(cells[6])
            if re.fullmatch(r"\d+", cells[4]) and int(cells[4]) > 1:
                retries += 1
            if len(cells) >= 9 and re.fullmatch(r"\d+", cells[8]):
                findings += int(cells[8])
        gates = _section_after(METRICS_GATE_RE, text) or ""
        returns = 0
        for ln in gates.splitlines():
            cells = _metrics_cells(ln)
            if not cells or len(cells) < 4 or cells[0] == "gate-id":
                continue
            if cells[3] in ("return", "blocked"):
                returns += 1
        lines.append(f"{rel}：进度 {entries} 条 / 耗时合计 {duration} min / attempt>1 {retries} 次"
                     f" / 门禁 return|blocked {returns} 次 / findings {findings}")
    report.add("metrics", PASS, lines)


def check_decisions(root, cfg, report):
    """决策门禁接线：矩阵 / 宿主能力 / 活动 change 决策证据（**FAIL**，不再 advisory）。

    fail-closed：活动 change 未初始化决策门禁、或决策存储校验失败 ⇒ FAIL。
    归档 change（status: archived）豁免。

    语义务必如实：本检查只核**形状与仓库接线**，不评估真实弹窗是否发生。
    真实宿主 UI 证据必须另附；缺证据的宿主记为 NOT_EVALUATED，不得用本检查冒充。
    """
    problems, lines = [], []
    try:
        scripts = os.path.join(root, "scripts")
        if scripts not in sys.path:
            sys.path.insert(0, scripts)
        from wf.decision import DecisionPolicy, default_registry, open_store, load_config
        policy = DecisionPolicy()
        lines.append(f"decision matrix: {len(policy.types)} types, "
                     f"{len(policy.phase_requirements)} phases")
        if len(policy.types) < 22:
            problems.append(f"矩阵类型 {len(policy.types)} < 22")
        registry = default_registry()
        caps = {row["host"]: row for row in registry.probe_all()}
        for host in ("zcode", "cursor", "claude-code", "codex", "cline"):
            if host not in caps:
                problems.append(f"缺 P0 适配器：{host}")
        if caps.get("zcode", {}).get("level") != "H3":
            problems.append("ZCode 未判为 H3（结构化提问）")
        for host in ("cursor", "claude-code", "codex"):
            if caps.get(host, {}).get("level") in ("H2", "H3"):
                problems.append(f"{host} 被声称 H2/H3 但无原生工具证据")
        for change in change_dirs(root):
            if not os.path.isdir(change):
                continue
            name = os.path.basename(change)
            # 归档 change 豁免：冻结历史由基线哈希守护，不追溯现行门禁。
            if _cv_status(change) == "archived":
                lines.append(f"{name}: 已归档 ⇒ 决策门禁不追溯")
                continue
            config = load_config(change)
            if config is None:
                # fail closed：未初始化 = 缺该阶段全部必需类型（不再 advisory 放行）。
                problems.append(
                    f"{name}: 决策门禁未初始化（unconfigured）⇒ 该 change 无任何"
                    f"人工决策记录；补：python3 scripts/decision_ctl.py init "
                    f"--change-dir {change} --host <host> --all-phase"
                )
                continue
            store = open_store(change, config)
            ok, store_problems = store.verify()
            unresolved = [r for r in store.find(change_id=name) if r.is_unresolved()]
            lines.append(f"{name}: store_verified={ok} unresolved={len(unresolved)}"
                         f" mode={config.get('phase_requirements_mode')}")
            for item in store_problems:
                problems.append(f"{name}: {item}")
            for row in unresolved:
                lines.append(f"ADVISORY: {name}: 待人工决策 {row.decision_id} "
                             f"{row.decision_type} ({row.decision_level})")
    except Exception as exc:  # noqa: BLE001 - missing subsystem is not a silent pass
        report.add("decision", SKIP, [f"decision subsystem unavailable: {exc}"])
        return
    if problems:
        lines = problems + lines
    report.add("decision", _advisory_status("decision", problems), lines)


def check_acceptance_closure(root, cfg, report):
    """验收闭包接线：引擎 / 正式入口 / 完成路径（默认 advisory；--strict 升 FAIL）。

    不替代逐 change 的 criterion×evidence 运行时门禁（那由 flow_gate done /
    accept-coverage / acceptance_ctl 执行）；本检查只保证公共能力可达。
    """
    problems, lines = [], []
    engine = os.path.join(root, "scripts", "wf", "acceptance_closure.py")
    ctl = os.path.join(root, "scripts", "acceptance_ctl.py")
    flow = os.path.join(root, "scripts", "flow_gate.py")
    if not os.path.isfile(engine):
        problems.append("缺 scripts/wf/acceptance_closure.py")
    else:
        lines.append("engine: scripts/wf/acceptance_closure.py")
    if not os.path.isfile(ctl):
        problems.append("缺 scripts/acceptance_ctl.py")
    else:
        lines.append("cli: scripts/acceptance_ctl.py")
    if not os.path.isfile(flow):
        problems.append("缺 scripts/flow_gate.py")
    else:
        text = open(flow, encoding="utf-8").read()
        for needle, label in (
            ("cmd_accept_coverage", "accept-coverage command"),
            ("_acceptance_closure_gate", "done-path gate"),
            ("accept-coverage", "accept-coverage parser"),
        ):
            if needle not in text:
                problems.append(f"flow_gate 缺 {label}（{needle}）")
            else:
                lines.append(f"flow_gate: {label}")
    # Optional: active changes with explicit ledger must not claim done-pass
    # without a persisted closure snapshot when evidence file exists.
    for change in change_dirs(root):
        name = os.path.basename(change)
        crit = os.path.join(change, ".flow", "acceptance-criteria.json")
        store = os.path.join(change, ".flow", "acceptance-closure.json")
        evid = os.path.join(change, ".flow", "acceptance-evidence.json")
        if os.path.isfile(crit) or os.path.isfile(evid):
            if not os.path.isfile(store):
                problems.append(
                    f"{name}: 有 criteria/evidence 但缺 acceptance-closure.json 快照"
                    "（先跑 acceptance_ctl check / flow_gate accept-coverage）")
            else:
                lines.append(f"{name}: closure snapshot present")
    status = _advisory_status("acceptance-closure", problems)
    if problems:
        prefixed = _advisory_prefix(problems) if status == PASS else problems
        lines = prefixed + lines
    report.add("acceptance-closure", status, lines or ["wiring ok"])


def check_decision_consistency(root, cfg, report):
    """决策引用 + 边界一致性（默认 advisory；--strict 升 FAIL）。

    禁止仅凭 decision_id 相同宣称语义一致：须同时核 boundary
    （last_accept/first_reject 或 set members）。
    """
    problems, lines = [], []
    try:
        from pathlib import Path as _Path
        scripts = os.path.join(root, "scripts")
        if scripts not in sys.path:
            sys.path.insert(0, scripts)
        from wf.decision import open_store, load_config
        from wf.decision.consistency import check_change_consistency
    except Exception as exc:  # noqa: BLE001
        report.add("decision-consistency", SKIP,
                   [f"decision-consistency unavailable: {exc}"])
        return
    dirs = change_dirs(root)
    if not dirs:
        report.add("decision-consistency", SKIP, ["无活动 change"])
        return
    evaluated = 0
    for change in dirs:
        name = os.path.basename(change)
        config = load_config(change)
        if config is None:
            lines.append(f"{name}: decision gate unconfigured ⇒ N/A 本 change（未启用）")
            continue
        evaluated += 1
        store = open_store(change, config)
        records = list(store.find(change_id=name))
        result = check_change_consistency(_Path(change), records,
                                          require_boundary=True)
        if not result.get("artifact_count") and not result.get("checked"):
            lines.append(f"{name}: 无 decision_refs 产物 ⇒ SKIP 形状（未声明则不冒充已核）")
            continue
        lines.append(
            f"{name}: checked={result['checked']} effective={result['effective_count']}")
        for p in result["problems"]:
            problems.append(f"{name}: {p}")
    status = _advisory_status("decision-consistency", problems)
    if problems:
        # advisory PASS must keep ADVISORY: lines; --strict FAIL keeps raw conflict text
        prefixed = _advisory_prefix(problems) if status == PASS else problems
        lines = prefixed + lines
    if not problems and evaluated == 0:
        report.add("decision-consistency", NA,
                   lines + ["所有活动 change 均未启用 decision gate ⇒ 设计性不适用"])
        return
    report.add("decision-consistency", status, lines)


def check_archive(root, cfg, report, name):
    """Explicitly validate an archived change (never included in `all`)."""
    archive_dir = os.path.join(root, "openspec", "changes", "archive", name)
    if not os.path.isdir(archive_dir):
        report.add("archive", FAIL, [f"归档 change 不存在：{name}"])
        return
    try:
        sys.path.insert(0, os.path.dirname(__file__))
        import risk_profile as RP
        gates = RP.parse_gates(os.path.join(archive_dir, "workpad.md"))
    except Exception as exc:  # noqa: BLE001
        report.add("archive", NOT_EVALUATED, [f"workpad 不可解析：{type(exc).__name__}"])
        return
    paths = load_gate_paths(root)
    problems, lines = [], []
    for gid in ("G0", "G2", "G3", "G4", "G5"):
        row = gates.get(gid)
        if not row:
            problems.append(f"{gid}: 缺门禁记录行")
            continue
        if row.get("结论") != "pass" or row.get("verified") != "true":
            problems.append(f"{gid}: 结论/verified 不成立")
            continue
        rels = gate_files(paths, gid, name, root)
        if rels is None:
            if gid == "G4" and "N/A" in (row.get("被审产物集") or ""):
                lines.append(f"{gid}: N/A 接受（语义审查）")
            else:
                problems.append(f"{gid}: 不可复算且无合法 N/A")
            continue
        want = aggregate(rels, root)
        got = row.get("baseline-hash")
        if got != want:
            problems.append(f"{gid}: baseline-hash 不符（台账 {got} ≠ 复算 {want}）")
        else:
            lines.append(f"{gid}: baseline-hash {want} 与归档产物一致")
    report.add("archive", FAIL if problems else PASS, problems + lines)


SUBCOMMANDS = ["all", "bootstrap", "revision", "copies", "skills", "experts", "delivery-chain",
               "skill-count", "closed-loop", "refactor-log", "human-brief", "constituent-depth",
               "business-landing", "pinned-skills",
               "specs", "workpad", "reports", "scope", "architecture", "guard",
               "metrics", "commands", "test-quality", "acceptance-coverage",
               "completion",
               "clarify", "assumptions", "selection", "coverage", "standards",
               "presence", "intake", "trace", "architecture-fitness",
               "test-evidence", "quality-metrics",
               "ambiguity-scan",
               "implement-trace",
               "selection-order",
               "fault-derivation",
               "decision",
               "decision-consistency",
               "acceptance-closure",
               "requirement-ledger",
               "project-discovery", "index-freshness", "reuse-first",
               "architecture-consistency",
               "record-skills", "selftest", "archive"]

_CMD_ROW = re.compile(r"\|\s*`python3 scripts/verify\.py ([a-z][a-z-]*)`")



def check_commands(root, cfg, report):
    """左集合 = 本模块的子命令清单（动态）；右集合 = 执行文档命令表里的行；判定双向差集。"""
    left = set(SUBCOMMANDS)
    wf = os.path.join(root, "WORKFLOW.md")
    if not os.path.isfile(wf):
        report.add("commands", SKIP, ["未找到执行文档 ⇒ 命令表不可得"])
        return
    with open(wf, encoding="utf-8") as fh:
        text = fh.read()
    right = set(_CMD_ROW.findall(text))
    if not right:
        report.add("commands", SKIP, ["执行文档中未找到命令表行 ⇒ 本条不适用"])
        return
    missing, extra = sorted(left - right), sorted(right - left)
    problems = []
    if missing:
        problems.append(f"命令表未列出这些子命令 ⇒ 判据不可达（无人被要求跑它）：{missing}")
    if extra:
        problems.append(f"命令表列出了不存在的子命令：{extra}")
    lines = [f"子命令 {len(left)} 个 / 命令表列出 {len(right)} 行"] + problems
    report.add("commands", FAIL if problems else PASS, lines)


# ---------------------------------------------------------------------------
# 检查 10：极端场景测试接线（test-quality）
#
# 判定对象 = **本规则集对 test-quality capability 的接线**（目标项目的样本/测试不在本仓库内，
# 故本子命令核对"规则与入口是否接对了"）：
#   ① 词汇表含 3 条新术语，各含 `_Avoid_` 反例清单；
#   ② 执行文档 Phase 2 清单含两项 fatal 核对项；
#   ③ 执行文档 Phase 3 出口条件含两项；
#   ④ 规则文档门禁分级段含两项。
# 边界类**清单本身**的权威落点 = `test-quality` 规约（本检查**不复制类名**，不做第二定义点）。
# ---------------------------------------------------------------------------

TQ_TERMS = ("边界类", "极端场景", "可证伪证据（测试）")
TQ_ITEMS = ("边界类覆盖差集为空", "可证伪证据存在")
# Structural floor only — class *names* stay solely in test-quality R1.
TQ_CLASS_COUNT = 10
TQ_SPEC = os.path.join("openspec", "specs", "test-quality", "spec.md")


def _phase_span(text, no):
    m = re.search(r"^## Phase %d\b" % no, text, re.M)
    if not m:
        return None
    tail = text[m.end():]
    n = re.search(r"^## ", tail, re.M)
    return text[m.start(): m.end() + (n.start() if n else len(tail))]


def _glossary_entry(text, term):
    m = re.search(r"^\*\*" + re.escape(term) + r"\*\*", text, re.M)
    if not m:
        return None
    rest = text[m.end():]
    n = re.search(r"^\*\*|^## ", rest, re.M)
    return rest[: n.start() if n else len(rest)]


def check_test_quality(root, cfg, report):
    wf = os.path.join(root, "WORKFLOW.md")
    ag = os.path.join(root, "AGENTS.md")
    gl = os.path.join(root, "docs", "glossary.md")
    if not os.path.isfile(wf):
        report.add("test-quality", SKIP, ["未找到执行文档 ⇒ 接线不可得"])
        return
    wf_t = open(wf, encoding="utf-8").read()
    ag_t = open(ag, encoding="utf-8").read() if os.path.isfile(ag) else ""
    gl_t = open(gl, encoding="utf-8").read() if os.path.isfile(gl) else ""
    problems = []

    for term in TQ_TERMS:
        entry = _glossary_entry(gl_t, term)
        if entry is None:
            problems.append(f"词汇表缺术语 {term!r}")
        elif "_Avoid_" not in entry:
            problems.append(f"词汇表术语 {term!r} 缺 `_Avoid_` 反例清单")

    boundary_entry = _glossary_entry(gl_t, "边界类") or ""
    if f"**{TQ_CLASS_COUNT} 类**" not in boundary_entry and f"**{TQ_CLASS_COUNT}** 类" not in boundary_entry:
        problems.append(
            f"词汇表「边界类」未声明清单为 **{TQ_CLASS_COUNT} 类**（与 test-quality R1 对齐）"
        )

    spec_path = os.path.join(root, TQ_SPEC)
    if not os.path.isfile(spec_path):
        problems.append(f"未找到 {TQ_SPEC} ⇒ 无法核对 R1 类数")
    else:
        spec_t = open(spec_path, encoding="utf-8").read()
        r1 = re.search(
            r"### R1[\s\S]*?(?=\n### |\n## |\Z)",
            spec_t,
        )
        if not r1:
            problems.append("test-quality 规约缺少 R1 段")
        else:
            classes = re.findall(r"^\d+\.\s+\*\*[^*]+\*\*", r1.group(0), re.M)
            if len(classes) != TQ_CLASS_COUNT:
                problems.append(
                    f"test-quality R1 边界类条目数 = {len(classes)}，期望 {TQ_CLASS_COUNT}"
                )

    for label, seg in (("Phase 2", _phase_span(wf_t, 2)),
                       ("Phase 3", _phase_span(wf_t, 3)),
                       ("规则文档", ag_t or None)):
        if not seg:
            problems.append(f"{label} 段不可得")
            continue
        for item in TQ_ITEMS:
            if item not in seg:
                problems.append(f"{label} 未含核对项 {item!r}")

    lines = [
        f"术语 {len(TQ_TERMS)} 条（各含 _Avoid_）/ R1 类数期望 {TQ_CLASS_COUNT} / "
        f"核对项 {len(TQ_ITEMS)} 项 × 3 处（Phase 2 / Phase 3 / 规则文档）"
    ]
    lines += [f"✗ {p}" for p in problems]
    report.add("test-quality", FAIL if problems else PASS, lines)


# ---------------------------------------------------------------------------
# 检查：验收完备度反偷懒接线（acceptance-coverage-completeness）
# ---------------------------------------------------------------------------

ACC_TERMS = ("等价类/组合清单", "缺口攻击清单", "漏测探针活库", "样本密度下限")
ACC_FATAL_ITEMS = (
    "等价类清单与样本映射完备",
    "验收对抗攻击清单存在且角色分离",
    "对抗项均已分级且关闭合法",
    "漏测探针活库勾选纪律",
)
ACC_ADVISORY_ITEMS = ("样本密度对照", "对抗严重度分级质量")
ACC_AGENT = "testing-acceptance-adversary.md"
ACC_TEMPLATES = (
    os.path.join("templates", "equivalence-inventory.md"),
    os.path.join("templates", "acceptance-attack-list.md"),
)


def check_acceptance_coverage(root, cfg, report):
    wf = os.path.join(root, "WORKFLOW.md")
    ag = os.path.join(root, "AGENTS.md")
    gl = os.path.join(root, "docs", "glossary.md")
    problems = []
    wf_t = open(wf, encoding="utf-8").read() if os.path.isfile(wf) else ""
    ag_t = open(ag, encoding="utf-8").read() if os.path.isfile(ag) else ""
    gl_t = open(gl, encoding="utf-8").read() if os.path.isfile(gl) else ""

    for term in ACC_TERMS:
        entry = _glossary_entry(gl_t, term)
        if entry is None:
            problems.append(f"词汇表缺术语 {term!r}")
        elif "_Avoid_" not in entry:
            problems.append(f"词汇表术语 {term!r} 缺 `_Avoid_`")

    agent_paths = [
        os.path.join(root, "agents", ACC_AGENT),
        os.path.join(root, ".opencode", "agents", ACC_AGENT),
    ]
    if not any(os.path.isfile(p) for p in agent_paths):
        problems.append(f"缺专家文件 {ACC_AGENT}")

    if "testing-acceptance-adversary" not in ag_t:
        problems.append("规则文档专家清单未含 testing-acceptance-adversary")

    p2 = _phase_span(wf_t, 2) or ""
    ag_seg = ag_t
    for item in ACC_FATAL_ITEMS:
        if item not in p2 and item not in ag_seg:
            problems.append(f"Phase 2/规则文档未含 fatal 项 {item!r}")
    for item in ACC_ADVISORY_ITEMS:
        if item not in p2 and item not in ag_seg:
            problems.append(f"Phase 2/规则文档未含 advisory 项 {item!r}")

    for rel in ACC_TEMPLATES:
        if not os.path.isfile(os.path.join(root, rel)):
            problems.append(f"缺模板 {rel}")

    probe = os.path.join(root, "docs", "testing", "missed-test-probes.md")
    if not os.path.isfile(probe):
        problems.append("缺规则集示范活库 docs/testing/missed-test-probes.md")

    lines = [
        f"术语 {len(ACC_TERMS)} / fatal 项 {len(ACC_FATAL_ITEMS)} / "
        f"advisory {len(ACC_ADVISORY_ITEMS)} / 对抗者专家 + 模板 + 活库示范"
    ]
    lines += [f"✗ {p}" for p in problems]
    report.add("acceptance-coverage", FAIL if problems else PASS, lines)


# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# 检查：构成深度裁决（implementation-depth）
# ---------------------------------------------------------------------------

DEPTH_SEED_LAYERS = (
    "对外契约",
    "领域/业务逻辑",
    "持久化",
    "身份/立场",
    "可观测/运维",
    "评价/样本",
)
DEPTH_GLOSSARY_TERMS = (
    "构成深度裁决",
    "构成深度表",
    "构成层 deep",
    "构成层 shallow",
    "构成深度整表 N/A",
    "构成深度空心形状核对",
)
DEPTH_FATAL_P2 = (
    "构成深度表存在或合法整表 N/A",
    "构成深度种子层与取值纪律",
    "构成深度 deep 映射完备",
)
DEPTH_FATAL_P3 = ("构成深度 deep 证据形状",)
DEPTH_PLACEHOLDER = re.compile(
    r"^\s*(TODO|TBD|占位|placeholder|not\s*implemented|\.\.\.|…|-|—)?\s*$",
    re.I,
)


def _depth_whole_na(text):
    checked = bool(re.search(r"-\s*\[x\]\s*本 change 适用整表 N/A", text, re.I))
    reason = re.search(r"\*\*理由\*\*[：:]\s*(\S.+)", text)
    trigger = re.search(r"\*\*触发条件\*\*[：:]\s*(\S.+)", text)
    r = reason.group(1).strip() if reason else ""
    t = trigger.group(1).strip() if trigger else ""
    if r in ("—", "-", "…", "..."):
        r = ""
    if t in ("—", "-", "…", "..."):
        t = ""
    return checked, r, t


def _depth_strip_html_comments(text):
    """去掉 HTML 注释，避免模板里的「增列示例」行被当成真实构成层。"""
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def _depth_parse_rows(text):
    rows = []
    for ln in _depth_strip_html_comments(text).splitlines():
        if not ln.strip().startswith("|"):
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) < 7:
            continue
        if cells[0] in ("层 ID", "-----", "---") or set(cells[0]) <= set("-:"):
            continue
        if not re.match(r"^L\d+", cells[0]):
            continue
        # 跳过模板占位示例（深度列仍是枚举说明而非取值）
        depth_raw = cells[2].strip().lower().replace(" ", "")
        if depth_raw in ("deep/shallow/n/a", "deep/shallow/na"):
            continue
        if "<" in cells[1] and ">" in cells[1]:
            continue
        rows.append({
            "id": cells[0],
            "name": cells[1],
            "depth": depth_raw,
            "reason": cells[3],
            "upgrade": cells[4],
            "evidence": cells[5],
            "mapping": cells[6],
        })
    return rows


def check_constituent_depth(root, cfg, report):
    """接线 + 活动 change 构成深度表形状（含 deep 证据占位拒绝）。"""
    problems = []
    lines = []
    wf = os.path.join(root, "WORKFLOW.md")
    ag = os.path.join(root, "AGENTS.md")
    gl = os.path.join(root, "docs", "glossary.md")
    wf_t = open(wf, encoding="utf-8").read() if os.path.isfile(wf) else ""
    ag_t = open(ag, encoding="utf-8").read() if os.path.isfile(ag) else ""
    gl_t = open(gl, encoding="utf-8").read() if os.path.isfile(gl) else ""

    for term in DEPTH_GLOSSARY_TERMS:
        entry = _glossary_entry(gl_t, term)
        if entry is None:
            problems.append(f"词汇表缺术语 {term!r}")
        elif "_Avoid_" not in entry:
            problems.append(f"词汇表术语 {term!r} 缺 `_Avoid_`")

    tpl = os.path.join(root, "templates", "constituent-depth.md")
    if not os.path.isfile(tpl):
        problems.append("缺 templates/constituent-depth.md")
    else:
        lines.append("模板 constituent-depth.md: OK")

    for item in DEPTH_FATAL_P2:
        if item not in wf_t and item not in ag_t:
            problems.append(f"Phase 2/规则文档未含 fatal 项 {item!r}")
    for item in DEPTH_FATAL_P3:
        if item not in wf_t and item not in ag_t:
            problems.append(f"Phase 3/规则文档未含 fatal 项 {item!r}")

    dirs = change_dirs(root)
    if not dirs:
        lines.append("无活动 change ⇒ 跳过表形状核")
    for d in dirs:
        name = os.path.basename(d)
        design = os.path.join(d, "design.md")
        if not os.path.isfile(design):
            lines.append(f"活动 change {name}: 尚无 design → 暂不要求构成深度表")
            continue
        path = os.path.join(d, "constituent-depth.md")
        if not os.path.isfile(path):
            problems.append(f"{name} 缺 constituent-depth.md")
            continue
        text = open(path, encoding="utf-8").read()
        checked, reason, trigger = _depth_whole_na(text)
        if checked:
            if not reason or not trigger:
                problems.append(f"{name} 整表 N/A 缺理由或触发条件")
            else:
                lines.append(f"活动 change {name}: 合法整表 N/A")
            continue
        rows = _depth_parse_rows(text)
        names = {r["name"] for r in rows}
        for seed in DEPTH_SEED_LAYERS:
            if seed not in names:
                problems.append(f"{name} 缺种子层行 {seed!r}（不得删行）")
        if not rows:
            problems.append(f"{name} 构成深度表无有效层行且未整表 N/A")
            continue
        for r in rows:
            depth = r["depth"]
            # normalize chinese N/A
            if depth in ("n/a", "na", "不适用"):
                depth = "n/a"
            if depth not in ("deep", "shallow", "n/a"):
                if r["name"] == "架构加深（可选链接）" and not depth:
                    depth = "n/a"
                else:
                    problems.append(
                        f"{name} {r['id']} 深度取值非法: {r['depth']!r}")
                    continue
            if depth == "shallow":
                up = r["upgrade"]
                if DEPTH_PLACEHOLDER.match(up or "") or "upgrade" not in up.lower():
                    # allow bare trigger text containing 时/当 without literal upgrade:
                    if not up or DEPTH_PLACEHOLDER.match(up):
                        problems.append(
                            f"{name} {r['id']} shallow 缺 upgrade:/触发")
                    elif "upgrade:" not in up.lower() and "upgrade：" not in up.lower():
                        # Phase 0 Q8: must have upgrade: key — also accept column
                        # content that starts with upgrade semantics via 触发
                        if "时" not in up and "当" not in up:
                            problems.append(
                                f"{name} {r['id']} shallow 缺 upgrade: 触发")
            if depth == "deep":
                if DEPTH_PLACEHOLDER.match(r["mapping"] or ""):
                    problems.append(f"{name} {r['id']} deep 缺 VM/DoD 映射")
                if DEPTH_PLACEHOLDER.match(r["evidence"] or ""):
                    problems.append(f"{name} {r['id']} deep 证据落点为空或占位")
                ev = (r["evidence"] or "").strip()
                if re.fullmatch(r"(TODO|TBD|占位|placeholder)", ev, re.I):
                    problems.append(f"{name} {r['id']} deep 证据为纯占位词")
        lines.append(f"活动 change {name} 构成深度表形状: 核 {len(rows)} 行")

    lines += [f"✗ {p}" for p in problems]
    name = "constituent-depth" if change_dirs(root) else "constituent-depth-wiring"
    if name.endswith("-wiring"):
        lines.append("无活动 change ⇒ 仅核仓库接线（NOT EVALUATED）")
    report.add(name, FAIL if problems else PASS, lines)


# ---------------------------------------------------------------------------
# 检查：业务落地主路径（business-landing-depth）
# ---------------------------------------------------------------------------

BL_GLOSSARY_TERMS = (
    "业务落地主路径",
    "业务落地映射",
    "业务落地主路径 N/A",
)
BL_FATAL_P2 = (
    "业务落地映射表存在或合法主路径 N/A",
    "业务结果与验收映射完备",
    "选型候选两方案或合法 N/A",
)
BL_MAP_HEADING = re.compile(r"^##\s+.*业务落地映射", re.M)
BL_PATH_NA = re.compile(r"-\s*\[x\]\s*本 change 适用业务落地主路径 N/A", re.I)
BL_SUPPORT_HEADING = re.compile(r"^##\s+.*(机制如何支撑|业务落地支撑)", re.M)
BL_DEEPEN_OK = re.compile(
    r"(DEEPENING|design-it-twice|DESIGN-IT-TWICE|模块加深|架构加深)", re.I)


def _bl_parse_map_rows(section_text):
    rows = []
    for ln in section_text.splitlines():
        if not ln.strip().startswith("|"):
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) < 4:
            continue
        if cells[0] in ("ID", "业务结果 ID", "结果 ID", "-----") or set(cells[0]) <= set("-:"):
            continue
        if cells[0].startswith("…") or cells[0] == "…":
            continue
        rows.append({
            "id": cells[0],
            "result": cells[1] if len(cells) > 1 else "",
            "mechanism": cells[2] if len(cells) > 2 else "",
            "vm": cells[3] if len(cells) > 3 else "",
        })
    return rows


def check_business_landing(root, cfg, report):
    """业务结果↔机制↔验收映射 + 两候选 + 与构成深度正交声明接线。"""
    problems, lines = [], []
    wf = open(os.path.join(root, "WORKFLOW.md"), encoding="utf-8").read() if os.path.isfile(
        os.path.join(root, "WORKFLOW.md")) else ""
    ag = open(os.path.join(root, "AGENTS.md"), encoding="utf-8").read() if os.path.isfile(
        os.path.join(root, "AGENTS.md")) else ""
    gl = open(os.path.join(root, "docs", "glossary.md"), encoding="utf-8").read() if os.path.isfile(
        os.path.join(root, "docs", "glossary.md")) else ""

    for term in BL_GLOSSARY_TERMS:
        entry = _glossary_entry(gl, term)
        if entry is None:
            problems.append(f"词汇表缺术语 {term!r}")
        elif "_Avoid_" not in entry:
            problems.append(f"词汇表术语 {term!r} 缺 `_Avoid_`")

    tpl = os.path.join(root, "templates", "requirements-decomposition.md")
    if not os.path.isfile(tpl):
        problems.append("缺 templates/requirements-decomposition.md")
    else:
        tt = open(tpl, encoding="utf-8").read()
        if "业务落地映射" not in tt:
            problems.append("拆解模板缺「业务落地映射」节")
        else:
            lines.append("拆解模板含业务落地映射: OK")
        if "业务落地主路径 N/A" not in tt and "主路径 N/A" not in tt:
            problems.append("拆解模板缺主路径 N/A 出口说明")

    for item in BL_FATAL_P2:
        if item not in wf and item not in ag:
            problems.append(f"Phase 2/规则文档未含 fatal 项 {item!r}")

    # 正交声明：不得把构成深度冒充业务落地
    if "构成深度表" in (wf + ag) and "冒充" not in (wf + ag) and "正交" not in gl:
        # soft: require explicit 禁止冒充 in AGENTS or WORKFLOW
        if "禁止" not in (wf + ag) or "业务落地主路径" not in (wf + ag):
            problems.append("规则/执行文档未声明业务落地主路径与构成深度表正交/禁止冒充")

    dirs = change_dirs(root)
    if not dirs:
        lines.append("无活动 change ⇒ 跳过业务落地表形状核")
    for d in dirs:
        name = os.path.basename(d)
        design = os.path.join(d, "design.md")
        if not os.path.isfile(design):
            lines.append(f"活动 change {name}: 尚无 design → 暂不要求业务落地映射")
            continue
        rd = os.path.join(d, "requirements-decomposition.md")
        if not os.path.isfile(rd):
            problems.append(f"{name} 缺 requirements-decomposition.md")
            continue
        rd_t = open(rd, encoding="utf-8").read()
        design_t = open(design, encoding="utf-8").read()

        if BL_PATH_NA.search(rd_t):
            reason = re.search(r"\*\*理由\*\*[：:]\s*(\S.+)", rd_t)
            trigger = re.search(r"\*\*触发条件\*\*[：:]\s*(\S.+)", rd_t)
            r = reason.group(1).strip() if reason else ""
            t = trigger.group(1).strip() if trigger else ""
            if not r or r in ("—", "-", "…"):
                problems.append(f"{name} 主路径 N/A 缺理由")
            if not t or t in ("—", "-", "…"):
                problems.append(f"{name} 主路径 N/A 缺触发条件")
            if not problems or not any(name in p for p in problems):
                lines.append(f"活动 change {name}: 合法业务落地主路径 N/A")
            continue

        sec = _section_after(BL_MAP_HEADING, rd_t)
        if sec is None:
            problems.append(f"{name} 拆解缺「业务落地映射」节")
            continue
        rows = _bl_parse_map_rows(sec)
        if not rows:
            problems.append(f"{name} 业务落地映射表无有效行")
        for r in rows:
            if DEPTH_PLACEHOLDER.match(r["result"] or "") or DEPTH_PLACEHOLDER.match(r["mechanism"] or ""):
                problems.append(f"{name} 映射行 {r['id']} 结果/机制为空或占位")
            if DEPTH_PLACEHOLDER.match(r["vm"] or ""):
                problems.append(f"{name} 映射行 {r['id']} 缺 VM/样本映射")

        if not BL_SUPPORT_HEADING.search(design_t):
            problems.append(f"{name} design 缺「机制如何支撑/业务落地支撑」节")

        # 两候选：复用 architecture 形状（章节+≥2 行）或显式 N/A
        cand = _section_after(ARCH_CANDIDATE_RE, design_t)
        if cand is None:
            problems.append(f"{name} design 缺候选方案章节")
        else:
            if re.search(r"N/A\s*\+|整包 N/A|候选.*N/A", cand, re.I):
                lines.append(f"{name}: 候选合法 N/A 声明")
            else:
                crows = _table_data_rows(cand)
                if len(crows) < 2:
                    problems.append(f"{name} 候选方案不足两个（{len(crows)} 行）")

        # 条件加深：若 design 声明跨 seam/新基础设施且 W0 非 N/A，须有加深痕迹或 N/A
        heavy = bool(re.search(r"跨\s*seam|跨进程|新基础设施|难回退", design_t, re.I))
        w0_na = bool(re.search(r"W0.*N/A|N/A\+.*理由.*跨进程|无跨进程", design_t, re.I))
        if heavy and not w0_na:
            if not BL_DEEPEN_OK.search(design_t) and not re.search(
                    r"加深.*N/A|DEEPENING.*N/A|探深.*N/A", design_t, re.I):
                problems.append(
                    f"{name} 命中架构探深触发但缺 DEEPENING/design-it-twice 痕迹或 N/A")

        lines.append(f"活动 change {name} 业务落地映射: 核 {len(rows)} 行")

    lines += [f"✗ {p}" for p in problems]
    name = "business-landing" if change_dirs(root) else "business-landing-wiring"
    if name.endswith("-wiring"):
        lines.append("无活动 change ⇒ 仅核仓库接线（NOT EVALUATED）")
    report.add(name, FAIL if problems else PASS, lines)


# 检查 11：完整性对账（completion-verification R3/R5）
#
# 对每个**活动 change**（不含归档）按其 `status` 推出必需产物集；缺失成员若未被
# 台账 `### 申报（删除 / 改名）` 段覆盖 ⇒ FAIL（等价 drift）。
# 复用 change_dirs / 台账解析；不新增产物类、不做第二定义点。
# ---------------------------------------------------------------------------

COMPLETION_DECL_HEAD = "### 申报（删除 / 改名）"
# 被跟踪的「已发布」声明：`.openspec.yaml` 写 `current: S6`（osw ship 后同步写入）
_SHIPPED_DECL_RE = re.compile(r"^\s*current:\s*[Ss]6\s*$", re.M)
_CV_STATUS_RE = re.compile(r"^status:\s*(\S+)\s*$", re.M)
_CV_BASE = [".openspec.yaml", "proposal.md", "design.md", "tasks.md",
            "execution-contract.md", "workpad.md"]
_CV_QC = ["qc-report.md", "acceptance-samples.md"]
_CV_REVIEW = ["review-report.md"]


def _cv_status(change_dir):
    p = os.path.join(change_dir, ".openspec.yaml")
    if not os.path.isfile(p):
        return ""
    m = _CV_STATUS_RE.search(open(p, encoding="utf-8").read())
    return m.group(1) if m else ""


def _cv_declared(workpad_path):
    """申报段内的成员集合（反引号包裹者优先，否则取首个记号）。"""
    if not os.path.isfile(workpad_path):
        return set()
    t = open(workpad_path, encoding="utf-8").read()
    i = t.find(COMPLETION_DECL_HEAD)
    if i < 0:
        return set()
    seg = t[i + len(COMPLETION_DECL_HEAD):]
    n = re.search(r"^## |^### ", seg, re.M)
    body = seg[: n.start()] if n else seg
    out = set()
    for ln in body.split("\n"):
        s = ln.strip()
        if s[:2] in ("- ", "* "):
            s = s[2:].strip()
        if not s or s.startswith(">") or s.startswith("（") or s.startswith("("):
            continue
        m = re.search(r"`([^`]+)`", s)
        if m:
            out.add(m.group(1).strip())
        else:
            out.add(re.split(r"\s+—\s+|\s+-\s+", s, 1)[0].strip())
    return out


def check_completion(root, cfg, report):
    dirs = change_dirs(root)
    if not dirs:
        report.add("completion", SKIP, ["未找到活动 change ⇒ 对账不适用"])
        return
    problems, checked = [], 0
    for d in dirs:
        rel = os.path.relpath(d, root)
        checked += 1
        status = _cv_status(d)
        required = list(_CV_BASE)
        if status in ("approved", "in-progress", "reviewed", "archived"):
            required += _CV_QC
        if status in ("reviewed", "archived"):
            required += _CV_REVIEW
        declared = _cv_declared(os.path.join(d, "workpad.md"))
        missing = [f for f in required if not os.path.isfile(os.path.join(d, f))]
        if not glob.glob(os.path.join(d, "specs", "**", "spec.md"), recursive=True):
            missing.append("specs/**/spec.md")
        for m in missing:
            if m not in declared:
                problems.append(f"{rel}：必需产物缺失且未被申报覆盖 —— {m}（判 drift）")
    lines = [f"核对 {checked} 个活动 change（基线 {len(_CV_BASE)} 项 + 按 status 追加）"]
    lines += [f"✗ {p}" for p in problems]
    report.add("completion", FAIL if problems else PASS, lines)


MINIMAL_FILES = [
    "AGENTS.md", "WORKFLOW.md", "README.md", "CONTEXT.md",
    "docs/testing/missed-test-probes.md",
]
MINIMAL_DIRS = [
    ".opencode/agents", ".opencode/skills", "scripts", "openspec", "templates",
    "runtime-skills",
]


SELFTEST_CHANGE = "selftest-sample"


def seed_sample_change(fixture: str, cfg: dict, src_root: str = None):
    """在夹具内造一个**合成 change**，供台账/报告类夹具使用。

    为什么必须自带：夹具若指向某个**真实 change** 的文件，该 change 一旦**被归档**
    （目录移入 archive）其路径即失效 ⇒ 夹具抛异常、selftest 循环中断、**余下夹具静默不跑**。
    这是本脚本自测抓到的一个真实缺陷（失效是静默的：好样本仍过、已跑的夹具仍被抓住）。
    自带合成 change 后，夹具与任何真实 change 的存在性解耦。

    好样本须过完整共用清单：含 evidence / human-brief / constituent-depth /
    业务落地 N/A / 闭环 N/A，以及可复算的 G0+G3 门禁行（G3 哈希在产物落盘后计算）。
    若提供 src_root，会灌入能力补全样例（clarify/assumptions/selection/coverage），
    使 presence 在 status=designed 下可 PASS；G3 哈希仍在全部产物落盘后计算。
    """
    root = os.path.join(fixture, "openspec", "changes", SELFTEST_CHANGE)
    os.makedirs(root, exist_ok=True)
    landing_rel = f"openspec/changes/{SELFTEST_CHANGE}/evidence/probe.md"
    synth_proposal = (
        "### 1.0 源材料条目清单（合成）\n\n"
        "- `A1`：合成源条目一\n- `A2`：合成源条目二\n\n"
        "### 1.1 全量映射表（合成）\n\n"
        "| 源条目 | 内容 | 三态 | 落点/依据 |\n|---|---|---|---|\n"
        "| A1 | 一 | 已交付 | `%s` / T01 |\n"
        "| A2 | 二 | 本次纳入 | 本 change 交付 |\n\n"
        "> 原理上限登记：输入不可枚举；源材料自身不完整（各附触发条件）。\n" % SELFTEST_CHANGE)
    fixture_spec = (
        "---\ncapability: selftest\nchange: %s\nstatus: spec'd\n---\n\n"
        "# 合成规约（selftest）\n\n### R1 合成\n\n- 合成条目\n\n"
        "## Validation Matrix\n\n"
        "| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |\n"
        "|----|-------|---------|---------|----------------|------|\n"
        "| V0-R1-1 | 合成 | 文档核对 | 存在 | Phase 2 / `x` | fatal |\n\n"
        "## Definition of Done\n\n"
        "- [ ] 全部 fatal 验证项通过。\n"
        "- [ ] advisory 验证项已记录结论。\n"
        "- [ ] 未越界。\n" % SELFTEST_CHANGE)
    synth_rd = (
        "# 需求拆解（selftest）\n\n"
        "## 跨能力业务交互\n\n"
        "- [x] 无跨能力联动 — 理由：单能力合成夹具，无第二能力触发\n\n"
        "## 7. 业务落地映射\n\n"
        "- [x] 本 change 适用业务落地主路径 N/A\n"
        "- **理由**：纯校验器量具夹具，无面向用户业务结果\n"
        "- **触发条件**：下次引入可观察业务结果时强制填映射表\n"
    )
    synth_hb = (
        "# 人读摘要: selftest-sample\n\n"
        "## 一句话问题\n\n合成夹具验证校验器量具自证。\n\n"
        "## 关键决策\n\n"
        "| ID | 决策 | 为何这样选 |\n|----|------|------------|\n"
        "| D1 | 合成 | 夹具隔离 |\n\n"
        "## 不做\n\n- 不引入真实业务能力\n\n"
        "## 验收一句话\n\n好样本全过且坏样本在预期检查失败。\n\n"
        "## 任务依赖概览\n\n```text\nT01\n```\n"
    )
    synth_depth = (
        "# 构成深度表: selftest-sample\n\n"
        "## 整表 N/A（可选）\n\n"
        "- [x] 本 change 适用整表 N/A\n"
        "- **理由**：合成夹具仅服务量具自证，不引入新可执行产物语义裁决\n"
        "- **触发条件**：下次引入可执行行为/新产物语义时强制填表\n"
    )
    for rel, body in (("proposal.md", synth_proposal),
                      ("design.md",
                       "# 合成设计说明（selftest）\n\n"
                       "## 1. Architecture Overview\n\n合成。\n\n"
                       "## 2. Architecture Drivers / Quality Attribute Scenarios\n\n"
                       "| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |\n"
                       "|---|---|---|---|---|---|\n"
                       "| QAS-1 | 合成 | 合成 | 通过 | 合成机制 | 合成检查 |\n\n"
                       "## 3. Candidate Options and Trade-offs\n\n"
                       "| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 | 改选触发 |\n"
                       "|---|---|---|---|---|---|---|\n"
                       "| A | 合成 | 合成 | 合成 | 高 | 采纳 | 合成 |\n"
                       "| B | 合成 | 合成 | 合成 | 中 | 否决 | 合成 |\n\n"
                       "## 3′. 机制如何支撑（业务落地支撑）\n\n"
                       "主路径 N/A：无面向用户业务结果。\n\n"
                       "## 10. Walking Skeleton\n\n"
                       "W0 N/A — 无跨进程/新基础设施；量具自证覆盖可行性。\n"),
                      ("tasks.md", "# 合成任务清单（selftest）\n"),
                      ("execution-contract.md",
                       "# 合成契约（selftest）\n\n"
                       "- **Title**: 合成\n"
                       "- **What it delivers**: 合成\n"
                       "- **Blocked by**: —\n"
                       "- **Status**: ready-for-agent\n"
                       "- **attempt**: 0\n"
                       "- **落地文件集**:\n"
                       f"  - `{landing_rel}`\n"
                       "- **Acceptance criteria**:\n"
                       "  - [ ] 合成\n\n"
                       "## W0 — Walking Skeleton\n\n"
                       "- **DoD 层**: L3\n\n合成骨架。\n\n"
                       "## 闭环门闩\n\n"
                       "闭环 N/A — 无跨 seam 业务主路径；仅量具夹具。\n"),
                      ("requirements-decomposition.md", synth_rd),
                      ("human-brief.md", synth_hb),
                      ("constituent-depth.md", synth_depth),
                      ("evidence/probe.md",
                       "# selftest evidence probe\n\n合成探针证据。\n"),
                      (".openspec.yaml", "schema: spec-driven\nname: %s\nstatus: designed\n" % SELFTEST_CHANGE),
                      ("specs/selftest/spec.md", fixture_spec)):
        p = os.path.join(root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(body)
    # 能力补全产物先落盘，再算 G3 哈希（coverage 进入 evidence/**）
    if src_root:
        _seed_cc_change(fixture, src_root, change=SELFTEST_CHANGE)
    # 决策门禁（HITL 硬门禁）：合成 change 也必须已配置且存储可验证，
    # 否则 verify all 的 decision 项会 FAIL（fail closed 对新样本同样生效）。
    try:
        from wf.decision import write_config as _write_gate
        from wf.decision import open_store as _open_store

        gate_cfg = _write_gate(root, enabled=True, phase_requirements_mode="all",
                               host="terminal")
        _open_store(root, gate_cfg)
    except Exception:  # noqa: BLE001 - 夹具缺能力时不阻断既有夹具流程
        pass
    # 门禁行：G0 + G3；哈希在产物落盘后按 gate_files 复算（G3 不含 workpad）
    gate_paths = load_gate_paths(fixture)
    g0_files = gate_files(gate_paths, "G0", SELFTEST_CHANGE, fixture)
    g0_h = aggregate(g0_files, fixture) if g0_files else "0" * 12
    g3_files = gate_files(gate_paths, "G3", SELFTEST_CHANGE, fixture)
    g3_h = aggregate(g3_files, fixture) if g3_files else "0" * 12
    pad = os.path.join(root, "workpad.md")
    with open(pad, "w", encoding="utf-8") as fh:
        fh.write("fixture:fixture@fixture\ntarget=nogit\nchange=%s\n\n"
                 "## 门禁记录\n\n"
                 "| gate-id | 被审产物集 | baseline-hash | 结论 | mode | attempt | 时间戳 | verified |\n"
                 "|---------|-----------|---------------|------|------|---------|--------|----------|\n"
                 "| G0 | 合成被审产物集 | %s | pass | %s | 1 | 2026-01-01T00:00+0800 | true |\n"
                 "| G3 | 合成 G3 绑定集 | %s | pass | %s | 1 | 2026-01-01T00:10+0800 | true |\n\n"
                 "## 进度\n\n"
                 "| change | phase | agent | ticket | attempt | 动作 | 时间戳 |\n"
                 "|--------|-------|-------|--------|---------|------|--------|\n"
                 "| %s | 3 | fixture | T01 | 1 | seed | 2026-01-01T00:10+0800 |\n"
                 % (SELFTEST_CHANGE, g0_h, NO_MODE, g3_h, NO_MODE, SELFTEST_CHANGE))
    with open(os.path.join(root, "qc-report.md"), "w", encoding="utf-8") as fh:
        fh.write("## 结论\n\n**结论**：`pass`\n**返工模式**：`%s`\n**`attempt`**：1\n"
                 "**被审产物集**：合成被审产物集\n\n## 合成报告（selftest）\n" % NO_MODE)


def build_fixture(src_root: str, dst_root: str, cfg: dict):
    """构造夹具：必需文件 + revision 关键文档集 + 必需目录（保证夹具自身是一份可校验的仓库）。"""
    os.makedirs(dst_root, exist_ok=True)
    rels = set(MINIMAL_FILES) | set(cfg["revision_set"])
    for rel in rels:
        s = os.path.join(src_root, rel)
        if os.path.isfile(s):
            d = os.path.join(dst_root, rel)
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copy2(s, d)
    for rel in MINIMAL_DIRS:
        s = os.path.join(src_root, rel)
        if os.path.isdir(s):
            shutil.copytree(s, os.path.join(dst_root, rel), dirs_exist_ok=True)
    # 夹具隔离：不得复制真实活动 change；保留 archive。
    changes_dir = os.path.join(dst_root, "openspec", "changes")
    if os.path.isdir(changes_dir):
        for n in os.listdir(changes_dir):
            p = os.path.join(changes_dir, n)
            if n != "archive" and os.path.isdir(p):
                shutil.rmtree(p, ignore_errors=True)
    # 合成 ADR：让 ADR 生命周期检查在夹具内可测。
    adr_dir = os.path.join(dst_root, "docs", "adr")
    os.makedirs(adr_dir, exist_ok=True)
    with open(os.path.join(adr_dir, "0001-selftest.md"), "w", encoding="utf-8") as fh:
        fh.write("# ADR-0001: selftest\n\n## Status\n\naccepted\n\n"
                 "## Options Considered\n\n| A | B |\n|---|---|\n| x | y |\n\n"
                 "## Decision Factors\n\n1. selftest\n\n## Consequences\n\n- selftest\n\n"
                 "## Revisit Triggers\n\n- selftest\n")
    with open(os.path.join(adr_dir, "INDEX.md"), "w", encoding="utf-8") as fh:
        fh.write("# ADR Index\n\n| ID | Title | Status |\n|---|---|---|\n| 0001 | selftest | accepted |\n")
    # B1 指针化后模板不再随包注入：fixture 样本 clarify 需完整模板内容（含 §0″ 意图理解卡）
    _tpl_clarify = os.path.join(src_root, "templates", "clarify.md")
    _sample_clarify = os.path.join(dst_root, "openspec", "changes", SELFTEST_CHANGE, "clarify.md")
    os.makedirs(os.path.dirname(_sample_clarify), exist_ok=True)
    if os.path.isfile(_tpl_clarify):
        shutil.copy2(_tpl_clarify, _sample_clarify)
    else:  # 理论不可达；防御性生成最小卡
        needles = getattr(sys.modules[__name__], "INTENT_CARD_REQUIRED", [])
        rows = "\n".join(f"| {n[0]} | N/A（selftest 样本；已核对：fixture） |" for n in needles)
        with open(_sample_clarify, "w", encoding="utf-8") as fh:
            fh.write("# Clarify: selftest-sample\n\n## 0″. 意图理解卡（Intent Preflight）\n\n"
                     "| 项 | 内容 |\n|---|---|\n" + rows + "\n")
    seed_sample_change(dst_root, cfg, src_root)



# ---------------------------------------------------------------------------
# 能力补全（capability-completeness）形状核对 — M3 advisory 接线
# 遍历活动 change 用 change_dirs；无文件 ⇒ SKIP。M4 再补 SUBCOMMANDS/命令表/config。
# ---------------------------------------------------------------------------

CC_IMPACT_TOKENS = ("spec", "design", "contract", "as", "test", "ops", "adr")
CC_DECISION_STATUS = frozenset({"open", "decided", "superseded"})
CC_ASSUMPTION_STATUS = frozenset({"open", "validated", "invalidated", "expired"})
CC_GRID_STATUS = frozenset({"Clear", "Partial", "Missing"})
CC_GRID_DIMENSIONS = (
    "功能范围与行为",
    "领域与数据模型",
    "交互与 UX 流程",
    "非功能质量属性",
    "集成与外部依赖",
    "边界与失败处理",
    "约束与权衡",
    "术语与一致性",
    "完成信号",
    "占位符/模糊表述",
)
CC_COVERAGE_STATUS = frozenset({"planned", "wired", "passing", "gap"})
# 遗留硬编码（仅作无画像时的兜底提示）；高风险 ID 优先从需求画像/优先级派生。
CC_HIGH_RISK_REQS_FALLBACK = ("REQ-PII", "REQ-CAP", "REQ-FAIL", "REQ-CONC")
CC_EVIDENCE_BAD = frozenset({"", "—", "-", "…", "...", "TBD", "待补", "tbd"})
CC_EVIDENCE_PLACEHOLDER = ("（示例）", "(示例)", "示例占位", "placeholder", "TODO_EVIDENCE")
QM_FIXED_METRICS = ("lint", "复杂度", "重复率", "公共 API 文档", "依赖/安全")
CC_CHANGE = "cc-sample"
CC_GRID_APPLICABILITY = frozenset({"必答", "条件", "N/A"})
CC_REQ_TYPES = frozenset({
    "greenfield", "brownfield", "migration", "enhancement", "bugfix", "spike",
})
CC_CHANGE_SURFACES = frozenset({
    "UI", "API", "data", "async", "integration", "auth", "perf",
})
CC_RISK_LEVELS = frozenset({"low", "medium", "high", "critical"})
CC_UNKNOWN_LEVELS = frozenset({"low", "medium", "high"})
CC_REQ_SOURCES = frozenset({"用户", "推断", "假设"})
CC_Q_SOURCES = frozenset({"用户明确", "系统现状", "Agent 推断", "接受推荐"})
CC_AMB_CLASSES = ("术语", "边界", "例外", "度量", "角色", "时序", "所有权", "失败语义")
CC_AMB_BAD_EXAMPLE = ("优雅处理", "妥善处理", "合理处理", "适当处理")
CC_TRACE_STATUS = frozenset({"open", "mapped", "verified", "deferred", "N/A"})
# 类型/变更面 → 覆盖网格维度名（必须 Clear/Partial，或 Missing 且已处置）
CC_SURFACE_DIM_REQ = {
    "data": ("领域与数据模型",),
    "auth": ("约束与权衡", "边界与失败处理"),
    "perf": ("非功能质量属性",),
    "async": ("边界与失败处理",),
    "brownfield": ("约束与权衡", "完成信号"),
    # API：对外契约/集成面 — 功能范围 + 集成依赖 + 边界失败必须可处置
    "API": ("功能范围与行为", "集成与外部依赖", "边界与失败处理"),
    "UI": ("交互与 UX 流程", "功能范围与行为"),
    "integration": ("集成与外部依赖", "边界与失败处理"),
}
INTAKE_PROFILE_FIELDS = (
    "需求类型", "变更面", "风险等级", "未知度", "必答维度",
    "可 N/A 维度及理由", "本轮问题预算", "停止条件",
)
INTENT_CARD_REQUIRED = (
    ("INT-",),
    ("用户", "角色"),
    ("核心流程",),
    ("约束",),
    ("非目标",),
    ("已确认事实",),
    ("Agent 推断",),
    ("假设",),
    ("未决决策",),
    ("风险",),
    ("验收条件",),
    ("测试维度",),
    ("风险档位",),
)
INTENT_SOURCE_TOKENS = (
    "用户确认", "仓库事实", "Agent 推断", "假设", "未知", "N/A",
    "已确认", "已接受", "待确认", "阻断", "blocked",
    "risk-profile", "assumptions", "open-questions", "Q-", "A-",
)
INTENT_TEST_DIMS = ("normal", "exception", "boundary", "extreme", "distributed")
INTENT_UNAMBIGUOUS_CLOSE = re.compile(r"(Q\d|OQ\d|A\d|blocked|N/A)", re.I)
INTENT_EVIDENCE = re.compile(
    r"`|https?://|\.md\b|\.py\b|\.java\b|\.json\b|\.ya?ml\b|"
    r"(?:^|\s)(?:docs|scripts|openspec|templates|eval|examples|src|tests|"
    r"config|\.opencode|\.flow)/|配置|命令|脚本|仓库|路径|证据[:：]|risk-profile",
    re.I,
)


def _intent_row(rows, *needles):
    for r in rows:
        key = (r[0] or "").strip()
        if all(n.lower() in key.lower() for n in needles):
            return r
    return None

_CC_NA_RE = re.compile(r"^>\s*N/A\s*[:：]\s*(.*)$", re.M)
_PRESENCE_REQ = {
    "aligned": ("clarify.md", "assumptions.md"),
    "designed": ("clarify.md", "assumptions.md", "selection-matrix.md"),
    "approved": ("clarify.md", "assumptions.md", "selection-matrix.md"),
    "in-progress": ("clarify.md", "assumptions.md", "selection-matrix.md",
                    "coverage-matrix.md"),
    "reviewed": ("clarify.md", "assumptions.md", "selection-matrix.md",
                 "coverage-matrix.md"),
}


def _cc_na_marker(text):
    """解析顶部 N/A 标记。返回 (hit, reason)；hit=False 表示非 N/A 文件。"""
    m = _CC_NA_RE.search(text)
    if not m:
        return False, None
    return True, (m.group(1) or "").strip()


def _h2_section(text, needle):
    """取 `## ...needle...` 节（到下一 `## ` 为止）。"""
    lines = text.splitlines()
    start = None
    for i, ln in enumerate(lines):
        if ln.startswith("## ") and needle in ln:
            start = i + 1
            break
    if start is None:
        return None
    out = []
    for ln in lines[start:]:
        if ln.startswith("## "):
            break
        out.append(ln)
    return "\n".join(out)


_MD_HEADER_HINTS = frozenset(
    {"#", "ID", "标准", "候选", "需求 ID", "检查项", "项", "字段"})
_MD_DATA_SKIP = frozenset(
    {"#", "ID", "标准", "候选", "需求 ID", "检查项"})


def _md_data_rows(section, skip_first_cells=None):
    """解析节内第一个 markdown 表的数据行（跳过表头与分隔行）。"""
    skip_first_cells = set(skip_first_cells or ())
    block = []
    for ln in (section or "").splitlines():
        s = ln.strip()
        if s.startswith("|"):
            cells = _cells(s)
            if cells:
                block.append(cells)
        elif block:
            break
    if not block:
        return []
    sep = None
    for i, cells in enumerate(block):
        if all(re.fullmatch(r":?-{1,}:?", c.replace(" ", "")) for c in cells):
            sep = i
            break
    if sep is not None:
        # 有分隔行：其上方所有行为表头（Markdown 表语义）
        data = block[sep + 1:]
    else:
        data = block
        if data and (data[0][0] in skip_first_cells
                     or data[0][0] in _MD_HEADER_HINTS):
            data = data[1:]
    return [r for r in data
            if r and r[0] not in skip_first_cells
            and r[0] not in _MD_DATA_SKIP]


def _ew(msg, why=None, fix=None):
    parts = [f"ERROR: {msg}"]
    if why:
        parts.append(f"WHY: {why}")
    if fix:
        parts.append(f"FIX: {fix}")
    return " | ".join(parts)


def _empty(val):
    return (val or "").strip() in CC_EVIDENCE_BAD


def _impact_ok(cell):
    low = (cell or "").lower()
    for tok in CC_IMPACT_TOKENS:
        if tok == "as":
            if re.search(r"(^|[^a-z])as([^a-z]|$)", low):
                return True
        elif tok in low:
            return True
    return False


def _validate_assumption_rows(rows, label, problems):
    for i, cells in enumerate(rows, 1):
        if len(cells) < 8:
            problems.append(_ew(f"{label} 假设行{i} 列数={len(cells)}<8",
                                why="假设表须 8 列", fix="补齐依据/影响/验证/Owner/状态/到期"))
            continue
        _id, _ass, basis, impact, verify, owner, status, due = cells[:8]
        if any(_empty(x) for x in (basis, impact, verify, owner, status)):
            problems.append(_ew(f"{label} 假设 {_id or i} 缺依据/影响/验证/Owner/状态",
                                fix="填满必填列"))
        st = status.strip().lower()
        if st not in CC_ASSUMPTION_STATUS:
            problems.append(_ew(f"{label} 假设 {_id} 状态 {status!r} 非法",
                                fix="状态 ∈ open|validated|invalidated|expired"))
        if st == "open" and (_empty(owner) or _empty(due)):
            problems.append(_ew(f"{label} 假设 {_id} 为 open 但缺 Owner/到期",
                                fix="为 open 假设补 Owner 与到期日"))
        if st == "invalidated" and "处置" not in "".join(cells):
            problems.append(_ew(f"{label} 假设 {_id} 为 invalidated 但行内无「处置」",
                                fix="在该行写明处置"))


def check_clarify(root, cfg, report):
    problems, notes, found = [], [], 0
    for d in change_dirs(root):
        path = os.path.join(d, "clarify.md")
        if not os.path.isfile(path):
            continue
        found += 1
        name = os.path.basename(d)
        text = open(path, encoding="utf-8").read()
        label = f"{name}/clarify.md"

        sec2 = _h2_section(text, "覆盖网格")
        if sec2 is None:
            problems.append(_ew(f"{label} 缺 §2 覆盖网格", fix="按模板补齐 ## 2. 覆盖网格"))
        else:
            grows = _md_data_rows(sec2, skip_first_cells={"#"})
            # 仅计编号数据行（首列纯数字）
            grows = [r for r in grows if re.fullmatch(r"\d+", (r[0] or "").strip())]
            if len(grows) != 10:
                problems.append(_ew(f"{label} 覆盖网格数据行={len(grows)}（须恰好 10）",
                                    why="十维覆盖是 DoR 前提", fix="补齐或删除多余维度行"))
            # 维度名须与 CC_GRID_DIMENSIONS 按序一致（防 10 个任意维度蒙混）
            got_dims = []
            for r in grows:
                if len(r) < 2:
                    problems.append(_ew(
                        f"{label} 网格行 {(r[0] if r else '?')} 列数={len(r)}<2",
                        why="无法读取维度名",
                        fix="保持 | # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |"))
                    got_dims.append(None)
                else:
                    got_dims.append((r[1] or "").strip())
            if len(grows) == 10 and len(got_dims) == 10 and None not in got_dims:
                expected = list(CC_GRID_DIMENSIONS)
                if got_dims != expected:
                    missing = [d for d in expected if d not in got_dims]
                    extra = [d for d in got_dims if d not in expected]
                    order_wrong = [
                        f"#{i+1} 期望={expected[i]!r} 实际={got_dims[i]!r}"
                        for i in range(10) if got_dims[i] != expected[i]
                    ]
                    detail = []
                    if missing:
                        detail.append(f"缺失={missing}")
                    if extra:
                        detail.append(f"多余={extra}")
                    if order_wrong:
                        detail.append("顺序错位：" + "; ".join(order_wrong[:5])
                                      + ("…" if len(order_wrong) > 5 else ""))
                    problems.append(_ew(
                        f"{label} 覆盖网格维度名与 CC_GRID_DIMENSIONS 不一致",
                        why="；".join(detail) or "集合或顺序不符",
                        fix="按模板十维顺序逐字填写维度列"))
            for r in grows:
                # 兼容旧 5 列与新 6 列（适用性）
                if len(r) < 5:
                    problems.append(_ew(f"{label} 网格行 {r[0]} 列不足",
                                        fix="至少 5 列；推荐 6 列含适用性"))
                    continue
                if len(r) >= 6:
                    appl, st, disp = r[3].strip(), r[4].strip(), r[5].strip()
                    if appl not in CC_GRID_APPLICABILITY:
                        problems.append(_ew(
                            f"{label} 网格行 {r[0]} 适用性 {appl!r} 非法",
                            fix="适用性 ∈ {必答, 条件, N/A}"))
                    if appl == "N/A" and _empty(disp):
                        problems.append(_ew(
                            f"{label} 网格行 {r[0]} 适用性 N/A 但未给理由",
                            fix="证据/处置列写 N/A 理由"))
                else:
                    st, disp = r[3].strip(), r[4].strip()
                if st not in CC_GRID_STATUS:
                    problems.append(_ew(f"{label} 网格行 {r[0]} 状态 {st!r} 非法",
                                        fix="状态 ∈ {Clear, Partial, Missing}"))
                if st == "Missing":
                    if _empty(disp):
                        problems.append(_ew(f"{label} 网格行 {r[0]} Missing 但证据/处置为空",
                                            fix="写处置并含 问题/假设/N/A 之一"))
                    elif not any(k in disp for k in ("问题", "假设", "N/A")):
                        problems.append(_ew(
                            f"{label} 网格行 {r[0]} Missing 处置未含 问题/假设/N/A",
                            fix="处置须指向问题卡、假设或 N/A+理由"))

        sec3 = _h2_section(text, "问题卡")
        if sec3 is None:
            problems.append(_ew(f"{label} 缺 §3 问题卡", fix="补 ## 3. 问题卡"))
        else:
            qrows = [r for r in _md_data_rows(sec3) if (r[0] or "").strip().upper().startswith("Q")]
            if not qrows:
                if "无待澄清问题" not in sec3:
                    problems.append(_ew(f"{label} 问题卡 0 行且正文无「无待澄清问题」+理由",
                                        fix="补问题行或写无待澄清问题及理由"))
            else:
                for r in qrows:
                    # 兼容旧 11 列；新模板 13 列（默认假设 + 优先级）
                    need = 13 if len(r) >= 12 else 11
                    if len(r) < need or any(_empty(c) for c in r[:need]):
                        problems.append(_ew(
                            f"{label} 问题卡 {(r[0] if r else '?')} 须 {need} 列且非空",
                            why="含选 A/B 后果、回答/来源；新模板另含默认假设与优先级",
                            fix="补齐空列"))
                        continue
                    # 来源列：新模板为第 11 列（index 10）；旧 11 列亦同
                    src = (r[10] if len(r) > 10 else "").strip()
                    if src and src not in CC_Q_SOURCES:
                        problems.append(_ew(
                            f"{label} 问题卡 {r[0]} 来源 {src!r} 越域",
                            why="来源 ∈ {用户明确, 系统现状, Agent 推断, 接受推荐}",
                            fix="改正来源枚举"))
                    if src == "Agent 推断":
                        ans = (r[9] if len(r) > 9 else "").strip()
                        default = (r[11] if len(r) > 11 else "").strip()
                        unanswered = _empty(ans) or ans in ("未答", "—", "-", "TBD", "待答")
                        converted = bool(re.search(r"A\d+", ans + " " + default)) or ("假设" in (ans + default))
                        if unanswered and not converted:
                            problems.append(_ew(
                                f"{label} 问题卡 {r[0]} 为 Agent 推断但未答且未转假设",
                                fix="用户作答，或在回答/默认假设标明 A-id / 假设"))

        sec4 = _h2_section(text, "假设")
        arows = _md_data_rows(sec4) if sec4 else []
        arows = [r for r in arows if (r[0] or "").strip().upper().startswith("A")]
        am_path = os.path.join(d, "assumptions.md")
        if not arows and os.path.isfile(am_path):
            am = open(am_path, encoding="utf-8").read()
            arows = [r for r in _md_data_rows(am) if (r[0] or "").strip().upper().startswith("A")]
            label_a = f"{name}/assumptions.md"
        else:
            label_a = label + " §4"
        if arows:
            _validate_assumption_rows(arows, label_a, problems)
        else:
            problems.append(_ew(f"{label} 无假设行（§4 与 assumptions.md 皆空）",
                                fix="至少保留已验证假设或显式空表说明"))

        sec5 = _h2_section(text, "决策账本")
        if sec5 is None:
            problems.append(_ew(f"{label} 缺 §5 决策账本", fix="补决策账本表"))
        else:
            drows = [r for r in _md_data_rows(sec5) if (r[0] or "").strip().upper().startswith("D")]
            for r in drows:
                if len(r) < 6:
                    problems.append(_ew(f"{label} 决策 {(r[0] if r else '?')} 列不足", fix="六列齐全"))
                    continue
                _id, _dec, conclusion, source, impact, status = r[:6]
                if any(_empty(x) for x in (conclusion, source, impact, status)):
                    problems.append(_ew(f"{label} 决策 {_id} 缺结论/来源/影响产物/状态",
                                        fix="填满必填列"))
                if not _impact_ok(impact):
                    problems.append(_ew(
                        f"{label} 决策 {_id} 影响产物 {impact!r} 未含允许标记",
                        why="影响产物须含 spec|design|contract|AS|test|ops|adr",
                        fix="改用允许的产物角色名"))
                if status.strip().lower() not in CC_DECISION_STATUS:
                    problems.append(_ew(f"{label} 决策 {_id} 状态 {status!r} 非法",
                                        fix="状态 ∈ open|decided|superseded"))

        sec6 = _h2_section(text, "DoR")
        if sec6 is None:
            problems.append(_ew(f"{label} 缺 §6 DoR", fix="补 DoR 复选框"))
        else:
            checked = len(re.findall(r"^\s*[-*]\s*\[x\]", sec6, re.I | re.M))
            # 旧 6 项仍可过；含画像/REQ 新项时须满 8
            has_profile_dor = "需求画像已定" in sec6
            has_req_dor = "REQ 条目已编号" in sec6 or "REQ条目已编号" in sec6
            need = 8 if (has_profile_dor or has_req_dor) else 6
            if checked < need:
                problems.append(_ew(f"{label} DoR 已勾选 {checked}/{need}",
                                    why=f"DoR {need} 项须全部 [x]", fix="勾选全部项"))
            if has_profile_dor is False and "需求画像" in text:
                problems.append(_ew(f"{label} DoR 缺「需求画像已定」",
                                    fix="DoR 增加并勾选 需求画像已定"))
            if has_req_dor is False and _h2_section(text, "需求条目") is not None:
                problems.append(_ew(f"{label} DoR 缺「REQ 条目已编号」",
                                    fix="DoR 增加并勾选 REQ 条目已编号"))
        notes.append(f"{label}: checked")

    if not found:
        report.add("clarify", SKIP, ["未找到活动 change 的 clarify.md"])
    else:
        report.add("clarify", FAIL if problems else PASS,
                   notes + ([_ew("clarify 形状核对未通过")] if problems else []) + problems)



def check_ambiguity_scan(root, cfg, report):
    """歧义扫描 / 示例映射 / 问题召回双统计（advisory；--strict 升 FAIL）。"""
    problems, notes, found = [], [], 0
    for d in change_dirs(root):
        path = os.path.join(d, "clarify.md")
        if not os.path.isfile(path):
            continue
        found += 1
        name = os.path.basename(d)
        text = open(path, encoding="utf-8").read()
        label = f"{name}/clarify.md"
        profile = _parse_profile_kv(text)
        risk = (profile.get("风险等级") or "").strip().lower()
        unknown = (profile.get("未知度") or "").strip().lower()
        applicable = unknown in ("medium", "high") or risk in ("high", "critical")

        sec_amb = _h2_section(text, "歧义扫描")
        if sec_amb is None:
            problems.append(_ew(f"{label} 缺 §2′ 歧义扫描", fix="按模板补 ## 2′. 歧义扫描"))
        else:
            na_hit, na_reason = _cc_na_marker(sec_amb)
            grows = [r for r in _md_data_rows(sec_amb, skip_first_cells={"#"})
                     if re.fullmatch(r"\d+", (r[0] or "").strip())]
            if applicable:
                if na_hit:
                    problems.append(_ew(
                        f"{label} §2′ 在适用条件下写了 N/A",
                        why=f"未知度={unknown} 风险={risk} 须 ≥4 行",
                        fix="删除 N/A 并填歧义扫描表"))
                elif len(grows) < 4:
                    problems.append(_ew(
                        f"{label} §2′ 数据行={len(grows)}（适用时须 ≥4）",
                        fix="补齐歧义行"))
                else:
                    classes = set()
                    for r in grows:
                        if len(r) < 6:
                            problems.append(_ew(f"{label} §2′ 行 {r[0]} 列不足", fix="六列齐全"))
                            continue
                        cls = (r[1] or "").strip()
                        if cls not in CC_AMB_CLASSES:
                            problems.append(_ew(
                                f"{label} §2′ 行 {r[0]} 歧义类 {cls!r} 非法",
                                fix=f"∈ {list(CC_AMB_CLASSES)}"))
                        else:
                            classes.add(cls)
                        example = (r[4] or "").strip()
                        if not (re.search(r"(?i)when|WHEN|当", example) and re.search(r"(?i)then|THEN|则", example)):
                            problems.append(_ew(
                                f"{label} §2′ 行 {r[0]} 变成例子须含 WHEN/THEN（或 当/则）",
                                fix="改写成 WHEN…THEN…"))
                        disp = (r[5] or "").strip()
                        if _empty(disp):
                            problems.append(_ew(f"{label} §2′ 行 {r[0]} 处置为空",
                                                fix="写 Q-id / A-id / 接受"))
                        elif not (re.search(r"Q\d+", disp, re.I) or re.search(r"A\d+", disp, re.I)
                                  or "接受" in disp):
                            problems.append(_ew(
                                f"{label} §2′ 行 {r[0]} 处置未落到 Q/A/接受",
                                fix="处置含 Q-id 或 A-id 或「接受」"))
                    if len(grows) >= 4 and len(classes) < 2:
                        problems.append(_ew(
                            f"{label} §2′ 覆盖类数={len(classes)}（须 ≥2）",
                            fix="覆盖至少两类歧义"))
            else:
                if not na_hit and not grows:
                    problems.append(_ew(
                        f"{label} §2′ 不适用时须 N/A+理由或保留表",
                        fix="写 > N/A: 理由"))
                elif na_hit and _empty(na_reason):
                    problems.append(_ew(f"{label} §2′ N/A 无理由", fix="补理由"))

        sec_ex = _h2_section(text, "示例映射")
        if sec_ex is None:
            problems.append(_ew(f"{label} 缺 §2″ 示例映射", fix="按模板补 ## 2″. 示例映射"))
        else:
            na_hit, na_reason = _cc_na_marker(sec_ex)
            erows = [r for r in _md_data_rows(sec_ex)
                     if (r[0] or "").strip().upper().startswith("REQ")]
            # P0 REQ ids from 需求条目
            req_sec = _h2_section(text, "需求条目")
            p0_ids = []
            if req_sec:
                for r in _md_data_rows(req_sec):
                    if len(r) >= 4 and (r[0] or "").upper().startswith("REQ"):
                        if (r[3] or "").strip().upper() == "P0":
                            p0_ids.append((r[0] or "").strip())
            if applicable or p0_ids:
                if na_hit and p0_ids:
                    problems.append(_ew(
                        f"{label} §2″ 有 P0 REQ 却 N/A",
                        fix="为每个 P0 给例子"))
                mapped = {(r[0] or "").strip() for r in erows}
                for rid in p0_ids:
                    if rid not in mapped:
                        problems.append(_ew(
                            f"{label} §2″ 缺 P0 {rid} 的例子",
                            fix="补示例映射行"))
                for r in erows:
                    if len(r) < 5:
                        problems.append(_ew(f"{label} §2″ {(r[0] if r else '?')} 列不足",
                                            fix="五列齐全"))
                        continue
                    ex = (r[2] or "").strip()
                    if not (re.search(r"(?i)when|WHEN|当", ex) and re.search(r"(?i)then|THEN|则", ex)):
                        problems.append(_ew(
                            f"{label} §2″ {r[0]} 例子须含 WHEN/THEN（或 当/则）",
                            fix="改写可判定例子"))
                    if any(bad in ex for bad in CC_AMB_BAD_EXAMPLE):
                        problems.append(_ew(
                            f"{label} §2″ {r[0]} 例子不可判定（含模糊措辞）",
                            fix="换成用户可判断的 WHEN/THEN"))
                    if _empty(r[4]):
                        problems.append(_ew(f"{label} §2″ {r[0]} 落到列为空",
                                            fix="写 Q-id / AS-id / Non-Goal"))

        sec7 = _h2_section(text, "问题召回")
        if sec7 is None:
            problems.append(_ew(f"{label} 缺 §7 问题召回双统计",
                                fix="补 ## 7. 问题召回双统计"))
        else:
            rows = _md_data_rows(sec7)
            labels = {(r[0] or "").strip(): r for r in rows if r}
            for key in ("漏问", "加戏"):
                if key not in labels:
                    problems.append(_ew(f"{label} §7 缺「{key}」计数行",
                                        fix="漏问与加戏各一行"))
                else:
                    cnt = (labels[key][1] if len(labels[key]) > 1 else "").strip()
                    if _empty(cnt):
                        problems.append(_ew(f"{label} §7 {key} 计数为空",
                                            fix="写数字或 0（已核对）"))
            notes.append(f"{label}: ambiguity-scan checked")

    if not found:
        report.add("ambiguity-scan", SKIP, ["未找到活动 change 的 clarify.md"])
    else:
        st = _advisory_status("ambiguity-scan", problems)
        lines = notes + (_advisory_prefix(problems) if problems else [])
        if problems and st == PASS:
            lines = _advisory_prefix(problems) + notes
        report.add("ambiguity-scan", st, lines if lines else notes)


_IMPL_TICKET_HEAD = re.compile(
    r"(?m)^#{2,3}\s*(?:(?:\d+\.\s*)?(T\d+)\s*[—\-:：]\s*(.+))$"
)
_IMPL_SKIP_TITLE = re.compile(
    r"(W0|Walking\s*Skeleton|闭环|测试一体化|联调|发布|冒烟)", re.I
)
_IMPL_BLOCK_HEADS = (
    ("改前读路径", re.compile(r"(?m)^#{2,4}\s*.*改前读路径")),
    ("改中走真实入口", re.compile(r"(?m)^#{2,4}\s*.*改中走真实入口")),
    ("改后验可用验可读", re.compile(r"(?m)^#{2,4}\s*.*改后验可用验可读")),
)
_PATH_LINE = re.compile(r"[A-Za-z0-9_./\-]+\.[A-Za-z0-9]+\s*:\s*\d+")


def _split_impl_tickets(text):
    """返回 [(tid, title, body), ...]；仅 Txx 实现票。"""
    matches = list(_IMPL_TICKET_HEAD.finditer(text))
    out = []
    for i, m in enumerate(matches):
        tid = m.group(1)
        title = (m.group(2) or "").strip()
        if _IMPL_SKIP_TITLE.search(title) or _IMPL_SKIP_TITLE.search(tid):
            continue
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        # also stop before ## 闭环 / ## W0 / ## 4. 闭环 etc if closer
        body = text[m.end():end]
        out.append((tid, title, body))
    return out


def _impl_block_body(ticket_body, head_re):
    m = head_re.search(ticket_body)
    if not m:
        return None
    rest = ticket_body[m.end():]
    nxt = re.search(r"(?m)^#{2,4}\s+", rest)
    return rest[:nxt.start()] if nxt else rest


def check_implement_trace(root, cfg, report):
    """实现票三动作（改前/改中/改后）形状核（advisory；--strict 升 FAIL）。"""
    problems, notes, found = [], [], 0
    for d in change_dirs(root):
        path = os.path.join(d, "execution-contract.md")
        if not os.path.isfile(path):
            continue
        found += 1
        name = os.path.basename(d)
        text = open(path, encoding="utf-8").read()
        label = f"{name}/execution-contract.md"
        # 整表 N/A（文档类）
        na = re.search(
            r"(?im)>\s*implement-trace\s*N/A\s*[:：]\s*(.+)",
            text,
        )
        if na and not _empty(na.group(1).strip()):
            notes.append(f"{label}: implement-trace 整表 N/A（{na.group(1).strip()[:80]}）")
            continue
        # 兼容「文档类」「三动作 N/A」整表声明
        na2 = re.search(
            r"(?im)>\s*(?:三动作|实现票三动作)\s*N/A\s*[:：]\s*(.+)",
            text,
        )
        if na2 and not _empty(na2.group(1).strip()):
            notes.append(f"{label}: 三动作整表 N/A（{na2.group(1).strip()[:80]}）")
            continue

        tickets = _split_impl_tickets(text)
        if not tickets:
            notes.append(f"{label}: 无实现票 Txx，跳过三动作核")
            continue
        for tid, title, body in tickets:
            tlabel = f"{label}#{tid}"
            blocks = {}
            for bname, bre in _IMPL_BLOCK_HEADS:
                bb = _impl_block_body(body, bre)
                if bb is None or _empty(bb.strip()):
                    problems.append(_ew(
                        f"{tlabel} 缺「{bname}」块或为空",
                        fix="按 execution-contract 模板补三块"))
                else:
                    blocks[bname] = bb
            if len(blocks) < 3:
                continue
            pre = blocks["改前读路径"]
            # CodeGraph：整块命中 codegraph，或「CodeGraph」行写 N/A（不得用其它行的 N/A 顶替）
            cg_ok = bool(re.search(r"(?i)codegraph", pre)) or bool(re.search(
                r"(?im)^\s*[-*]\s*\*?\*?CodeGraph[^\n]*N/A\s*[:：]", pre))
            if not cg_ok:
                problems.append(_ew(
                    f"{tlabel} 改前须含 codegraph 或 N/A+理由",
                    fix="写 CodeGraph 命令摘要或 N/A: 理由"))
            # 复用：path:line，或「复用」行写 N/A（不得用盲区等其它行的 N/A 顶替）
            reuse_na = bool(re.search(
                r"(?im)^\s*[-*]\s*\*?\*?复用[^\n]*N/A\s*[:：]", pre))
            if not (_PATH_LINE.search(pre) or reuse_na):
                problems.append(_ew(
                    f"{tlabel} 复用须含 path:line 或 N/A+理由",
                    fix="写 path:line 或 复用实现 N/A: 理由"))
            mid = blocks["改中走真实入口"]
            if not re.search(r"红", mid):
                problems.append(_ew(
                    f"{tlabel} 改中须含红证据指针",
                    fix="写失败用例名 + 红输出指针"))
            if not (re.search(r"正常", mid) and re.search(r"失败", mid)):
                problems.append(_ew(
                    f"{tlabel} 改中须同时出现「正常」与「失败」",
                    fix="实现后正常 1 次 + 失败 1 次"))
            post = blocks["改后验可用验可读"]
            if not (re.search(r"漏掉", post) and re.search(r"新增", post)):
                problems.append(_ew(
                    f"{tlabel} 改后须含漏掉/新增（可写「无」）",
                    fix="写 diff vs 影响面两行"))
            if not re.search(r"维护任务", post):
                problems.append(_ew(
                    f"{tlabel} 改后缺可读性维护任务",
                    fix="写独立评审者维护任务"))
            notes.append(f"{tlabel}: implement-trace checked")

    if not found:
        report.add("implement-trace", SKIP, ["未找到活动 change 的 execution-contract.md"])
    else:
        st = _advisory_status("implement-trace", problems)
        lines = notes + (_advisory_prefix(problems) if problems else [])
        if problems and st == PASS:
            lines = _advisory_prefix(problems) + notes
        report.add("implement-trace", st, lines if lines else notes)


def check_assumptions(root, cfg, report):
    problems, notes, found = [], [], 0
    for d in change_dirs(root):
        path = os.path.join(d, "assumptions.md")
        if not os.path.isfile(path):
            continue
        found += 1
        name = os.path.basename(d)
        text = open(path, encoding="utf-8").read()
        rows = [r for r in _md_data_rows(text) if (r[0] or "").strip().upper().startswith("A")]
        if not rows:
            problems.append(_ew(f"{name}/assumptions.md 无数据行", fix="补假设或删除空文件"))
        else:
            _validate_assumption_rows(rows, f"{name}/assumptions.md", problems)
        notes.append(f"{name}/assumptions.md: {len(rows)} 行")
    if not found:
        report.add("assumptions", SKIP, ["未找到活动 change 的 assumptions.md"])
    else:
        report.add("assumptions", FAIL if problems else PASS,
                   notes + problems)


_SO_STEP_MARK = {
    "1": "①", "①": "①", "一": "①",
    "2": "②", "②": "②", "二": "②",
    "3": "③", "③": "③", "三": "③",
    "4": "④", "④": "④", "四": "④",
}


def _so_step_id(cell):
    s = (cell or "").strip()
    if not s:
        return None
    head = s[0]
    if head in _SO_STEP_MARK:
        return _SO_STEP_MARK[head]
    m = re.match(r"^([1-4①②③④])", s)
    if m:
        return _SO_STEP_MARK.get(m.group(1), m.group(1))
    return None


def check_selection_order(root, cfg, report):
    """选型顺序四步闸（advisory；--strict 升 FAIL）。"""
    problems, notes, found = [], [], 0
    for d in change_dirs(root):
        path = os.path.join(d, "selection-matrix.md")
        if not os.path.isfile(path):
            continue
        found += 1
        name = os.path.basename(d)
        text = open(path, encoding="utf-8").read()
        label = f"{name}/selection-matrix.md"
        na_hit, na_reason = _cc_na_marker(text)
        if na_hit:
            if not na_reason:
                problems.append(_ew(f"{label} N/A 理由为空",
                                    fix="写 > N/A: <非空理由>"))
            elif not re.search(r"沿用", na_reason):
                problems.append(_ew(
                    f"{label} N/A 须含「沿用现状」判定一句话",
                    why="非技术选型可整节 N/A，但 ② 沿用判定仍须一句话",
                    fix="在 N/A 理由内写沿用现状判定"))
            else:
                notes.append(f"{label}: selection-order N/A ok")
            continue

        sec0 = _h2_section(text, "选型顺序")
        if sec0 is None:
            problems.append(_ew(f"{label} 缺 §0 选型顺序",
                                fix="按模板补 ## 0. 选型顺序（四步闸）"))
            continue

        rows = _md_data_rows(sec0, skip_first_cells={"步"})
        by_step = {}
        for r in rows:
            sid = _so_step_id(r[0] if r else "")
            if sid:
                by_step[sid] = r
        for need in ("①", "②", "③", "④"):
            if need not in by_step:
                problems.append(_ew(f"{label} §0 缺步骤 {need}",
                                    fix="固定四行 ①②③④"))
        for sid, r in by_step.items():
            exit_cond = (r[2] if len(r) > 2 else "").strip()
            if _empty(exit_cond):
                problems.append(_ew(f"{label} §0 {sid} 退出条件为空",
                                    fix="填写退出条件列"))

        r3 = by_step.get("③")
        if r3:
            blob3 = " ".join((c or "") for c in r3)
            triggered = bool(re.search(r"外查|改变", blob3)) and not re.search(
                r"未触发", blob3)
            if re.search(r"未触发", blob3):
                if not re.search(r"理由|因为|由于|本地|足够|不依赖|无缺口", blob3):
                    # 「未触发: …」本身带理由即可
                    if not re.search(r"未触发\s*[:：]\s*\S", blob3):
                        problems.append(_ew(
                            f"{label} §0 ③ 未触发须写理由",
                            fix="写 未触发: <理由>"))
            elif triggered or re.search(r"http|https|docs\.|官方|外查", blob3, re.I):
                if "改变" not in blob3:
                    problems.append(_ew(
                        f"{label} §0 ③ 外查证据须含「改变哪个选择」",
                        why="每项外查必须回答改变哪个选择",
                        fix="写清改变哪个候选/选择"))

        sec2 = _h2_section(text, "候选")
        if sec2 is not None:
            cands = _md_data_rows(sec2, skip_first_cells={"候选"})
            blob = " ".join(
                " ".join((c or "") for c in r[:3]) for r in cands
            )
            if cands and not re.search(r"沿用|最小扩展", blob):
                problems.append(_ew(
                    f"{label} 候选须含本地基线（沿用现状 / 最小扩展）",
                    why="默认本地优先；禁止仅列外部中间件",
                    fix="补沿用现状 / 最小扩展候选"))

        sec6 = _h2_section(text, "Spike")
        sec5 = _h2_section(text, "Kill criteria")
        if sec6 is not None:
            if re.search(r"未验证|假设未|未跑|未实测|待验证", sec6):
                kill_body = (sec5 or "").strip()
                kill_empty = (
                    not kill_body
                    or re.fullmatch(r"(?s)\s*(?:无|#.*)?\s*", kill_body)
                    or (re.search(r"(?m)^>\s*无\s*$", kill_body)
                        and not re.search(r"(?m)^[-*]\s+\S", kill_body))
                )
                # 仅「无」一行也算空
                if kill_body and re.fullmatch(
                        r"(?s)\s*(?:#.*\n)?\s*无\s*", kill_body):
                    kill_empty = True
                if not sec5 or kill_empty:
                    problems.append(_ew(
                        f"{label} Spike 结论未验证时 Kill criteria 须非空",
                        fix="补 Kill 条件或完成 Spike 验证"))

        notes.append(f"{label}: selection-order checked")

    if not found:
        report.add("selection-order", SKIP,
                   ["未找到活动 change 的 selection-matrix.md"])
    else:
        st = _advisory_status("selection-order", problems)
        lines = notes + (_advisory_prefix(problems) if problems else [])
        if problems and st == PASS:
            lines = _advisory_prefix(problems) + notes
        report.add("selection-order", st, lines if lines else notes)



_FAULT_SIGNALS = ("S1", "S2", "S3", "S4", "S5", "S6", "S7")
_FAULT_FLAKY = re.compile(r"线程刚好醒来|刚好醒来|碰巧成功|偶尔失败|sleep\s*\(|Thread\.sleep")
_FAULT_LEVELS = {"L1", "L2", "L3"}


def check_fault_derivation(root, cfg, report):
    """结构性风险故障推导 + 反向验证（advisory；--strict 升 FAIL）。"""
    problems, notes, found = [], [], 0
    for d in change_dirs(root):
        path = os.path.join(d, "test-strategy.md")
        if not os.path.isfile(path):
            continue
        found += 1
        name = os.path.basename(d)
        text = open(path, encoding="utf-8").read()
        label = f"{name}/test-strategy.md"

        # 风险：§1 含「高」
        sec1 = _h2_section(text, "风险分层") or _h2_section(text, "风险")
        high_risk = bool(sec1 and re.search(r"\|[^|\n]*高[^|\n]*\|", sec1))

        sec4p = _h2_section(text, "结构性风险") or _h2_section(text, "故障推导")
        sec4pp = _h2_section(text, "反向验证")

        # whole-file / section N/A
        na_hit, na_reason = _cc_na_marker(sec4p or text[:400] if sec4p is None else sec4p)
        if sec4p is None:
            # try N/A at top of file for fault-derivation
            na_file = re.search(r"(?im)>\s*fault-derivation\s*N/A\s*[:：]\s*(.+)", text)
            if na_file and not _empty(na_file.group(1)):
                notes.append(f"{label}: fault-derivation 整表 N/A")
                continue
            if high_risk:
                problems.append(_ew(f"{label} 高风险缺 §4′ 结构性风险/故障推导",
                                    fix="补 ## 4′. 结构性风险 → 用例 → 断言"))
            else:
                # low risk without section: require explicit N/A or treat as missing lightly
                problems.append(_ew(f"{label} 缺 §4′ 故障推导表（或 fault-derivation N/A）",
                                    fix="补 §4′ 七信号表或 > fault-derivation N/A: 理由"))
            continue

        na_sec, na_reason = _cc_na_marker(sec4p)

        rows = [r for r in _md_data_rows(sec4p, skip_first_cells={"信号 ID", "信号ID", "#"})
                if r and re.match(r"^S[1-7]$", (r[0] or "").strip(), re.I)]
        if not rows:
            if na_sec:
                if _empty(na_reason):
                    problems.append(_ew(f"{label} §4′ N/A 无理由", fix="写 > N/A: 理由"))
                else:
                    notes.append(f"{label}: §4′ N/A ok")
                continue
        elif na_sec:
            problems.append(_ew(
                f"{label} §4′ N/A 不得与七信号数据行并存",
                why="N/A 只能整节使用；与数据行并存会静默关掉断言/反向校验",
                fix="删除 > N/A 行，或删除七信号表只留 N/A"))
        by_id = {(r[0] or "").strip().upper(): r for r in rows}
        triggered = []
        for sid in _FAULT_SIGNALS:
            if sid not in by_id:
                problems.append(_ew(f"{label} §4′ 缺 {sid} 行", fix="固定七信号 S1–S7 逐行"))
                continue
            r = by_id[sid]
            if len(r) < 8:
                problems.append(_ew(f"{label} §4′ {sid} 列不足（须 8）",
                                    fix="信号|识别|触发证据|用例|断言|层次|环境|AS-id"))
                continue
            evid = (r[2] or "").strip()
            case = (r[3] or "").strip()
            assertion = (r[4] or "").strip()
            level = (r[5] or "").strip().upper()
            as_id = (r[7] or "").strip()
            if _empty(evid):
                problems.append(_ew(f"{label} §4′ {sid} 触发证据为空",
                                    fix="写触发证据或 未触发: 理由"))
            elif re.search(r"未触发", evid):
                if not re.search(r"未触发\s*[:：]\s*\S", evid):
                    problems.append(_ew(f"{label} §4′ {sid} 未触发须写理由",
                                        fix="未触发: <理由>"))
            else:
                triggered.append(sid)
                if _empty(case):
                    problems.append(_ew(f"{label} §4′ {sid} 应推导用例为空", fix="填用例"))
                if _empty(assertion):
                    problems.append(_ew(f"{label} §4′ {sid} 断言口径为空", fix="填可观察断言"))
                elif _FAULT_FLAKY.search(assertion):
                    problems.append(_ew(f"{label} §4′ {sid} 断言含反 flaky 禁语",
                                        why="禁止「线程刚好醒来」类表述",
                                        fix="改为可观察最终状态/计数/时延"))
                elif re.search(
                        r"方法返回成功|返回成功即可|只断言成功|验证成功|^(成功|通过|ok|OK)$",
                        assertion):
                    problems.append(_ew(f"{label} §4′ {sid} 断言不可只写返回成功",
                                        fix="写可观察最终状态等"))
                if level not in _FAULT_LEVELS:
                    problems.append(_ew(f"{label} §4′ {sid} 层次 {level!r} 非法",
                                        fix="L1 / L2 / L3"))
                if _empty(as_id) or not re.search(r"AS-|N/A", as_id, re.I):
                    problems.append(_ew(f"{label} §4′ {sid} 绑定 AS-id 不可解析",
                                        fix="写 AS-… 或 N/A: 理由"))

        if high_risk and not triggered and not any(
                re.search(r"未触发", (by_id.get(s, [""]*3)[2] if s in by_id else ""))
                for s in _FAULT_SIGNALS):
            pass  # already covered by per-row

        # §4″
        if sec4pp is None:
            if triggered or high_risk:
                problems.append(_ew(f"{label} 缺 §4″ 反向验证",
                                    fix="补 ## 4″. 反向验证（触发时 ≥1 行抓住）"))
        else:
            na2, na2r = _cc_na_marker(sec4pp)
            if na2:
                if triggered:
                    problems.append(_ew(f"{label} §4″ 有触发信号却 N/A",
                                        fix="删 N/A 并填抓住行"))
                elif _empty(na2r):
                    problems.append(_ew(f"{label} §4″ N/A 无理由", fix="补理由"))
            else:
                rrows = [r for r in _md_data_rows(sec4pp, skip_first_cells={"变异"})
                         if r and not _empty(r[0])]
                if (triggered or high_risk) and len(rrows) < 1:
                    problems.append(_ew(f"{label} §4″ 须 ≥1 行（有触发时）",
                                        fix="补变异→抓住行"))
                for r in rrows:
                    if len(r) < 4:
                        problems.append(_ew(f"{label} §4″ 行列不足",
                                            fix="变异|用例|结果|结论"))
                        continue
                    conc = (r[3] or "").strip()
                    if conc != "抓住":
                        problems.append(_ew(f"{label} §4″ 结论须为「抓住」（当前 {conc!r}）",
                                            fix="改结论为 抓住 或修测试"))
                    if _empty(r[2]):
                        problems.append(_ew(f"{label} §4″ 实际结果为空",
                                            fix="写命令+输出"))

        # §4‴ 分布式/并发场景推导：risk-profile 的 concurrency-distributed=是 时强制
        distributed = False
        rp_path = os.path.join(d, "risk-profile.md")
        if os.path.isfile(rp_path):
            for ln in open(rp_path, encoding="utf-8"):
                if "concurrency-distributed" in ln:
                    cells = _cells(ln)
                    if len(cells) >= 3 and cells[2].strip() == "是":
                        distributed = True
        sec43 = (_h2_section(text, "分布式") or _h2_section(text, "并发场景")
                 or _h2_section(text, "并发 / 分布式"))
        if distributed:
            if sec43 is None:
                problems.append(_ew(
                    f"{label} 分布式信号命中但缺 §4‴ 分布式/并发场景推导",
                    fix="补 ## 4‴. 分布式 / 并发场景推导"))
            else:
                na43, _ = _cc_na_marker(sec43)
                if na43:
                    problems.append(_ew(f"{label} §4‴ 分布式信号命中却 N/A",
                                        fix="删 N/A 并逐场景推导"))
                else:
                    drows = [
                        r for r in _md_data_rows(sec43, skip_first_cells={"场景 ID"})
                        if r and re.match(r"^D[1-7]$", (r[0] or "").strip(), re.I)
                    ]
                    by_d = {(r[0] or "").strip().upper(): r for r in drows}
                    for did in ("D1", "D2", "D3", "D4", "D5", "D6", "D7"):
                        r = by_d.get(did)
                        if not r:
                            problems.append(_ew(f"{label} §4‴ 缺 {did} 行",
                                                fix="固定 D1–D7 逐行"))
                            continue
                        if len(r) < 9:
                            problems.append(_ew(f"{label} §4‴ {did} 列不足（须 9）",
                                                fix="场景|触发证据|用例|断言|层次|环境|AS|状态"))
                            continue
                        evid = (r[2] or "").strip()
                        case = (r[3] or "").strip()
                        assertion = (r[4] or "").strip()
                        level = (r[5] or "").strip().upper()
                        as_id = (r[7] or "").strip()
                        state = (r[8] or "").strip()
                        if _empty(evid):
                            problems.append(_ew(f"{label} §4‴ {did} 触发信号/证据为空",
                                                fix="写触发证据或 未触发: 理由"))
                        elif re.search(r"未触发", evid) and not re.search(
                                r"未触发\s*[:：]\s*\S", evid):
                            problems.append(_ew(f"{label} §4‴ {did} 未触发须写理由",
                                                fix="未触发: <理由>"))
                        elif not re.search(r"未触发", evid):
                            if _empty(case):
                                problems.append(_ew(f"{label} §4‴ {did} 应推导用例为空",
                                                    fix="填用例"))
                            if _empty(assertion) or re.search(
                                    r"方法返回成功|返回成功即可|只断言成功|验证成功|"
                                    r"^(成功|通过|ok|OK)$", assertion):
                                problems.append(_ew(f"{label} §4‴ {did} 断言不可观察",
                                                    fix="写最终状态/计数/积压恢复时间"))
                            if level not in _FAULT_LEVELS:
                                problems.append(_ew(f"{label} §4‴ {did} 层次 {level!r} 非法",
                                                    fix="L1 / L2 / L3"))
                            if not re.search(r"AS-|N/A", as_id, re.I):
                                problems.append(_ew(f"{label} §4‴ {did} 绑定 AS-id 不可解析",
                                                    fix="写 AS-… 或 N/A: 理由"))
                            if state.lower() not in ("planned", "passing", "gap", "n/a"):
                                problems.append(_ew(f"{label} §4‴ {did} 状态 {state!r} 非法",
                                                    fix="planned / passing / gap / N/A"))
        elif sec43 is not None:
            na43, _ = _cc_na_marker(sec43)
            if not na43:
                for r in _md_data_rows(sec43, skip_first_cells={"场景 ID"}):
                    if r and re.match(r"^D[1-7]$", (r[0] or "").strip(), re.I) and len(r) < 9:
                        problems.append(_ew(f"{label} §4‴ {r[0]} 列不足（须 9）",
                                            fix="场景|触发证据|用例|断言|层次|环境|AS|状态"))

        notes.append(f"{label}: fault-derivation checked"
                     f"（触发 {len(triggered)}/{len(_FAULT_SIGNALS)}"
                     f"{'；分布式场景已核对' if distributed else ''}）")

    if not found:
        report.add("fault-derivation", SKIP,
                   ["未找到活动 change 的 test-strategy.md"])
    else:
        st = _advisory_status("fault-derivation", problems)
        lines = notes + (_advisory_prefix(problems) if problems else [])
        if problems and st == PASS:
            lines = _advisory_prefix(problems) + notes
        report.add("fault-derivation", st, lines if lines else notes)



def check_selection(root, cfg, report):
    problems, notes, found = [], [], 0
    for d in change_dirs(root):
        path = os.path.join(d, "selection-matrix.md")
        if not os.path.isfile(path):
            continue
        found += 1
        name = os.path.basename(d)
        text = open(path, encoding="utf-8").read()
        label = f"{name}/selection-matrix.md"
        na_hit, na_reason = _cc_na_marker(text)
        if na_hit:
            if not na_reason:
                problems.append(_ew(f"{label} N/A 理由为空",
                                    fix="写 > N/A: <非空理由>"))
            else:
                notes.append(f"N/A: {na_reason}")
            continue

        sec1 = _h2_section(text, "评价标准")
        if sec1 is None:
            problems.append(_ew(f"{label} 缺 §1 评价标准", fix="补评价标准表"))
            std_rows = []
        else:
            std_rows = _md_data_rows(sec1, skip_first_cells={"标准"})
            if len(std_rows) < 3:
                problems.append(_ew(f"{label} 标准行={len(std_rows)}<3", fix="至少 3 条标准"))
            for r in std_rows:
                if len(r) < 5:
                    problems.append(_ew(f"{label} 标准行列不足", fix="标准|来源|权重|硬/软|说明"))
                    continue
                weight, soft = r[2].strip(), r[3].strip()
                if soft not in ("硬", "软"):
                    problems.append(_ew(f"{label} 标准 {r[0]!r} 硬/软={soft!r}",
                                        fix="硬/软 ∈ {硬, 软}"))
                if soft == "软":
                    if not re.fullmatch(r"[1-5]", weight):
                        problems.append(_ew(f"{label} 软标准 {r[0]!r} 权重须为 1–5 整数",
                                            fix=f"当前={weight!r}"))
                elif soft == "硬" and weight not in ("—", "-", "–", ""):
                    # 硬标准权重可为 —
                    if not re.fullmatch(r"[1-5]", weight) and weight not in ("—", "-", "–"):
                        problems.append(_ew(f"{label} 硬标准 {r[0]!r} 权重非法 {weight!r}",
                                            fix="硬标准权重用 —"))

        sec2 = _h2_section(text, "候选")
        if sec2 is None:
            problems.append(_ew(f"{label} 缺 §2 候选", fix="补候选表"))
            cands = []
        else:
            cands = _md_data_rows(sec2, skip_first_cells={"候选"})
            if len(cands) < 2:
                problems.append(_ew(f"{label} 候选数={len(cands)}<2", fix="至少 2 个候选"))
            for r in cands:
                if len(r) < 4 or _empty(r[3]):
                    problems.append(_ew(f"{label} 候选 {(r[0] if r else '?')} 失败模式为空",
                                        fix="填写失败模式列"))
            # 本地基线：非 N/A 时候选须含「沿用」或「最小扩展」
            blob = " ".join(
                " ".join((c or "") for c in r[:3]) for r in cands
            )
            if cands and not re.search(r"沿用|最小扩展", blob):
                problems.append(_ew(
                    f"{label} 候选须含「沿用现状」或「最小扩展」",
                    why="默认本地优先；禁止仅列外部中间件",
                    fix="补沿用现状 / 最小扩展候选，或整表 N/A"))

        cand_keys = []
        for r in cands:
            m = re.match(r"^([A-Za-z0-9]+)", (r[0] or "").strip())
            if m:
                cand_keys.append(m.group(1).upper())

        soft_names = []
        soft_weights = {}
        for r in std_rows:
            if len(r) >= 4 and r[3].strip() == "软":
                soft_names.append(r[0].strip())
                if re.fullmatch(r"[1-5]", r[2].strip()):
                    soft_weights[r[0].strip()] = int(r[2].strip())

        sec3 = _h2_section(text, "加权评分")
        if sec3 is None:
            problems.append(_ew(f"{label} 缺 §3 加权评分", fix="补加权评分表"))
        else:
            # 找评分表：含表头 标准|权重|A|...
            score_rows, header = [], None
            for ln in sec3.splitlines():
                s = ln.strip()
                if not s.startswith("|"):
                    continue
                cells = _cells(s)
                if all(re.fullmatch(r":?-{1,}:?", c.replace(" ", "")) for c in cells):
                    continue
                if cells and cells[0] in ("标准",) and "权重" in "".join(cells):
                    header = cells
                    continue
                if header is None:
                    continue
                score_rows.append(cells)
            if header is None:
                problems.append(_ew(f"{label} §3 无评分表头", fix="表头 | 标准 | 权重 | A | B | … |"))
            else:
                col_keys = [c.strip().upper() for c in header[2:]]
                for k in col_keys:
                    if k and k not in cand_keys:
                        problems.append(_ew(
                            f"{label} 评分列 {k} 在 §2 无对应候选",
                            why="删除候选后评分列仍在会不一致",
                            fix="同步候选与评分列"))
                # 加权分行
                total_row = None
                data_score_rows = []
                for r in score_rows:
                    if not r:
                        continue
                    if "加权分" in r[0]:
                        total_row = r
                    else:
                        data_score_rows.append(r)
                for sn in soft_names:
                    if not any(sn in (r[0] or "") for r in data_score_rows):
                        problems.append(_ew(f"{label} 软标准 {sn!r} 在 §3 无评分行",
                                            fix="为每条软标准加评分行"))
                if total_row is None:
                    problems.append(_ew(f"{label} §3 缺加权分行",
                                        fix="表末加 | **加权分** | — | … |"))
                else:
                    # 复算
                    declared = []
                    for c in total_row[2:2 + len(col_keys)]:
                        c = c.strip().replace("*", "")
                        if re.fullmatch(r"\d+", c):
                            declared.append(int(c))
                        else:
                            declared.append(None)
                    computed = [0] * len(col_keys)
                    for r in data_score_rows:
                        if len(r) < 2:
                            continue
                        # weight from row or soft_weights
                        w_raw = r[1].strip()
                        w = int(w_raw) if re.fullmatch(r"[1-5]", w_raw) else soft_weights.get(r[0].strip())
                        if w is None:
                            continue
                        for i in range(len(col_keys)):
                            if 2 + i >= len(r):
                                continue
                            sc = r[2 + i].strip()
                            if re.fullmatch(r"\d+", sc):
                                computed[i] += w * int(sc)
                    for i, (exp, got) in enumerate(zip(declared, computed)):
                        if exp is None:
                            problems.append(_ew(f"{label} 加权分列 {col_keys[i]} 非整数",
                                                fix="加权分填整数"))
                        elif exp != got:
                            problems.append(_ew(
                                f"{label} 加权分 {col_keys[i]} 声明={exp} 复算={got}",
                                why="Σ(权重×得分) 必须一致",
                                fix="更正加权分或评分单元格"))

        for needle, secname in (
                ("敏感性", "§4 敏感性"),
                ("Kill criteria", "§5 Kill criteria"),
        ):
            sec = _h2_section(text, needle)
            if sec is None or not sec.strip():
                problems.append(_ew(f"{label} 缺或空 {secname}", fix=f"填写 {secname}"))

        sec6 = _h2_section(text, "Spike")
        if sec6 is None:
            problems.append(_ew(f"{label} 缺 §6 Spike", fix="补目标/方法/结果/结论"))
        else:
            for key in ("目标", "方法", "结果", "结论"):
                if key not in sec6 or _empty(
                        re.search(r"\*\*%s\*\*[：:]\s*(.+)" % key, sec6).group(1)
                        if re.search(r"\*\*%s\*\*[：:]\s*(.+)" % key, sec6) else ""):
                    problems.append(_ew(f"{label} Spike 缺 {key}", fix="补全四字段"))

        sec7 = _h2_section(text, "ADR")
        if sec7 is None:
            problems.append(_ew(f"{label} 缺 §7 ADR", fix="补 ADR 链接段"))
        else:
            m = re.search(r"\*\*链接\*\*[：:]\s*`?([^`\n]+)`?", sec7)
            if not m:
                m = re.search(r"`([^`]+\.md)`", sec7)
            if not m:
                problems.append(_ew(f"{label} ADR 链接缺失", fix="写 **链接**: path.md"))
            else:
                link = m.group(1).strip().strip("`")
                candidates = [
                    os.path.join(root, link),
                    os.path.join(d, link),
                    os.path.normpath(os.path.join(d, link)),
                ]
                adr_path = next((p for p in candidates if os.path.isfile(p)), None)
                if adr_path is None:
                    problems.append(_ew(f"{label} ADR 文件不存在：{link}",
                                        fix="相对仓库根或 change 目录放置 ADR"))
                else:
                    adr = open(adr_path, encoding="utf-8").read()
                    has_cons = "Consequences" in adr or "后果" in adr
                    has_rev = "Revisit Triggers" in adr or "重访" in adr
                    has_fm = bool(re.search(r"(?im)^status\s*:", adr)) or bool(
                        re.search(r"(?im)^## Status", adr))
                    if not ((has_cons and has_rev) or has_fm):
                        problems.append(_ew(
                            f"{label} ADR 缺 Consequences/Revisit Triggers（且无 status）",
                            fix="补两节或 frontmatter/Status"))
        notes.append(f"{label}: checked")

    if not found:
        report.add("selection", SKIP, ["未找到活动 change 的 selection-matrix.md"])
    else:
        report.add("selection", FAIL if problems else PASS, notes + problems)


def _parse_profile_kv(clarify_text):
    """从 clarify ## 0. 需求画像 表解析字段→值。"""
    sec = _h2_section(clarify_text, "需求画像")
    if sec is None:
        return {}
    out = {}
    for r in _md_data_rows(sec, skip_first_cells={"字段"}):
        if len(r) >= 2:
            out[(r[0] or "").strip()] = (r[1] or "").strip()
    return out


def _parse_req_rows(clarify_text):
    """解析 ## 1′. 需求条目（needle=需求条目）。"""
    sec = _h2_section(clarify_text, "需求条目")
    if sec is None:
        return []
    rows = []
    for r in _md_data_rows(sec, skip_first_cells={"REQ-ID", "REQ ID", "ID"}):
        if not r:
            continue
        rid = (r[0] or "").strip()
        if rid.upper().startswith("REQ"):
            rows.append(r)
    return rows


def _high_risk_req_ids(change_dir, coverage_rows):
    """高风险 REQ：画像风险 high/critical 的全部 REQ，或优先级 P0；无画像则兜底前缀。"""
    clarify = os.path.join(change_dir, "clarify.md")
    ids = []
    if os.path.isfile(clarify):
        text = open(clarify, encoding="utf-8").read()
        profile = _parse_profile_kv(text)
        risk = (profile.get("风险等级") or "").strip().lower()
        reqs = _parse_req_rows(text)
        for r in reqs:
            rid = (r[0] or "").strip()
            pri = (r[3] if len(r) > 3 else "").strip().upper()
            if risk in ("high", "critical") or pri in ("P0", "P0/P1", "高"):
                ids.append(rid)
            elif pri == "P1" and risk == "medium":
                ids.append(rid)
    if ids:
        return tuple(dict.fromkeys(ids))
    # 无画像/条目：仅对覆盖矩阵中出现的兜底前缀要求负样本
    present = []
    for rk in CC_HIGH_RISK_REQS_FALLBACK:
        if any((r[0] or "").strip().startswith(rk) for r in coverage_rows if r):
            present.append(rk)
    return tuple(present)


def check_coverage(root, cfg, report):
    problems, notes, found = [], [], 0
    for d in change_dirs(root):
        paths = [
            os.path.join(d, "coverage-matrix.md"),
            os.path.join(d, "evidence", "coverage-matrix.md"),
        ]
        path = next((p for p in paths if os.path.isfile(p)), None)
        if path is None:
            continue
        found += 1
        name = os.path.basename(d)
        text = open(path, encoding="utf-8").read()
        label = os.path.relpath(path, root)
        na_hit, na_reason = _cc_na_marker(text)
        if na_hit:
            if not na_reason:
                problems.append(_ew(f"{label} N/A 理由为空",
                                    fix="写 > N/A: <非空理由>"))
            else:
                notes.append(f"N/A: {na_reason}")
            continue
        rows = _md_data_rows(text, skip_first_cells={"需求 ID"})
        if not rows:
            problems.append(_ew(f"{label} 无数据行", fix="补覆盖矩阵行"))
            continue
        high_risk = _high_risk_req_ids(d, rows)
        tids, neg_count = [], 0
        risk_neg = {r: False for r in high_risk}
        for r in rows:
            if len(r) < 7:
                problems.append(_ew(f"{label} 行列数={len(r)}<7", fix="七列齐全"))
                continue
            req, _eq, boundary, tid, _lvl, evidence, status = r[:7]
            if _empty(tid):
                problems.append(_ew(f"{label} 存在空测试 ID", fix="每行唯一测试 ID"))
            else:
                if tid in tids:
                    problems.append(_ew(f"{label} 测试 ID 重复：{tid}", fix="保证唯一"))
                tids.append(tid)
            st = status.strip()
            if st not in CC_COVERAGE_STATUS:
                problems.append(_ew(f"{label} 状态 {st!r} 非法",
                                    fix="状态 ∈ planned|wired|passing|gap"))
            ev = evidence.strip()
            if ev.lower() in {x.lower() for x in CC_EVIDENCE_BAD} or _empty(ev):
                problems.append(_ew(f"{label} {tid} 证据为空/TBD/待补/—",
                                    fix="写命令+输出或证据路径"))
            if st == "passing":
                if any(p in ev for p in CC_EVIDENCE_PLACEHOLDER):
                    problems.append(_ew(
                        f"{label} {tid} passing 证据含占位标记",
                        why="passing 不得用（示例）/placeholder 冒充已执行",
                        fix="替换为实跑命令+输出，并在 test-results 登记测试 ID"))
                if not (re.search(r"`|verify\.py|pytest|mvn|npm|python3|curl|rg\b|test", ev, re.I)
                        or (tid and tid in ev)):
                    problems.append(_ew(
                        f"{label} {tid} passing 证据缺命令或测试 ID 引用",
                        fix="证据至少含可执行命令或测试 ID"))
            b = (boundary or "").strip()
            if b.startswith("负"):
                neg_count += 1
                for rk in high_risk:
                    if req.strip() == rk or req.strip().startswith(rk):
                        risk_neg[rk] = True
        if neg_count < 1:
            problems.append(_ew(f"{label} 无任何负样本行",
                                why="边界/负样本列须有以「负」开头的行",
                                fix="为高风险需求补负样本"))
        for rk, ok in risk_neg.items():
            if not ok:
                if any((r[0] or "").strip() == rk or (r[0] or "").strip().startswith(rk)
                       for r in rows if r):
                    problems.append(_ew(
                        f"{label} 高风险 {rk} 无「负」开头的边界/负样本",
                        fix=f"为 {rk} 至少一行负样本"))
        notes.append(f"{label}: {len(rows)} 行；高风险派生={list(high_risk) or '∅'}")

    if not found:
        report.add("coverage", SKIP,
                   ["未找到活动 change 的 coverage-matrix.md / evidence/coverage-matrix.md"])
    else:
        report.add("coverage", FAIL if problems else PASS, notes + problems)


def check_standards(root, cfg, report):
    std = os.path.join(root, "standards", "java.md")
    chk = os.path.join(root, "review-checklist-java.md")
    if not os.path.isfile(std) and not os.path.isfile(chk):
        report.add("standards", SKIP,
                   ["未找到 standards/java.md 与 review-checklist-java.md（M4 再决定是否 FAIL）"])
        return
    problems, notes = [], []
    if not os.path.isfile(std):
        report.add("standards", SKIP, ["未找到 standards/java.md（M4 再决定是否 FAIL）"])
        return
    if not os.path.isfile(chk):
        report.add("standards", SKIP, ["未找到 review-checklist-java.md（M4 再决定是否 FAIL）"])
        return
    st = open(std, encoding="utf-8").read()
    for i in range(1, 11):
        if not re.search(r"^##\s*%d\." % i, st, re.M):
            problems.append(_ew(f"standards/java.md 缺 §{i} 标题",
                                fix="保留 ## 1. … ## 10. 十节"))
    notes.append("standards/java.md: §1–§10 核对")
    ct = open(chk, encoding="utf-8").read()
    # find table
    rows, header_ok = [], False
    for ln in ct.splitlines():
        s = ln.strip()
        if not s.startswith("|"):
            continue
        cells = _cells(s)
        if cells and cells[0] == "检查项" and "看什么" in "".join(cells):
            header_ok = len(cells) >= 4
            continue
        if all(re.fullmatch(r":?-{1,}:?", c.replace(" ", "")) for c in cells):
            continue
        if header_ok and cells and cells[0] not in ("检查项",):
            rows.append(cells)
    if not header_ok:
        problems.append(_ew("review-checklist-java.md 表头须含 检查项|看什么|阻断？|证据",
                            fix="按模板四列表头"))
    if len(rows) < 7:
        problems.append(_ew(f"review-checklist-java.md 数据行={len(rows)}<7",
                            fix="至少 7 行检查项"))
    notes.append(f"review-checklist-java.md: {len(rows)} 行")
    report.add("standards", FAIL if problems else PASS, notes + problems)


def check_presence(root, cfg, report):
    """按活动 change 的 status 要求阶段产物文件存在；缺文件 FAIL（不解析 N/A）。"""
    dirs = change_dirs(root)
    if not dirs:
        report.add("presence", SKIP, ["未找到活动 change ⇒ 存在性核对不适用"])
        return
    problems, notes = [], []
    for d in dirs:
        name = os.path.basename(d)
        status_raw = _cv_status(d)
        status = (status_raw or "").strip().lower()
        if status == "archived":
            notes.append(f"{name}: status=archived 跳过")
            continue
        if status not in _PRESENCE_REQ:
            problems.append(_ew(
                f"{name}: status 缺失或未知（{status_raw!r}）",
                why="presence 按 status 要求产物",
                fix="在 .openspec.yaml 写 status ∈ "
                    "{aligned,designed,approved,in-progress,reviewed,archived}"))
            continue
        missing = []
        for fn in _PRESENCE_REQ[status]:
            if fn == "coverage-matrix.md":
                ok = (os.path.isfile(os.path.join(d, fn))
                      or os.path.isfile(os.path.join(d, "evidence", fn)))
            else:
                ok = os.path.isfile(os.path.join(d, fn))
            if not ok:
                missing.append(fn)
        if missing:
            for fn in missing:
                problems.append(_ew(
                    f"{name} status={status} 缺 {fn}",
                    why="阶段产物存在性 fatal；缺文件不可 SKIP 绕过",
                    fix=f"补齐 {fn}（selection/coverage 可写显式 N/A 文件）"))
        else:
            notes.append(f"{name}: status={status} 必需文件齐全")
    report.add("presence", FAIL if problems else PASS, notes + problems)


def _seed_cc_change(fixture, src_root, change=CC_CHANGE):
    """把订单导出样例拷入活动 change，供能力补全正负样本使用。

    change=CC_CHANGE 时重建目录；其它 change（如 SELFTEST_CHANGE）只合并写入，不删既有产物。
    """
    ex = os.path.join(src_root, "docs", "examples", "order-export")
    dest = os.path.join(fixture, "openspec", "changes", change)
    if change == CC_CHANGE and os.path.isdir(dest):
        shutil.rmtree(dest)
    os.makedirs(dest, exist_ok=True)
    for fn in ("clarify.md", "assumptions.md", "open-questions.md",
               "selection-matrix.md", "architecture.md", "test-strategy.md",
               "requirement-trace.md"):
        src = os.path.join(ex, fn)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(dest, fn))
    ev = os.path.join(dest, "evidence")
    os.makedirs(ev, exist_ok=True)
    shutil.copy2(os.path.join(ex, "coverage-matrix.md"),
                 os.path.join(ev, "coverage-matrix.md"))
    # Change C 样例：无执行测试 ⇒ test-results N/A；质量度量整表 N/A（样例无业务代码仓）
    with open(os.path.join(ev, "test-results.md"), "w", encoding="utf-8") as fh:
        fh.write("> N/A: 样例覆盖矩阵均为 planned，尚未执行测试\n")
    with open(os.path.join(ev, "quality-metrics.md"), "w", encoding="utf-8") as fh:
        fh.write("> N/A: 订单导出样例无独立业务代码仓量具；规则集自检见 verify selftest\n")
    # G3 追溯副本（与 G2 根文件分路径，避免 drift）
    tr = os.path.join(ex, "requirement-trace.md")
    if os.path.isfile(tr):
        shutil.copy2(tr, os.path.join(ev, "requirement-trace.md"))
    adr_src = os.path.join(ex, "adr")
    adr_dst = os.path.join(dest, "adr")
    if os.path.isdir(adr_dst):
        shutil.rmtree(adr_dst)
    shutil.copytree(adr_src, adr_dst)
    sel = os.path.join(dest, "selection-matrix.md")
    with open(sel, encoding="utf-8") as fh:
        sel_t = fh.read()
    sel_t = sel_t.replace("docs/examples/order-export/adr/0001-order-export.md",
                          "adr/0001-order-export.md")
    with open(sel, "w", encoding="utf-8") as fh:
        fh.write(sel_t)
    yaml_path = os.path.join(dest, ".openspec.yaml")
    if not os.path.isfile(yaml_path):
        with open(yaml_path, "w", encoding="utf-8") as fh:
            fh.write(f"schema: spec-driven\nname: {change}\nstatus: designed\n")
    # 仓库根 standards
    os.makedirs(os.path.join(fixture, "standards"), exist_ok=True)
    shutil.copy2(os.path.join(src_root, "standards", "java.md"),
                 os.path.join(fixture, "standards", "java.md"))
    shutil.copy2(os.path.join(src_root, "review-checklist-java.md"),
                 os.path.join(fixture, "review-checklist-java.md"))
    # implement-trace：样例夹具无 Phase 3 实现票义务 → 整表 N/A
    ec = os.path.join(dest, "execution-contract.md")
    if not os.path.isfile(ec):
        with open(ec, "w", encoding="utf-8") as fh:
            fh.write(
                f"# Execution Contract（{change} · 样例）\n\n"
                "> implement-trace N/A: 订单导出样例为能力补全夹具，无 Phase 3 实现票三动作义务\n"
            )


    # fault-derivation：样例夹具无故障推导义务 → 整表 N/A
    ts_path = os.path.join(dest, "test-strategy.md")
    if os.path.isfile(ts_path):
        with open(ts_path, encoding="utf-8") as fh:
            ts = fh.read()
        if "fault-derivation N/A" not in ts and "4′" not in ts and "4'" not in ts:
            with open(ts_path, "a", encoding="utf-8") as fh:
                fh.write("\n\n> fault-derivation N/A: 订单导出样例为能力补全夹具，无多实例/跨进程故障推导义务\n")
    else:
        os.makedirs(os.path.dirname(ts_path), exist_ok=True)
        with open(ts_path, "w", encoding="utf-8") as fh:
            fh.write("# Test Strategy\n\n> fault-derivation N/A: 订单导出样例夹具\n")
    return dest



def check_intake(root, cfg, report):
    """需求画像 + REQ 条目形状；类型/变更面驱动必答维度（advisory / --strict）。"""
    problems, notes, found = [], [], 0
    for d in change_dirs(root):
        path = os.path.join(d, "clarify.md")
        if not os.path.isfile(path):
            continue
        found += 1
        name = os.path.basename(d)
        text = open(path, encoding="utf-8").read()
        label = f"{name}/clarify.md"
        profile = _parse_profile_kv(text)
        if not profile:
            problems.append(_ew(f"{label} 缺 ## 0. 需求画像或字段表为空",
                                fix="按模板补需求画像表"))
        else:
            for fld in INTAKE_PROFILE_FIELDS:
                val = (profile.get(fld) or "").strip()
                if _empty(val):
                    problems.append(_ew(f"{label} 画像字段 {fld!r} 为空",
                                        fix="填非空值或合法枚举"))
            rtype = (profile.get("需求类型") or "").strip()
            if rtype and rtype not in CC_REQ_TYPES:
                problems.append(_ew(f"{label} 需求类型 {rtype!r} 非法",
                                    fix=f"∈ {sorted(CC_REQ_TYPES)}"))
            surfaces_raw = (profile.get("变更面") or "").strip()
            surfaces = [s.strip() for s in re.split(r"[,/，、\s]+", surfaces_raw) if s.strip()]
            for s in surfaces:
                if s not in CC_CHANGE_SURFACES:
                    problems.append(_ew(f"{label} 变更面 {s!r} 非法",
                                        fix=f"∈ {sorted(CC_CHANGE_SURFACES)}"))
            risk = (profile.get("风险等级") or "").strip().lower()
            if risk and risk not in CC_RISK_LEVELS:
                problems.append(_ew(f"{label} 风险等级 {risk!r} 非法",
                                    fix=f"∈ {sorted(CC_RISK_LEVELS)}"))
            unk = (profile.get("未知度") or "").strip().lower()
            if unk and unk not in CC_UNKNOWN_LEVELS:
                problems.append(_ew(f"{label} 未知度 {unk!r} 非法",
                                    fix=f"∈ {sorted(CC_UNKNOWN_LEVELS)}"))

            # 类型/变更面 + 画像「必答维度」→ 不得 Missing 无处置
            grid = _h2_section(text, "覆盖网格") or ""
            grows = [r for r in _md_data_rows(grid, skip_first_cells={"#"})
                     if r and re.fullmatch(r"\d+", (r[0] or "").strip())]
            dim_state = {}
            dim_by_num = {}
            for r in grows:
                if len(r) < 5:
                    continue
                num = (r[0] or "").strip()
                dim = (r[1] or "").strip()
                if len(r) >= 6:
                    st, disp = r[4].strip(), r[5].strip()
                else:
                    st, disp = r[3].strip(), r[4].strip()
                dim_state[dim] = (st, disp)
                dim_by_num[num] = dim
            required_dims = []
            for s in surfaces:
                required_dims.extend(CC_SURFACE_DIM_REQ.get(s, ()))
            if rtype == "brownfield":
                required_dims.extend(CC_SURFACE_DIM_REQ["brownfield"])
            # 画像字段「必答维度」：优先匹配已知十维全名（含「占位符/模糊表述」），
            # 再解析编号；分隔只用逗号/顿号/分号（**不**用 `/`，避免拆坏维度名）。
            must_raw = (profile.get("必答维度") or "").strip()
            remaining = must_raw
            for dim_name in sorted(CC_GRID_DIMENSIONS, key=len, reverse=True):
                if dim_name in remaining:
                    required_dims.append(dim_name)
                    remaining = remaining.replace(dim_name, ",", 1)
            for tok in re.split(r"[,，、;；]+", remaining):
                tok = tok.strip().strip("/")
                if not tok:
                    continue
                if re.fullmatch(r"\d+", tok):
                    mapped = dim_by_num.get(tok) or (
                        CC_GRID_DIMENSIONS[int(tok) - 1]
                        if 1 <= int(tok) <= len(CC_GRID_DIMENSIONS) else None)
                    if mapped:
                        required_dims.append(mapped)
                    else:
                        problems.append(_ew(
                            f"{label} 必答维度编号 {tok!r} 无法映射到网格",
                            fix="用 1–10 或完整维度名"))
                else:
                    # 未匹配已知维名的残片 → 报错（勿静默吞掉）
                    problems.append(_ew(
                        f"{label} 必答维度残片 {tok!r} 无法映射到十维",
                        why=f"profile必答={must_raw!r}",
                        fix="使用完整维度名或 1–10 编号，逗号分隔"))
            for dim in dict.fromkeys(required_dims):
                st, disp = dim_state.get(dim, ("Missing", ""))
                if st == "Missing" and (_empty(disp)
                                        or not any(k in disp for k in ("问题", "假设", "N/A"))):
                    problems.append(_ew(
                        f"{label} 必答维度 {dim!r} 为 Missing 且无处置",
                        why=f"surfaces={surfaces} type={rtype} profile必答={must_raw!r}",
                        fix="将该维 Clear/Partial，或 Missing 并写问题/假设/N/A"))

        # §0″ 意图理解卡（意图预检）。light 可精简，但每个必填项须有内容或
        # 「无（已核对：<证据>）」；Agent 推断不得写成用户确认。
        card = _h2_section(text, "意图理解卡")
        if card is None:
            problems.append(_ew(f"{label} 缺 §0″ 意图理解卡",
                                fix="按模板补 ## 0″. 意图理解卡（Intent Preflight）"))
        else:
            rows = _md_data_rows(card, skip_first_cells={"项"})
            risk_level = (profile.get("风险等级") or "").strip().lower()
            for needles in INTENT_CARD_REQUIRED:
                row = _intent_row(rows, *needles)
                name = "/".join(needles)
                if row is None:
                    problems.append(_ew(f"{label} 意图卡缺「{name}」行",
                                        fix="按模板补该行"))
                    continue
                if len(row) < 3:
                    problems.append(_ew(f"{label} 意图卡「{name}」列不足（须 ≥3）",
                                        fix="项|内容|来源/状态|证据/去向"))
                    continue
                content = (row[1] or "").strip()
                source = (row[2] or "").strip()
                evidence = (row[3] if len(row) > 3 else "").strip()
                if _empty(content):
                    problems.append(_ew(f"{label} 意图卡「{name}」内容为空",
                                        fix="填内容，或写「无（已核对：<证据>）」"))
                    continue
                if not any(t.lower() in source.lower() for t in INTENT_SOURCE_TOKENS):
                    problems.append(_ew(
                        f"{label} 意图卡「{name}」来源/状态 {source!r} 越域",
                        fix="∈ {用户确认, 仓库事实, Agent 推断, 假设, 未知, N/A, "
                            "risk-profile, assumptions, open-questions}"))
                if needles == ("Agent 推断",):
                    if "无" not in content[:3] and _empty(evidence):
                        problems.append(_ew(
                            f"{label} 意图卡 Agent 推断缺验证方式/去向",
                            fix="写验证命令或转 A-id/Q-id；不得当已确认事实"))
                    if "已确认" in source and _empty(evidence):
                        problems.append(_ew(
                            f"{label} 意图卡 Agent 推断不得标已确认（无证据）",
                            fix="改为「Agent 推断」并附验证方式"))
                if needles == ("未决决策",):
                    if (not re.search(r"无\s*[（(]\s*已核对", content)
                            and not INTENT_UNAMBIGUOUS_CLOSE.search(content + " " + evidence)):
                        problems.append(_ew(
                            f"{label} 意图卡未决决策未标 Q/OQ/A/N/A",
                            fix="挂 Q-id/OQ-id/A-id，或写「无（已核对：<证据>）」"))
                if needles == ("非目标",):
                    if content.strip() in ("无", "N/A", "—", "-") or (
                            content.startswith("无") and "已核对" not in content):
                        problems.append(_ew(
                            f"{label} 意图卡非目标写「无」但无理由",
                            fix="写「无（已核对：<证据>）」或列出非目标"))
                if needles == ("风险",):
                    if risk_level in ("high", "critical") and not INTENT_EVIDENCE.search(
                            content):
                        problems.append(_ew(
                            f"{label} 意图卡风险行缺证据（高/严重风险）",
                            fix="逐类写 是/否/未知 + 路径/命令/配置证据（不能只链 risk-profile）"))
                    if "未知" in content and not INTENT_UNAMBIGUOUS_CLOSE.search(
                            content + " " + evidence):
                        problems.append(_ew(
                            f"{label} 意图卡风险未知项未挂决策/假设/阻断",
                            fix="未知项须有 Q-id/OQ-id/A-id/blocked 或证据"))
                if needles == ("测试维度",):
                    low = content.lower()
                    if not any(d in low for d in INTENT_TEST_DIMS) and not re.search(
                            r"N/A\s*[:：]\s*\S", content, re.I):
                        problems.append(_ew(
                            f"{label} 意图卡测试维度未列 "
                            "normal/exception/boundary/extreme/distributed",
                            fix="列维度；不适用写 N/A: 理由"))
                    risk_row = _intent_row(rows, "风险")
                    risk_text = " ".join(risk_row or []).lower()
                    if (("并发" in risk_text or "分布式" in risk_text)
                            and ("是" in risk_text or "未知" in risk_text)
                            and "distributed" not in low
                            and not re.search(r"N/A\s*[:：]\s*\S", content, re.I)):
                        problems.append(_ew(
                            f"{label} 意图卡命中并发/分布式风险但测试维度缺 distributed",
                            fix="补 distributed 场景推导或写 N/A: 理由"))
                if needles == ("风险档位",):
                    if not re.search(r"light|standard|high", content, re.I):
                        problems.append(_ew(f"{label} 意图卡风险档位缺档位值",
                                            fix="light / standard / high"))
                    if (not INTENT_EVIDENCE.search(content + " " + evidence)
                            and "risk-profile" not in source.lower()):
                        problems.append(_ew(f"{label} 意图卡风险档位缺证据/去向",
                                            fix="链到 risk-profile.md 或写依据"))

        reqs = _parse_req_rows(text)
        if not reqs:
            problems.append(_ew(f"{label} 需求条目 < 1",
                                fix="## 1′. 需求条目 至少一行 REQ-*"))
        else:
            seen = set()
            for r in reqs:
                rid = (r[0] or "").strip()
                if rid in seen:
                    problems.append(_ew(f"{label} REQ ID 重复：{rid}", fix="保证唯一"))
                seen.add(rid)
                if len(r) < 6:
                    problems.append(_ew(f"{label} {rid} 列不足（须 6 列）",
                                        fix="REQ-ID|陈述|来源|优先级|验收信号|状态"))
                    continue
                src = (r[2] or "").strip()
                if src not in CC_REQ_SOURCES:
                    problems.append(_ew(f"{label} {rid} 来源 {src!r} 非法",
                                        fix="来源 ∈ {用户, 推断, 假设}"))
                if _empty(r[4]):
                    problems.append(_ew(f"{label} {rid} 缺验收信号",
                                        fix="写可观察验收信号"))
        notes.append(f"{label}: profile={'ok' if profile else 'missing'} reqs={len(reqs)}")

    if not found:
        report.add("intake", SKIP, ["未找到活动 change 的 clarify.md"])
        return
    status = _advisory_status("intake", problems)
    lines = notes + (_advisory_prefix(problems) if problems else [])
    report.add("intake", status, lines)


def check_trace(root, cfg, report):
    """REQ 追溯：G2 查 change 根 requirement-trace；G3 查 evidence/requirement-trace。"""
    problems, notes, found = [], [], 0
    for d in change_dirs(root):
        name = os.path.basename(d)
        g2 = os.path.join(d, "requirement-trace.md")
        g3 = os.path.join(d, "evidence", "requirement-trace.md")
        paths = [(p, phase) for p, phase in ((g2, "G2"), (g3, "G3")) if os.path.isfile(p)]
        if not paths:
            continue
        clarify = os.path.join(d, "clarify.md")
        req_ids = []
        clarify_text = ""
        if os.path.isfile(clarify):
            clarify_text = open(clarify, encoding="utf-8").read()
            req_ids = [(r[0] or "").strip() for r in _parse_req_rows(clarify_text)]
        card = _h2_section(clarify_text, "意图理解卡") if clarify_text else None
        card_ints = []
        if card is not None:
            for r in _md_data_rows(card, skip_first_cells={"项"}):
                key = (r[0] or "").strip()
                m = re.match(r"(INT-[A-Za-z0-9_-]+)", key)
                if m:
                    card_ints.append(m.group(1))
        for path, phase in paths:
            found += 1
            text = open(path, encoding="utf-8").read()
            label = os.path.relpath(path, root)

            # 0. 意图 → 需求映射（有新意图卡时强制）
            intent_sec = _h2_section(text, "意图")
            intent_rows = []
            if intent_sec is not None:
                intent_rows = [
                    r for r in _md_data_rows(intent_sec, skip_first_cells={"INT-ID", "INT ID"})
                    if r and re.match(r"^INT-", (r[0] or "").strip(), re.I)
                ]
            map_reqs = set()
            map_ints = set()
            if card is not None and not intent_rows:
                problems.append(_ew(f"{label} 有意图理解卡但缺「意图 → 需求映射」",
                                    fix="补 ## 0. 意图 → 需求映射 表"))
            for r in intent_rows:
                if len(r) < 5:
                    problems.append(_ew(f"{label} 意图映射行列不足（须 5）",
                                        fix="INT-ID|业务结果|REQ-ID|状态|证据"))
                    continue
                iid, _goal, req_col, st, ev = [c.strip() for c in r[:5]]
                if not re.match(r"^INT-", iid, re.I):
                    problems.append(_ew(f"{label} 意图映射 ID {iid!r} 非法",
                                        fix="INT-<编号>"))
                map_ints.add(iid)
                if st.lower() not in {x.lower() for x in CC_TRACE_STATUS}:
                    problems.append(_ew(f"{label} 意图 {iid} 状态 {st!r} 非法",
                                        fix=f"∈ {sorted(CC_TRACE_STATUS)}"))
                if _empty(ev):
                    problems.append(_ew(f"{label} 意图 {iid} 缺证据/备注",
                                        fix="链到 clarify §0″ 或 REQ 行"))
                if re.match(r"^N/A\s*[:：]\s*\S", req_col, re.I):
                    continue
                for tok in re.split(r"[,/;，、\s]+", req_col):
                    rid = tok.strip()
                    if not rid:
                        continue
                    if not rid.upper().startswith("REQ"):
                        problems.append(_ew(f"{label} 意图 {iid} 的 REQ {rid!r} 非法",
                                            fix="REQ-<编号> 或 N/A: 理由"))
                        continue
                    map_reqs.add(rid)
                    if req_ids and rid not in req_ids:
                        problems.append(_ew(f"{label} 意图 {iid} 引用未登记 REQ {rid}",
                                            fix="在 clarify §1′ 登记或改正映射"))
            if card is not None:
                for iid in card_ints:
                    if iid not in map_ints:
                        problems.append(_ew(f"{label} 意图卡 {iid} 未映射到任何 REQ",
                                            fix="在映射表补行"))
                for rid in req_ids:
                    if rid not in map_reqs:
                        problems.append(_ew(f"{label} REQ {rid} 未回溯意图",
                                            fix="在映射表补 INT-ID 或 N/A: 理由"))

            trace_sec = (_h2_section(text, "REQ 追溯")
                         or _h2_section(text, "需求追溯") or text)
            rows = _md_data_rows(trace_sec, skip_first_cells={"REQ-ID", "REQ ID", "ID"})
            rows = [r for r in rows if r and (r[0] or "").strip().upper().startswith("REQ")]
            if not rows:
                problems.append(_ew(f"{label} 无 REQ 追溯行", fix="按模板补追溯表"))
                continue
            traced = {}
            as_seen = set()
            for r in rows:
                if len(r) < 6:
                    problems.append(_ew(f"{label} 行列不足（须 6）",
                                        fix="REQ-ID|设计/ADR|任务|AS/测试|证据|状态"))
                    continue
                rid, design, task, as_col, evidence, status = [c.strip() for c in r[:6]]
                traced[rid] = r
                st = status if status != "N/A" else "N/A"
                if st not in CC_TRACE_STATUS and status.lower() not in {x.lower() for x in CC_TRACE_STATUS}:
                    problems.append(_ew(f"{label} {rid} 状态 {status!r} 非法",
                                        fix=f"∈ {sorted(CC_TRACE_STATUS)}"))
                if phase == "G2":
                    if _empty(design) or _empty(task) or _empty(as_col):
                        problems.append(_ew(
                            f"{label} {rid} G2 须设计/任务/AS 非空",
                            fix="填设计/ADR、任务、AS/测试列"))
                else:  # G3
                    if _empty(as_col) or _empty(evidence):
                        problems.append(_ew(
                            f"{label} {rid} G3 须 AS/测试与证据非空",
                            fix="填测试与证据列"))
                for token in re.split(r"[,/;，、\s]+", as_col):
                    t = token.strip()
                    if t and t.upper().startswith(("AS-", "AS_", "G-", "B-", "T-")):
                        as_seen.add(t)
            for rid in req_ids:
                if rid not in traced:
                    problems.append(_ew(f"{label} 未覆盖 REQ {rid}",
                                        fix="trace 补齐该 REQ 行"))
            # 架构决策/选型追溯：有选型矩阵时，设计列须链接到 selection/ADR/architecture
            sel_path = os.path.join(d, "selection-matrix.md")
            if phase == "G2" and os.path.isfile(sel_path):
                sel_text = open(sel_path, encoding="utf-8").read()
                sel_na, _ = _cc_na_marker(sel_text)
                if not sel_na:
                    design_cells = " ".join(
                        (r[1] or "") for r in traced.values() if len(r) > 1).lower()
                    if not re.search(r"selection|adr|architecture|架构|选型", design_cells):
                        problems.append(_ew(
                            f"{label} 有选型矩阵但 trace 设计列未链接架构决策/选型",
                            fix="在设计/ADR 列写 selection-matrix / ADR-xxxx"))
            # 孤儿 AS：acceptance-samples 中 AS 引用未出现在任何 trace AS 列
            as_path = os.path.join(d, "acceptance-samples.md")
            if os.path.isfile(as_path) and as_seen:
                as_text = open(as_path, encoding="utf-8").read()
                sec = _h2_section(as_text, "REQ ↔ AS") or _h2_section(as_text, "REQ") or ""
                # 亦扫全文 AS-/判据 ID
                # 完整样本 ID（须含数字，避免「G-/B-」散文半截）
                declared = set(re.findall(
                    r"\b((?:AS|G|B)-[A-Za-z0-9_]*\d[A-Za-z0-9_-]*)", as_text))
                for tok in declared:
                    # 仅当映射节声明了该 AS 却不在任何 REQ 的 AS 列 → 孤儿
                    if sec and tok in sec and tok not in as_seen:
                        problems.append(_ew(f"{label} 孤儿 AS {tok}（映射有、trace 无）",
                                            fix="trace AS 列引用或从映射删除"))
            notes.append(f"{label} ({phase}): {len(rows)} 行")

    if not found:
        report.add("trace", SKIP,
                   ["未找到 requirement-trace.md / evidence/requirement-trace.md"])
        return
    status = _advisory_status("trace", problems)
    lines = notes + (_advisory_prefix(problems) if problems else [])
    report.add("trace", status, lines)



# ---------------------------------------------------------------------------
# 检查：测试执行证据（test-evidence · advisory）
# ---------------------------------------------------------------------------

_TR_RESULT_OK = frozenset({"pass", "passed", "ok", "green", "通过", "✓", "✔"})
_TE_SELF_REF_RE = re.compile(r"verify\.py\s+test-evidence\b", re.I)
_TE_TYPE_OK = frozenset({"test", "static-check", "static_check", "staticcheck"})
_TE_COUNT_RE = re.compile(
    r"^\|\s*(通过|失败|跳过)\s*\|\s*([^|]+)\s*\|",
    re.M,
)
_TE_COUNT_KV_RE = re.compile(
    r"^\s*(通过|失败|跳过)\s*[:：]\s*(.+)$",
    re.M,
)


def _te_count_ok(val):
    """通过/失败/跳过：整数或 N/A:理由。"""
    v = (val or "").strip()
    if re.fullmatch(r"\d+", v):
        return True
    if re.match(r"^N/A\s*[:：]\s*\S", v, re.I):
        return True
    return False


def _parse_test_results(text):
    """返回 (is_na, detail_map tid->{result,type,evidence}, notes, problems)."""
    notes, problems = [], []
    na_hit, na_reason = _cc_na_marker(text)
    if na_hit:
        if not na_reason:
            problems.append("test-results N/A 理由为空")
        return True, {}, [f"N/A: {na_reason}"], problems
    msum = re.search(r"^##\s*汇总\b(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    summary_blob = msum.group(1) if msum else text
    has_cmd = bool(re.search(r"命令\s*[:|｜]", summary_blob) or re.search(r"\|\s*命令\s*\|", summary_blob))
    has_time = bool(re.search(r"时间\s*[:|｜]", summary_blob) or re.search(r"\|\s*时间\s*\|", summary_blob))
    counts = {}
    for m in _TE_COUNT_RE.finditer(summary_blob):
        counts[m.group(1)] = m.group(2).strip()
    for m in _TE_COUNT_KV_RE.finditer(summary_blob):
        counts.setdefault(m.group(1), m.group(2).strip())
    if not (has_cmd and has_time and {"通过", "失败", "跳过"} <= set(counts)):
        problems.append("test-results 汇总缺命令/时间/通过|失败|跳过")
    for k in ("通过", "失败", "跳过"):
        if k in counts and not _te_count_ok(counts[k]):
            problems.append(
                f"test-results 汇总「{k}」须为整数或 N/A:理由（当前 {counts[k]!r}）"
            )
    detail = {}
    mdet = re.search(r"^##\s*明细\b(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    sec = mdet.group(1) if mdet else text
    # 表头探测是否含类型列
    header_cells = []
    for ln in sec.splitlines():
        s = ln.strip()
        if s.startswith("|") and ("测试" in s or "ID" in s.upper()):
            header_cells = [c.strip().lower() for c in _cells(s)]
            if any(x in "".join(header_cells) for x in ("测试", "id")):
                break
    type_idx = None
    for i, h in enumerate(header_cells):
        if "类型" in h or h in ("type", "kind"):
            type_idx = i
            break
    for r in _md_data_rows(sec, skip_first_cells={"测试 ID", "测试ID", "ID", "Test ID"}):
        if len(r) < 2:
            continue
        tid = (r[0] or "").strip()
        res = (r[1] or "").strip().lower()
        if not tid or tid.startswith("<"):
            continue
        typ = "test"
        evid = ""
        if type_idx is not None and len(r) > type_idx:
            typ = (r[type_idx] or "").strip().lower().replace("_", "-")
            evid = (r[3] if len(r) > 3 and type_idx == 2 else (r[2] if len(r) > 2 else "")).strip()
        else:
            # 无类型列：第 3 列为证据；若证据像 rg/grep 静态检索则视为 static-check
            evid = (r[2] if len(r) > 2 else "").strip()
            if re.search(r"(^|[\s`])(rg|grep)\b", evid, re.I):
                typ = "static-check"
                problems.append(
                    f"明细 {tid} 缺类型列且证据为 rg/grep ⇒ 视为 static-check；"
                    f"请显式写类型列（test|static-check）"
                )
        if typ not in _TE_TYPE_OK and typ not in ("test", "static-check"):
            # normalize static_check already done
            if typ.replace("-", "") == "staticcheck":
                typ = "static-check"
            else:
                problems.append(f"明细 {tid} 类型 {typ!r} 非法（允许 test / static-check）")
                typ = "test"
        detail[tid] = {"result": res, "type": typ, "evidence": evid}
    if not detail and not problems:
        notes.append("明细无数据行（仅汇总）")
    return False, detail, notes, problems


_TE_CLAIM_STATUSES = ("已执行", "N/A", "planned")
_TE_CMD_RE = re.compile(r"`[^`]+`")
_TE_EVID_RE = re.compile(r"(?:openspec/changes/[^\s`|]+|evidence/[^\s`|]+)")


def _te_claim_problems(root, change_dir, name):
    """Test-strategy claim reconciliation: executed needs a command, N/A needs a
    reason, planned needs owner+trigger, and "applicable=yes" may not coexist
    with planned/N/A (that is the contradiction that hid unrun claims)."""
    path = os.path.join(change_dir, "test-strategy.md")
    if not os.path.isfile(path):
        return [f"{name}/test-strategy.md：活动 change 缺测试策略 ⇒ 声明对账不可评估"]
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    sec = _h2_section(text, "非功能测试范围")
    if sec is None:
        return [f"{name}/test-strategy.md：缺「非功能测试范围」节 ⇒ 声明对账不可评估"]
    rows = _md_data_rows(sec, skip_first_cells={"类别"})
    out = []
    for r in rows:
        if len(r) < 4:
            continue
        cat, appl = (r[0] or "").strip(), (r[1] or "").strip()
        status, method = (r[2] or "").strip(), (r[3] or "").strip()
        if not cat or cat == "类别":
            continue
        if status not in _TE_CLAIM_STATUSES:
            out.append(f"{name}/test-strategy.md：{cat} 状态 {status!r} 越域（已执行 / N/A / planned）")
            continue
        if "是" in appl and status in ("N/A", "planned"):
            out.append(f"{name}/test-strategy.md：{cat} 适用=是 但状态={status} ⇒ 声明与证据矛盾")
            continue
        if status == "已执行":
            commands = [c for c in _TE_CMD_RE.findall(method) if c.strip("` ").lower() != "n/a"]
            refs = _TE_EVID_RE.findall(method)
            resolved = []
            for ref in refs:
                for base in (root, change_dir):
                    cand = os.path.join(base, ref)
                    if os.path.isfile(cand):
                        resolved.append(cand)
                        break
            if not commands and not resolved:
                out.append(f"{name}/test-strategy.md：{cat} 标已执行但无命令且无存在的证据文件")
            elif refs and not resolved:
                out.append(f"{name}/test-strategy.md：{cat} 标已执行但引用证据路径不存在")
            elif any(os.path.getsize(p) == 0 for p in resolved):
                out.append(f"{name}/test-strategy.md：{cat} 标已执行但证据文件为空")
        elif status == "N/A":
            if len(method) < 6 or method.upper().startswith("N/A"):
                out.append(f"{name}/test-strategy.md：{cat} 标 N/A 但缺理由")
        else:
            if "owner" not in method.lower() or "触发" not in method:
                out.append(f"{name}/test-strategy.md：{cat} 标 planned 但缺 owner/触发条件")
    return out


def check_test_evidence(root, cfg, report):
    """coverage passing ↔ test-results；仅 type=test 可 matching；汇总计数须为整数。"""
    problems, notes, found_tr, found_cov = [], [], 0, 0
    for d in change_dirs(root):
        name = os.path.basename(d)
        problems.extend(_te_claim_problems(root, d, name))
        tr_path = next(
            (p for p in (
                os.path.join(d, "evidence", "test-results.md"),
                os.path.join(d, "test-results.md"),
            ) if os.path.isfile(p)),
            None,
        )
        cov_path = next(
            (p for p in (
                os.path.join(d, "evidence", "coverage-matrix.md"),
                os.path.join(d, "coverage-matrix.md"),
            ) if os.path.isfile(p)),
            None,
        )

        passing_tids = []
        gap_bad = []
        rows = []
        if cov_path:
            found_cov += 1
            cov_text = open(cov_path, encoding="utf-8").read()
            na_hit, _ = _cc_na_marker(cov_text)
            if not na_hit:
                rows = _md_data_rows(cov_text, skip_first_cells={"需求 ID"})
                for r in rows:
                    if len(r) < 7:
                        continue
                    req, _eq, _b, tid, _lvl, _ev, status = r[:7]
                    st = (status or "").strip().lower()
                    tid = (tid or "").strip()
                    if st == "passing" and tid:
                        passing_tids.append(tid)
                    if st == "gap":
                        blob = " | ".join(r[5:])
                        if not re.search(r"owner|负责人|处置", blob, re.I):
                            gap_bad.append(tid or (req or "").strip())

        if tr_path:
            found_tr += 1
            label = os.path.relpath(tr_path, root)
            tr_text = open(tr_path, encoding="utf-8").read()
            if _TE_SELF_REF_RE.search(tr_text):
                problems.append(f"{label}：禁止自指 verify.py test-evidence 充当执行证据")
            is_na, detail, n2, p2 = _parse_test_results(tr_text)
            notes.extend(f"{label}: {x}" for x in n2)
            problems.extend(f"{label}: {x}" for x in p2)
            if not is_na:
                for tid in passing_tids:
                    row = detail.get(tid)
                    if row is None:
                        problems.append(f"{name}: coverage passing {tid} 在 test-results 明细无匹配")
                        continue
                    res = row["result"]
                    typ = row["type"]
                    if typ != "test":
                        problems.append(
                            f"{name}: coverage passing {tid} 类型为 {typ}（仅 test 可标 passing；"
                            f"禁止 static-check 冒充测试）"
                        )
                    elif res not in _TR_RESULT_OK:
                        problems.append(
                            f"{name}: coverage passing {tid} 结果为 {res!r}（须 pass/通过）"
                        )
            else:
                notes.append(f"{label}: 合法 N/A")
        else:
            if passing_tids:
                problems.append(f"{name}: coverage 有 passing 行但缺 evidence/test-results.md")
            else:
                notes.append(f"{name}: 无 test-results 且无 passing 行 ⇒ 跳过匹配")

        for tid in gap_bad:
            problems.append(f"{name}: gap 行 {tid} 缺 owner/处置")

        status = (_cv_status(d) or "").strip().lower()
        if status in ("in-progress", "reviewed") and cov_path and rows:
            high = set(_high_risk_req_ids(d, rows))
            p0 = set(high)
            clarify = os.path.join(d, "clarify.md")
            if os.path.isfile(clarify):
                for rr in _parse_req_rows(open(clarify, encoding="utf-8").read()):
                    rid = (rr[0] or "").strip()
                    pri = (rr[3] if len(rr) > 3 else "").strip().upper()
                    if pri in ("P0", "高"):
                        p0.add(rid)
            p0_statuses = {}
            for r in rows:
                if len(r) < 7:
                    continue
                req, st = (r[0] or "").strip(), (r[6] or "").strip().lower()
                if req in p0:
                    p0_statuses.setdefault(req, set()).add(st)
            all_planned = [rid for rid, sts in p0_statuses.items() if sts == {"planned"}]
            if all_planned:
                problems.append(
                    f"{name}: G3 状态下 P0/高风险需求仍全为 planned：{all_planned}"
                )

    if not found_tr and not found_cov:
        report.add("test-evidence", SKIP, ["未找到活动 change 的 test-results / coverage-matrix"])
        return
    st = _advisory_status("test-evidence", problems)
    lines = notes + (_advisory_prefix(problems) if st == PASS and problems else problems)
    report.add("test-evidence", st, lines)


# ---------------------------------------------------------------------------
# 检查：代码质量度量（quality-metrics · advisory）
# ---------------------------------------------------------------------------

_QM_SELF_REF_RE = re.compile(r"verify\.py\s+quality-metrics\b", re.I)
# 代理指标：禁止用体量/检索/版本冒充复杂度/重复率/安全审计
_QM_PROXY_COMPLEXITY = re.compile(r"\bwc\s+-[lcw]\b|\bloc\b", re.I)
_QM_PROXY_DUP = re.compile(r"(^|[\s`|/])(rg|grep)\b", re.I)
_QM_PROXY_SEC = re.compile(
    r"python3?\s+(-V|--version)\b|python\s+(-V|--version)\b",
    re.I,
)
_QM_REAL_COMPLEXITY = re.compile(r"\b(radon|lizard|pmd|eslint|complexity)\b", re.I)
_QM_REAL_DUP = re.compile(r"\b(jscpd|duplicate-code|cpd|pylint)\b", re.I)
_QM_REAL_DOC = re.compile(r"\b(pydocstyle|interrogate|javadoc|typedoc|sphinx|openapi)\b", re.I)
_QM_REAL_SEC = re.compile(r"\b(pip-audit|npm\s+audit|osv-scanner|trivy|safety|snyk)\b", re.I)


def _qm_canon(metric):
    key = (metric or "").lower().replace(" ", "")
    if any(n in key for n in ("lint", "linter", "静态检查")):
        return "lint"
    if any(n in key for n in ("复杂度", "complexity", "cyclomatic")):
        return "复杂度"
    if any(n in key for n in ("重复率", "重复", "duplication", "copy")):
        return "重复率"
    if any(n in key for n in ("公共api文档", "api文档", "apidocs", "openapi", "javadoc")):
        return "公共api文档"
    if any(n in key for n in ("依赖/安全", "依赖", "安全", "security", "cve", "audit")):
        return "依赖/安全"
    return None


def _qm_proxy_problems(label, canon, cmd, evid_path, change_dir, root):
    out = []
    if canon == "复杂度" and _QM_PROXY_COMPLEXITY.search(cmd or ""):
        out.append(f"{label}: 复杂度禁止用 wc -l/体量代理；请用 radon/lizard/pmd 或 N/A: 无复杂度工具")
    if canon == "重复率" and _QM_PROXY_DUP.search(cmd or ""):
        out.append(f"{label}: 重复率禁止用 rg/grep；请用 jscpd/pylint duplicate/pmd cpd 或 N/A: 无重复率工具")
    if canon == "依赖/安全" and _QM_PROXY_SEC.search(cmd or ""):
        out.append(f"{label}: 依赖/安全禁止用 python3 -V/--version；请用 pip-audit/npm audit/osv/trivy 或 N/A: 无审计工具")
    if canon == "公共api文档" and _QM_PROXY_DUP.search(cmd or "") and not _QM_REAL_DOC.search(cmd or ""):
        out.append(f"{label}: 公共 API 文档禁止仅用 rg/grep 证明命令名出现；请用 pydocstyle/interrogate/javadoc/typedoc 或 N/A")
    # lint 证据：若给出路径，内容不得仅为「数字 路径」的 wc -l 形态；须含 exit=0 或 py_compile/lint 痕迹
    if canon == "lint" and evid_path and evid_path not in ("—", "-"):
        ep = evid_path.strip().strip("`")
        # 相对 change 或仓库根
        cands = [
            os.path.join(change_dir, ep),
            os.path.join(root, ep),
            os.path.join(change_dir, "evidence", os.path.basename(ep)),
        ]
        for cand in cands:
            if os.path.isfile(cand):
                body = open(cand, encoding="utf-8", errors="replace").read()
                wc_only = bool(re.fullmatch(r"\s*\d+\s+\S+\s*", body.strip()))
                has_ok = bool(re.search(r"exit\s*=\s*0|Exit code: 0|py_compile|OK|PASS", body, re.I))
                if wc_only or (not has_ok and re.search(r"^\s*\d+\s+\S+", body, re.M)):
                    out.append(
                        f"{label}: lint 证据文件 {os.path.relpath(cand, root)} 像行数输出/"
                        f"缺 exit=0|py_compile 痕迹（禁止把 wc -l 输出当作 lint 证据）"
                    )
                break
    return out


def check_quality_metrics(root, cfg, report):
    """固定度量行；拒代理指标；命令+频率+结果或 N/A。"""
    dirs = change_dirs(root)
    if not dirs:
        report.add("quality-metrics", SKIP, ["未找到活动 change"])
        return
    problems, notes, found = [], [], 0
    for d in dirs:
        name = os.path.basename(d)
        path = next(
            (p for p in (
                os.path.join(d, "evidence", "quality-metrics.md"),
                os.path.join(d, "quality-metrics.md"),
            ) if os.path.isfile(p)),
            None,
        )
        if path is None:
            problems.append(f"{name}: 缺 evidence/quality-metrics.md")
            continue
        found += 1
        label = os.path.relpath(path, root)
        text = open(path, encoding="utf-8").read()
        if _QM_SELF_REF_RE.search(text):
            problems.append(f"{label}: 禁止自指 verify.py quality-metrics")
        na_hit, na_reason = _cc_na_marker(text)
        if na_hit:
            if not na_reason:
                problems.append(f"{label}: 整表 N/A 理由为空")
            else:
                notes.append(f"{label}: 整表 N/A — {na_reason}")
            continue
        rows = _md_data_rows(text, skip_first_cells={"度量", "Metric", "指标"})
        if not rows:
            problems.append(f"{label}: 无度量数据行")
            continue
        seen = {}
        for r in rows:
            if len(r) < 2:
                continue
            metric = (r[0] or "").strip()
            if not metric or metric.startswith("<"):
                continue
            key = metric.lower().replace(" ", "")
            seen[key] = r
            cmd = (r[1] if len(r) > 1 else "").strip()
            freq = (r[2] if len(r) > 2 else "").strip()
            result = (r[3] if len(r) > 3 else "").strip()
            evid = (r[4] if len(r) > 4 else "").strip()
            blob = " | ".join(r[1:])
            row_label = f"{label}: {metric}"
            if re.search(r"N/A\s*[:：]", blob, re.I) or cmd.upper().startswith("N/A"):
                if not re.search(r"N/A\s*[:：]\s*\S", blob, re.I):
                    problems.append(f"{row_label} N/A 缺理由")
                continue
            if not cmd or cmd in ("—", "-") or FIT_PRINT_FAKE_RE.search(cmd):
                problems.append(f"{row_label} 缺真实命令（禁 print 占位）")
            if not freq or freq in ("—", "-"):
                problems.append(f"{row_label} 缺频率")
            if not result or result in ("—", "-", "TBD", "待补"):
                problems.append(f"{row_label} 缺结果")
            if any(p in cmd or p in result for p in CC_EVIDENCE_PLACEHOLDER):
                problems.append(f"{row_label} 含占位标记")
            canon = _qm_canon(metric)
            if canon:
                problems.extend(_qm_proxy_problems(row_label, canon, cmd, evid, d, root))
        aliases = {
            "lint": ("lint", "linter", "静态检查"),
            "复杂度": ("复杂度", "complexity", "cyclomatic"),
            "重复率": ("重复率", "重复", "duplication", "copy"),
            "公共api文档": ("公共api文档", "api文档", "apidocs", "openapi", "javadoc"),
            "依赖/安全": ("依赖/安全", "依赖", "安全", "security", "cve", "audit"),
        }
        for canon, names in aliases.items():
            if not any(any(n.replace(" ", "") in k for n in names) for k in seen):
                problems.append(f"{label}: 缺固定度量行「{canon}」（或等价名）")
        notes.append(f"{label}: {len(seen)} 行度量")

    st = _advisory_status("quality-metrics", problems)
    lines = notes + (_advisory_prefix(problems) if st == PASS and problems else problems)
    report.add("quality-metrics", st, lines)




# 共用有序清单：`all` 与 `run_all` / selftest 必须同源（R2）。
# ALL_CHECKS 名称 ⊆ 两段集合；空闲态混合检查额外以 `<name>-wiring` 名归 OpenSpec 段。
def check_project_discovery(root, cfg, report):
    """Project profile exists, is parseable, evidence-backed and fresh."""
    path = os.path.join(root, ".openspec", "project-profile.json")
    if not os.path.isfile(path):
        report.add("project-discovery", SKIP, ["无 .openspec/project-profile.json（未生成）⇒ 先跑 python3 scripts/verify.py bootstrap"])
        return
    problems = []
    try:
        data = json.loads(open(path, encoding="utf-8").read())
    except (OSError, json.JSONDecodeError) as exc:
        report.add("project-discovery", FAIL, [f"profile 不可解析: {type(exc).__name__}"])
        return
    if data.get("status") not in ("OK", "PARTIAL"):
        problems.append(f"status 非法: {data.get('status')!r}")
    if not data.get("build", {}).get("items") and not data.get("languages"):
        problems.append("缺 build 证据且无语言统计")
    if data.get("status") == "OK" and not data.get("evidence"):
        problems.append("status=OK 但 evidence 为空（不可采信）")
    try:
        import sys as _sys
        _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from wf import project_discovery as _PD
        ok, reason = _PD.profile_is_fresh(root, root)
        if not ok:
            problems.append(reason)
    except Exception as exc:  # noqa: BLE001
        problems.append(f"freshness 检查失败: {type(exc).__name__}")
    report.add("project-discovery", FAIL if problems else PASS,
               [f"{path}: profile status={data.get('status')}"] + problems)


def check_index_freshness(root, cfg, report):
    """CodeGraph lifecycle state must match the current workspace fingerprint."""
    state_path = os.path.join(root, ".codegraph", "lifecycle.json")
    if not os.path.isfile(state_path):
        report.add("index-freshness", SKIP, ["无 .codegraph/lifecycle.json（未生成）⇒ 先跑 python3 scripts/verify.py bootstrap"])
        return
    problems = []
    try:
        state = json.loads(open(state_path, encoding="utf-8").read())
    except (OSError, json.JSONDecodeError) as exc:
        report.add("index-freshness", FAIL, [f"lifecycle state 不可解析: {type(exc).__name__}"])
        return
    try:
        import sys as _sys
        _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from wf import codegraph_lifecycle as _CG
        current = _CG.fingerprint(root, root)["sha256"]
        if state.get("fingerprint") != current:
            problems.append(f"索引指纹过期: state={state.get('fingerprint','')[:12]} current={current[:12]}")
    except Exception as exc:  # noqa: BLE001
        problems.append(f"fingerprint 检查失败: {type(exc).__name__}")
    report.add("index-freshness", FAIL if problems else PASS,
               [f"{state_path}: checked"] + problems)


def check_reuse_first(root, cfg, report):
    """Reuse analysis must have real searches; NEW needs >=2 executed strategies."""
    checked = failed = 0
    lines = []
    for d in change_dirs(root):
        path = os.path.join(d, "evidence", "reuse-analysis.json")
        if not os.path.isfile(path):
            continue
        checked += 1
        try:
            data = json.loads(open(path, encoding="utf-8").read())
        except (OSError, json.JSONDecodeError) as exc:
            failed += 1
            lines.append(f"✗ {os.path.relpath(path, root)} 不可解析: {type(exc).__name__}")
            continue
        executed = [s for s in data.get("searches", []) if s.get("executed")]
        if len(executed) < 2:
            failed += 1
            lines.append(f"✗ {os.path.relpath(path, root)} 实际检索 <2（{len(executed)}）")
        if data.get("decision") not in ("REUSE", "EXTEND", "REFACTOR", "NEW"):
            failed += 1
            lines.append(f"✗ {os.path.relpath(path, root)} decision 非法 {data.get('decision')!r}")
        if data.get("decision") == "NEW" and not data.get("reason"):
            failed += 1
            lines.append(f"✗ {os.path.relpath(path, root)} NEW 缺必要性理由")
        candidates = data.get("candidates") or []
        if data.get("decision") in ("REUSE", "EXTEND", "REFACTOR"):
            if not candidates or not any(c.get("file") for c in candidates):
                failed += 1
                lines.append(f"✗ {os.path.relpath(path, root)} {data.get('decision')} 无候选源码证据（伪造风险）")
        if data.get("decision") == "NEW":
            try:
                import sys as _sys
                _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
                from wf import code_assets as _CA
                check = _CA.verify_search_evidence(data)
            except Exception as exc:  # noqa: BLE001 - fail closed
                failed += 1
                lines.append(f"✗ {os.path.relpath(path, root)} NEW 查询证据不可评估: {type(exc).__name__}")
            else:
                if not check["ok"]:
                    failed += 1
                    lines.append(f"✗ {os.path.relpath(path, root)} NEW 查询证据不可信: "
                                 + "; ".join(check["problems"][:3]))
    if checked == 0:
        report.add("reuse-first", NA, ["无任何 change 提供 evidence/reuse-analysis.json ⇒ 该能力未启用"])
        return
    report.add("reuse-first", FAIL if failed else PASS,
               [f"核对 {checked} 份复用分析"] + lines)


def check_architecture_consistency(root, cfg, report):
    """Architecture profile must exist and report no dependency-direction violations."""
    path = os.path.join(root, ".openspec", "architecture-profile.json")
    if not os.path.isfile(path):
        report.add("architecture-consistency", SKIP, ["无 .openspec/architecture-profile.json（未生成）⇒ 先跑 python3 scripts/verify.py bootstrap"])
        return
    problems = []
    try:
        data = json.loads(open(path, encoding="utf-8").read())
    except (OSError, json.JSONDecodeError) as exc:
        report.add("architecture-consistency", FAIL, [f"architecture profile 不可解析: {type(exc).__name__}"])
        return
    violations = data.get("dependency_violations") or []
    if violations:
        problems.extend(f"违规依赖: {v}" for v in violations[:10])
    try:
        import sys as _sys
        _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from wf import codegraph_lifecycle as _CG
        current = _CG.fingerprint(root, root)["sha256"]
        if data.get("fingerprint") and data.get("fingerprint") != current:
            problems.append(f"architecture profile 指纹过期: {data.get('fingerprint')[:12]} != {current[:12]}")
    except Exception as exc:  # noqa: BLE001
        problems.append(f"fingerprint 检查失败: {type(exc).__name__}")
    if data.get("project_style") not in ("mvc", "ddd", "hexagonal", "layered", "mixed", "unknown",
                                         "domain-module"):
        problems.append(f"project_style 非法: {data.get('project_style')!r}")
    report.add("architecture-consistency", FAIL if problems else PASS,
               [f"{path}: style={data.get('project_style')}"] + problems)


def check_requirement_ledger(root, cfg, report):
    """Opted-in changes must have a confirmed, untampered requirement baseline."""
    lines, problems, checked = [f"核对 {len(change_dirs(root))} 个活动 change"], [], 0
    for d in change_dirs(root):
        name = os.path.basename(d)
        try:
            import sys as _sys
            _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            from wf import requirements as R
            opted = R.is_opted_in(d)
        except Exception as exc:  # noqa: BLE001
            problems.append(f"{name}: 无法判断 opt-in（{type(exc).__name__}）")
            continue
        if not opted:
            continue
        checked += 1
        try:
            data = R.load(d)
        except Exception as exc:  # noqa: BLE001
            problems.append(f"{name}: requirements store 不可读（{type(exc).__name__}）")
            continue
        try:
            hmac_key = R.key_from_env()
        except Exception as exc:  # noqa: BLE001
            problems.append(f"{name}: 签名密钥不可用（{type(exc).__name__}: {exc}）")
            hmac_key = None
        probs = R.verify(data, hmac_key=hmac_key, require_signature=True,
                         require_independent_review=True)
        problems.extend(f"{name}: {p}" for p in probs)
        if not data.get("project_context") or not data["project_context"].get("fingerprint"):
            problems.append(f"{name}: 缺项目知识证据（req_ctl context）")
        baseline = data.get("baseline") or {}
        try:
            from pathlib import Path as _Path
            from wf.decision.store import DecisionStore
            from wf.decision.gate import latest_scope_decision
            from wf.decision.model import APPROVED_STATUSES
            store = DecisionStore(_Path(d) / ".decisions")
            store_ok, store_problems = store.verify()
            if not store_ok:
                problems.append(f"{name}: 决策库自校验失败（" + "；".join(store_problems) + "）")
            record = store.load(baseline.get("decision_id") or "")
            if not record or record.status not in APPROVED_STATUSES:
                problems.append(f"{name}: 基线决策未获批准")
            elif record.decision_type != "requirement_scope":
                problems.append(f"{name}: 基线决策类型 {record.decision_type!r} ≠ requirement_scope")
            elif record.input_hash != baseline.get("hash"):
                problems.append(f"{name}: 基线决策未绑定当前哈希")
            latest = latest_scope_decision(store)
            if latest and latest != record.decision_id:
                problems.append(f"{name}: 基线决策不是最新已批准 scope 决策（疑似回滚：{latest}）")
        except Exception as exc:  # noqa: BLE001
            problems.append(f"{name}: 决策库不可读（{type(exc).__name__}）")
    if checked == 0:
        report.add("requirement-ledger", NA, ["无 requirement_hardening 活动 change ⇒ 该能力未启用"])
        return
    report.add("requirement-ledger", FAIL if problems else PASS,
               lines + [f"opt-in {checked}"] + problems)


def _change_requires_gate_binding(change_dir):
    path = os.path.join(change_dir, "gate-bindings.json")
    if os.path.isfile(path):
        return True
    yaml_path = os.path.join(change_dir, ".openspec.yaml")
    if not os.path.isfile(yaml_path):
        return False
    try:
        with open(yaml_path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return False
    return bool(re.search(r"^gate_binding:\s*required\s*$", text, re.M))


def _binding_problems(change_dir, gate, cells, binding):
    """Return problems for one pass row's checker binding."""
    problems = []
    if not isinstance(binding, dict):
        return [f"{gate}: 缺 gate-bindings.json 条目"]
    if binding.get("verdict") != "pass":
        problems.append(f"{gate}: binding verdict != pass")
    if binding.get("baseline_hash") != cells[2]:
        problems.append(f"{gate}: binding baseline_hash 与台账不一致")
    verified_by = str(binding.get("verified_by") or "").strip()
    if not verified_by or verified_by in ("main-agent", "executor", "agent"):
        problems.append(f"{gate}: verified_by 缺失或为执行者自述")
    evidence_rel = str(binding.get("evidence") or "").strip()
    evidence = os.path.join(change_dir, evidence_rel) if evidence_rel else ""
    if not evidence or not os.path.isfile(evidence):
        problems.append(f"{gate}: 绑定证据文件不存在")
        return problems
    with open(evidence, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    if digest != binding.get("evidence_sha256"):
        problems.append(f"{gate}: 证据 sha256 不匹配")
    if gate in ("G2", "G4"):
        try:
            with open(evidence, encoding="utf-8") as fh:
                text = fh.read()
        except OSError:
            text = ""
        if not re.search(r"verified\s*[:：]\s*`?true`?", text, re.I):
            problems.append(f"{gate}: 裁判报告未写 verified: true")
        if cells[2] not in text:
            problems.append(f"{gate}: 裁判报告未绑定当前 baseline-hash")
    if gate == "G5":
        if not verified_by.startswith("decision:"):
            problems.append("G5: verified_by 必须指向 decision:<id>")
        else:
            decision_id = verified_by.split(":", 1)[1]
            try:
                from wf.decision.store import DecisionStore
                from wf.decision.model import APPROVED_STATUSES
                store = DecisionStore(os.path.join(change_dir, ".decisions"))
                record = store.load(decision_id)
            except Exception as exc:  # noqa: BLE001
                problems.append(f"G5: 决策库不可读（{type(exc).__name__}）")
            else:
                if (not record or record.status not in APPROVED_STATUSES
                        or record.decision_type != "release_irreversible"
                        or record.decision_level != "L3"):
                    problems.append("G5: 决策不是 approved L3 release_irreversible")
                elif cells[2] not in (record.gate_hash, record.input_hash):
                    problems.append("G5: 决策未绑定 G5 baseline-hash")
    return problems


def check_gate_binding(root, cfg, report):
    """For gate_binding:required changes, every pass row must cite a checker."""
    required = [d for d in change_dirs(root) if _change_requires_gate_binding(d)]
    if not required:
        report.add("gate-binding", SKIP,
                   ["无 gate_binding: required 的活动 change（历史 change 不追溯）"])
        return
    problems, lines = [], []
    for change_dir in required:
        name = os.path.basename(change_dir)
        bind_path = os.path.join(change_dir, "gate-bindings.json")
        try:
            with open(bind_path, encoding="utf-8") as fh:
                bindings = json.loads(fh.read())
        except (OSError, json.JSONDecodeError) as exc:
            problems.append(f"{name}: gate-bindings.json 不可读（{type(exc).__name__}）")
            continue
        workpad = os.path.join(change_dir, "workpad.md")
        if not os.path.isfile(workpad):
            problems.append(f"{name}: 缺 workpad.md")
            continue
        latest = {}
        with open(workpad, encoding="utf-8") as fh:
            lines = fh.readlines()
        for line in lines:
            if GATE_ROW_RE.match(line):
                cells = _cells(line)
                if len(cells) >= 4:
                    latest[cells[0]] = cells
        checked = 0
        for gate, cells in latest.items():
            if cells[3] != "pass":
                continue
            checked += 1
            issues = _binding_problems(change_dir, gate, cells, bindings.get(gate))
            problems.extend(f"{name}: {p}" for p in issues)
        lines.append(f"{name}: 核对 {checked} 个 pass 门禁行")
    report.add("gate-binding", FAIL if problems else PASS, lines + problems)


ALL_CHECKS = (
    ("revision", check_revision),
    ("copies", check_copies),
    ("skills", check_skills),
    ("experts", check_experts),
    ("delivery-chain", check_delivery_chain),
    ("skill-count", check_skill_count),
    ("closed-loop", check_closed_loop),
    ("refactor-log", check_refactor_log),
    ("human-brief", check_human_brief),
    ("constituent-depth", check_constituent_depth),
    ("business-landing", check_business_landing),
    ("pinned-skills", check_pinned_skills),
    ("specs", check_specs),
    ("workpad", check_workpad),
    ("reports", check_reports),
    ("scope", check_scope),
    ("architecture", check_architecture),
    ("architecture-fitness", check_architecture_fitness),
    ("test-evidence", check_test_evidence),
    ("quality-metrics", check_quality_metrics),
    ("ambiguity-scan", check_ambiguity_scan),
    ("implement-trace", check_implement_trace),
    ("selection-order", check_selection_order),
    ("fault-derivation", check_fault_derivation),
    ("decision", check_decisions),
    ("decision-consistency", check_decision_consistency),
    ("acceptance-closure", check_acceptance_closure),
    ("requirement-ledger", check_requirement_ledger),
    ("project-discovery", check_project_discovery),
    ("index-freshness", check_index_freshness),
    ("reuse-first", check_reuse_first),
    ("architecture-consistency", check_architecture_consistency),
    ("guard", check_guard),
    ("metrics", check_metrics),
    ("commands", check_commands),
    ("test-quality", check_test_quality),
    ("acceptance-coverage", check_acceptance_coverage),
    ("completion", check_completion),
    ("clarify", check_clarify),
    ("assumptions", check_assumptions),
    ("selection", check_selection),
    ("coverage", check_coverage),
    ("standards", check_standards),
    ("presence", check_presence),
    ("intake", check_intake),
    ("trace", check_trace),
)


def all_check_names():
    return [name for name, _ in ALL_CHECKS]


def run_all(root, cfg, report=None):
    """跑完整共用清单（与 CLI `all` 同一集合）。"""
    report = report or Report()
    for _name, fn in ALL_CHECKS:
        fn(root, cfg, report)
    return report


def _make_fake_copies(fixture: str, cfg: dict, tmp: str):
    """在 tmp 下造两份副本，标记 = fixture 的复算 revision；返回路径列表。"""
    rev = aggregate(cfg["revision_set"], fixture)
    paths = []
    for name in ("copy-a", "copy-b"):
        p = os.path.join(tmp, name, "SKILL.md")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(f"# 派生副本\n- **派生自 `revision` = `{rev}`**\n")
        paths.append(p)
    return paths, rev


def selftest(src_root: str, cfg: dict) -> bool:
    tmp = tempfile.mkdtemp(prefix="verify-selftest-")
    ok = True
    try:
        # --- 好样本：必须全过 ---
        good = os.path.join(tmp, "good")
        build_fixture(src_root, good, cfg)
        copies, rev = _make_fake_copies(good, cfg, tmp)
        os.environ["OPENSPEC_RUNTIME_COPIES"] = os.pathsep.join(copies)
        if not os.path.isfile(os.path.join(good, cfg["baseline_file"])):
            record_skills(good, cfg)
        rep = run_all(good, cfg)
        if rep.failed():
            ok = False
            print("❌ selftest 好样本未全过（量具本身有问题）：")
            rep.print()
        else:
            print(f"✅ selftest 好样本全过（{len(rep.rows)} 项检查）")

        # --- A-T00：模板报告字段可解析；seed 进度计数为 1 ---
        for tmpl, label in (
                ("templates/qc-report.md", "qc-report"),
                ("templates/review-report.md", "review-report"),
        ):
            tp = os.path.join(src_root, tmpl)
            if not os.path.isfile(tp):
                ok = False
                print(f"❌ selftest 模板缺失：{tmpl}")
            else:
                tt = open(tp, encoding="utf-8").read()
                if _field(tt, "返工模式") is None:
                    ok = False
                    print(f"❌ selftest 模板字段不可解析：{label} 返工模式")
                elif _field(tt, "被审产物集") is None:
                    ok = False
                    print(f"❌ selftest 模板字段不可解析：{label} 被审产物集")
                elif _field(tt, "原被审产物集") is not None:
                    ok = False
                    print(f"❌ selftest _field 误匹配原被审产物集：{label}")
                else:
                    print(f"✅ selftest 模板报告字段可解析：{label}")
        # 括号说明仍可解析（回归）
        paren_sample = "**返工模式**（`return` 时必填）：`微调回流`\n"
        if _field(paren_sample, "返工模式") != "微调回流":
            ok = False
            print("❌ selftest _field 可选括号说明解析失败")
        else:
            print("✅ selftest _field 可选括号说明可解析")
        set_change_filter(SELFTEST_CHANGE)
        mrep = Report()
        check_metrics(good, cfg, mrep)
        set_change_filter(None)
        mlines = " ".join(ln for _, _, lines in mrep.rows for ln in lines)
        if "进度 1 条" not in mlines:
            ok = False
            print(f"❌ selftest seed 进度计数不为 1：{mlines!r}")
        else:
            print("✅ selftest seed 夹具进度计数为 1")

        # --- 坏样本：每项必须被对应检查抓住 ---
        # 注意：mutate 接收 (fixture_dir, fixture_copies)，副本类用例必须改「本用例自己的」副本，
        # 否则 env 已指向本用例的副本目录、改动落在别处 ⇒ 会漏检（这是本脚本自测抓到的自身 bug）。
        cases = [
            ("移除活动 change 的 design.md（未申报）→ completion 必须失败", "completion",
             lambda d, c: os.remove(os.path.join(d, "openspec/changes/%s/design.md" % SELFTEST_CHANGE))),
            ("申报段未覆盖被删成员 → completion 仍必须失败", "completion",
             lambda d, c: (
                 _edit(os.path.join(d, "openspec/changes/%s/workpad.md" % SELFTEST_CHANGE),
                       "## 门禁记录", "### 申报（删除 / 改名）\n\n- `other.md` — 删除 — 无关成员\n\n## 门禁记录"),
                 os.remove(os.path.join(d, "openspec/changes/%s/design.md" % SELFTEST_CHANGE)))),
            ("台账 pass 行 verified=false → workpad 必须失败", "workpad",
             lambda d, c: _edit(os.path.join(d, "openspec/changes/%s/workpad.md" % SELFTEST_CHANGE),
                                "| 2026-01-01T00:00+0800 | true |", "| 2026-01-01T00:00+0800 | false |")),
            ("删去台账 verified 列 → workpad 必须失败", "workpad",
             lambda d, c: _edit(os.path.join(d, "openspec/changes/%s/workpad.md" % SELFTEST_CHANGE),
                                "| 2026-01-01T00:00+0800 | true |", "| 2026-01-01T00:00+0800 |")),
            ("从 Phase 2 清单删去『边界类覆盖差集为空』→ test-quality 必须失败", "test-quality",
             lambda d, c: _edit(os.path.join(d, "WORKFLOW.md"), "边界类覆盖差集为空", "（缺）")),
            ("删去词汇表『可证伪证据（测试）』条目 → test-quality 必须失败", "test-quality",
             lambda d, c: _edit(os.path.join(d, "docs/glossary.md"), "**可证伪证据（测试）**", "**（缺）**")),
            ("破坏台账写入权整行 → experts 必须失败", "experts",
             lambda d, c: _edit(os.path.join(d, ".opencode/agents/engineering-backend-architect.md"),
                                "门禁记录行不可写", "门禁记录行可写")),
            ("移除『不适用』文件的义务归属句 → experts 必须失败", "experts",
             lambda d, c: _edit(os.path.join(d, ".opencode/agents/product-manager.md"),
                                "由 Phase 3 的接收方承担", "（无归属）")),
            ("插入清单外技能计数 → skill-count 必须失败", "skill-count",
             lambda d, c: _edit(os.path.join(d, "WORKFLOW.md"), "\n", "\n19 个流水线技能\n", count=1)),
            ("改动技能库一个字节 → skills 必须失败", "skills",
             lambda d, c: _edit(os.path.join(d, ".opencode/skills/grilling/SKILL.md"),
                                "\n", "\n# 被篡改\n", count=1)),
            ("篡改副本派生标记 → revision 必须失败", "revision",
             lambda d, c: _edit(c[0], "`revision` = `", "`revision` = `000000000000")),
            ("抹掉副本标记的反引号（格式不符）→ revision 必须失败", "revision",
             lambda d, c: _edit(c[0], "`revision` = `", "`revision` = ")),
            ("让两份副本不一致 → copies 必须失败", "copies",
             lambda d, c: _edit(c[1], "\n", "\n# 分叉\n", count=1)),
            ("让某 Requirement 失去唯一验证行 → specs 必须失败", "specs",
             lambda d, c: _edit(os.path.join(d, "openspec/specs/gate-quality/spec.md"),
                                "V2-R5-1", "V2-R9-1")),
            ("破坏章节行首锚定 → specs 必须失败", "specs",
             lambda d, c: _edit(os.path.join(d, "openspec/specs/gate-quality/spec.md"),
                                "## Definition of Done", "## DoD")),
            ("删掉审查员的排他声明 → experts 必须失败", "experts",
             lambda d, c: _edit(os.path.join(d, ".opencode/agents/engineering-code-reviewer.md"),
                                "本轴未覆盖", "（无声明）")),
            ("删掉实现专家的 upgrade 键（标记腐烂）→ experts 必须失败", "experts",
             lambda d, c: _edit(os.path.join(d, ".opencode/agents/engineering-backend-architect.md"),
                                "upgrade:", "（缺）")),
            ("删掉作用域内专家的简化标记整句 → experts 必须失败", "experts",
             lambda d, c: _edit(os.path.join(d, ".opencode/agents/engineering-backend-architect.md"),
                                "ceiling:", "（无标记）")),
            # --- 台账（workpad）与报告：夹具一律指向夹具自带的合成 change ---
            ("改动被审产物集成员一个字符 → workpad 必须失败（drift）", "workpad",
             lambda d, c: open(os.path.join(d, "CONTEXT.md"), "a", encoding="utf-8").write("\n# drift\n")),
            ("QAS 的 fitness check 不可执行 → architecture 必须失败", "architecture",
             lambda d, c: _edit(os.path.join(d, "openspec/changes", SELFTEST_CHANGE, "design.md"),
                                "| QAS-1 | 合成 | 合成 | 通过 | 合成机制 | 合成检查 |",
                                "| QAS-1 | 合成 | 合成 | 通过 | 合成机制 | 看起来可以 |")),
            ("架构关键 ADR 缺 Revisit Triggers → architecture 必须失败", "architecture",
             lambda d, c: _edit(os.path.join(d, "docs", "adr", "0001-selftest.md"),
                                "## Revisit Triggers", "## 已删除")),
            ("W0 DoD 层不是 L3 → guard 必须失败", "guard",
             lambda d, c: _edit(os.path.join(d, "openspec/changes", SELFTEST_CHANGE, "execution-contract.md"),
                                "- **DoD 层**: L3", "- **DoD 层**: L1")),
            ("删掉 context manifest → guard 必须失败", "guard",
             lambda d, c: os.remove(os.path.join(d, "templates", "context-manifest.yaml"))),
            ("门禁记录结论置为 return 却不给返工模式 → workpad 必须失败", "workpad",
             lambda d, c: _edit(os.path.join(d, "openspec/changes", SELFTEST_CHANGE, "workpad.md"),
                                "| pass | %s |" % NO_MODE, "| return | %s |" % NO_MODE)),
            ("门禁记录时间戳不可解析 → workpad 必须失败", "workpad",
             lambda d, c: _edit(os.path.join(d, "openspec/changes", SELFTEST_CHANGE, "workpad.md"),
                                "2026-01-01T00:00+0800", "不是时间戳")),
            ("把报告的结论改为枚举外取值 → reports 必须失败", "reports",
             lambda d, c: _edit(os.path.join(d, "openspec/changes", SELFTEST_CHANGE, "qc-report.md"),
                                "**结论**：`pass`", "**结论**：`maybe`")),
            ("从命令表删去一行 → commands 必须失败（判据不可达）", "commands",
             lambda d, c: _edit(os.path.join(d, "WORKFLOW.md"), "| `python3 scripts/verify.py scope` |",
                                "| （已删除）|")),
            ("从范围表删去一条源条目 → scope 必须失败（静默丢失）", "scope",
             lambda d, c: _edit(os.path.join(d, "openspec/changes", SELFTEST_CHANGE, "proposal.md"),
                                "| A2 | 二 | 本次纳入 | 本 change 交付 |\n", "")),
            ("已交付行缺交付落点 → scope 必须失败", "scope",
             lambda d, c: _edit(os.path.join(d, "openspec/changes", SELFTEST_CHANGE, "proposal.md"),
                                "| A1 | 一 | 已交付 | `%s` / T01 |" % SELFTEST_CHANGE, "| A1 | 一 | 已交付 | — |")),
            ("删掉报告的『被审产物集』字段 → reports 必须失败", "reports",
             lambda d, c: _edit(os.path.join(d, "openspec/changes", SELFTEST_CHANGE, "qc-report.md"),
                                "**被审产物集**：", "**原被审产物集**：")),
            ("有 design 却删掉质检报告 → reports 必须失败（R3）", "reports",
             lambda d, c: os.remove(os.path.join(
                 d, "openspec/changes", SELFTEST_CHANGE, "qc-report.md"))),
        ]
        for label, expect_check, mutate in cases:
            case_dir = os.path.join(tmp, re.sub(r"[^\w]+", "-", label)[:32])
            build_fixture(src_root, case_dir, cfg)
            case_copies, case_rev = _make_fake_copies(case_dir, cfg, case_dir)
            os.environ["OPENSPEC_RUNTIME_COPIES"] = os.pathsep.join(case_copies)
            if not os.path.isfile(os.path.join(case_dir, cfg["baseline_file"])):
                record_skills(case_dir, cfg)
            mutate(case_dir, case_copies)
            rep = run_all(case_dir, cfg)
            hit = [c for c, s, _ in rep.rows if c == expect_check and s == FAIL]
            if hit:
                print(f"✅ selftest 抓住：{label}")
            else:
                ok = False
                print(f"❌ selftest 漏检：{label}（{expect_check} 未失败）")
                rep.print()

        # --- R2：run_all 检查名集合 ≡ ALL_CHECKS ---
        if set(all_check_names()) != {n for n, _ in ALL_CHECKS}:
            ok = False
            print("❌ selftest：all_check_names 与 ALL_CHECKS 不一致")
        else:
            print("✅ selftest：共用清单 all_check_names ≡ ALL_CHECKS")

        # --- R6：隔离 — 污染 change B；--change A 时 reports 仍过；全扫则 FAIL ---
        iso = os.path.join(tmp, "iso-change")
        build_fixture(src_root, iso, cfg)
        iso_copies, _ = _make_fake_copies(iso, cfg, iso)
        os.environ["OPENSPEC_RUNTIME_COPIES"] = os.pathsep.join(iso_copies)
        if not os.path.isfile(os.path.join(iso, cfg["baseline_file"])):
            record_skills(iso, cfg)
        bad_b = os.path.join(iso, "openspec", "changes", "pollute-b")
        os.makedirs(bad_b, exist_ok=True)
        with open(os.path.join(bad_b, "design.md"), "w", encoding="utf-8") as fh:
            fh.write("# pollute B design\n")
        with open(os.path.join(bad_b, "qc-report.md"), "w", encoding="utf-8") as fh:
            fh.write("## 结论\n\n**结论**：`maybe`\n**返工模式**：`—`\n"
                     "**`attempt`**：1\n**被审产物集**：x\n")
        set_change_filter(SELFTEST_CHANGE)
        try:
            rep_a = Report()
            check_reports(iso, cfg, rep_a)
            a_ok = not any(s == FAIL for _, s, _ in rep_a.rows)
        finally:
            set_change_filter(None)
        rep_all = Report()
        check_reports(iso, cfg, rep_all)
        all_fail = any(s == FAIL for _, s, _ in rep_all.rows)
        if a_ok and all_fail:
            print("✅ selftest 抓住：--change 隔离（A 过 / 全扫 reports 失败）")
        else:
            ok = False
            print(f"❌ selftest 隔离失败：filtered_ok={a_ok} full_fail={all_fail}")

        # --- R5：进度-only 不改 G3 哈希；改 evidence 则变 ---
        hash_fx = os.path.join(tmp, "hash-g3")
        build_fixture(src_root, hash_fx, cfg)
        gp = load_gate_paths(hash_fx)
        before = aggregate(gate_files(gp, "G3", SELFTEST_CHANGE, hash_fx), hash_fx)
        pad = os.path.join(hash_fx, "openspec", "changes", SELFTEST_CHANGE, "workpad.md")
        with open(pad, "a", encoding="utf-8") as fh:
            fh.write("| %s | 3 | fixture | T99 | 1 | progress-only |\n" % SELFTEST_CHANGE)
        mid = aggregate(gate_files(gp, "G3", SELFTEST_CHANGE, hash_fx), hash_fx)
        probe = os.path.join(hash_fx, "openspec", "changes", SELFTEST_CHANGE,
                             "evidence", "probe.md")
        with open(probe, "a", encoding="utf-8") as fh:
            fh.write("\n# evidence drift\n")
        after = aggregate(gate_files(gp, "G3", SELFTEST_CHANGE, hash_fx), hash_fx)
        if before == mid and before != after:
            print("✅ selftest 抓住：G3 进度无关哈希 / 证据变更漂移")
        else:
            ok = False
            print(f"❌ selftest G3 哈希夹具失败：before={before} mid={mid} after={after}")

        # --- R1：汇总三分计；SKIP 不计通过 ---
        mix = Report()
        mix.add("a", PASS)
        mix.add("b", FAIL, ["x"])
        mix.add("c", SKIP, ["y"])
        mix.add("d", PASS)
        n_pass, n_fail, n_skip, _n_na = mix.counts()
        # 「通过」侧不得含 SKIP
        through = n_pass  # 诚实通过计数
        if n_pass == 2 and n_fail == 1 and n_skip == 1 and through == 2:
            # 捕获 print_summary 形状
            import io
            buf = io.StringIO()
            old_out = sys.stdout
            sys.stdout = buf
            try:
                rc = mix.print_summary()
            finally:
                sys.stdout = old_out
            out = buf.getvalue()
            if ("PASS=2" in out and "FAIL=1" in out and "SKIP=1" in out
                    and "「OpenSpec 产物齐全」" in out
                    and "「业务门禁通过」" in out and rc == 1):
                print("✅ selftest 抓住：汇总三分计 + 双结论 + SKIP 不计通过")
            else:
                ok = False
                print(f"❌ selftest 汇总形状不符：\n{out}")
        else:
            ok = False
            print(f"❌ selftest 三分计 counts 不符：{n_pass}/{n_fail}/{n_skip}")

        # --- R1b：分组三态（空组 / 全 SKIP ⇒ NOT EVALUATED；FAIL 优先）---
        import io

        def _summary(rep):
            buf = io.StringIO()
            old = sys.stdout
            sys.stdout = buf
            try:
                rc = rep.print_summary()
            finally:
                sys.stdout = old
            return rc, buf.getvalue()

        def _json_rc(rep):
            buf = io.StringIO()
            old = sys.stdout
            sys.stdout = buf
            try:
                rc = emit_json(rep, None)
            finally:
                sys.stdout = old
            return rc, json.loads(buf.getvalue())

        only_openspec = Report()
        only_openspec.add("revision", PASS)

        with_skip = Report()
        with_skip.add("revision", PASS)
        with_skip.add("workpad", PASS)
        with_skip.add("reports", SKIP, ["fixture"])

        biz_fail = Report()
        biz_fail.add("revision", PASS)
        biz_fail.add("workpad", FAIL, ["fixture"])

        empty = Report()

        all_skip = Report()
        all_skip.add("revision", PASS)
        all_skip.add("workpad", SKIP, ["fixture"])
        all_skip.add("reports", SKIP, ["fixture"])

        # (标签, Report, 期望退出码, overall, openspec, business, PASS 计数)
        tri_cases = [
            ("空业务组", only_openspec, 2,
             GROUP_NOT_EVALUATED, GROUP_PASS, GROUP_NOT_EVALUATED, 1),
            ("PASS+SKIP", with_skip, 0,
             GROUP_PASS, GROUP_PASS, GROUP_PASS, 2),
            ("业务 FAIL", biz_fail, 1,
             GROUP_FAIL, GROUP_PASS, GROUP_FAIL, 1),
            ("全 SKIP", all_skip, 2,
             GROUP_NOT_EVALUATED, GROUP_PASS, GROUP_NOT_EVALUATED, 1),
            ("全空", empty, 2,
             GROUP_NOT_EVALUATED, GROUP_NOT_EVALUATED, GROUP_NOT_EVALUATED, 0),
        ]
        tri_ok = True
        for label, rep, want_rc, want_all, want_open, want_biz, want_pass in tri_cases:
            rc, out = _summary(rep)
            jrc, payload = _json_rc(rep)
            segs = rep.segments()
            ok_case = (
                rc == want_rc and jrc == want_rc
                and rep.overall_status() == want_all
                and segs["openspec"]["status"] == want_open
                and segs["business"]["status"] == want_biz
                and rep.counts()[0] == want_pass
                and payload["overall"] == want_all
                and payload["segments"]["openspec"]["status"] == want_open
                and payload["segments"]["business"]["status"] == want_biz
                and payload["pass"] == want_pass
            )
            if want_biz == GROUP_NOT_EVALUATED:
                ok_case = ok_case and ("「业务门禁通过」: NOT EVALUATED" in out
                                       and "「业务门禁通过」: pass" not in out)
            if not ok_case:
                tri_ok = False
                print(f"❌ selftest 分组三态用例失败：{label}"
                      f"（rc={rc}/json={jrc}/overall={rep.overall_status()}）\n{out}")
        if tri_ok and only_openspec.exit_code(scoped=True) == 0 \
                and all_skip.exit_code(scoped=True) == 2:
            print("✅ selftest 抓住：分组三态（空组/全 SKIP/FAIL 优先）+ JSON 对齐")
        else:
            ok = False
            print("❌ selftest 单检查 scoped 退出码不符："
                  f"openspec={only_openspec.exit_code(scoped=True)} "
                  f"business={all_skip.exit_code(scoped=True)}")

        # --- 落地含 glob 字面量时哈希仍可算（不 FileNotFoundError）---
        glob_fx = os.path.join(tmp, "glob-landing")
        build_fixture(src_root, glob_fx, cfg)
        contract = os.path.join(glob_fx, "openspec/changes", SELFTEST_CHANGE, "execution-contract.md")
        with open(contract, "a", encoding="utf-8") as fh:
            fh.write("\n- **落地文件集**:\n"
                     "  - `openspec/changes/%s/evidence/**`\n" % SELFTEST_CHANGE)
        try:
            files = gate_files(load_gate_paths(glob_fx), "G3", SELFTEST_CHANGE, glob_fx)
            _ = aggregate(files, glob_fx)
            if files and all(os.path.isfile(os.path.join(glob_fx, f)) for f in files):
                print("✅ selftest 抓住：落地 glob 展开后 G3 哈希可算")
            else:
                ok = False
                print(f"❌ selftest 落地 glob 展开失败：files={files}")
        except OSError as exc:
            ok = False
            print(f"❌ selftest 落地 glob 仍炸哈希：{exc}")

        # --- 能力补全：正样本（直接调 6 个 check）+ 负样本 ---
        cc_fx = os.path.join(tmp, "cc-good")
        build_fixture(src_root, cc_fx, cfg)
        _seed_cc_change(cc_fx, src_root)
        set_change_filter(CC_CHANGE)
        cc_rep = Report()
        for cname, cfn in (
                ("clarify", check_clarify),
                ("assumptions", check_assumptions),
                ("selection", check_selection),
                ("coverage", check_coverage),
                ("standards", check_standards),
                ("presence", check_presence),
                ("intake", check_intake),
                ("trace", check_trace),
                ("architecture-fitness", check_architecture_fitness),
                ("test-evidence", check_test_evidence),
                ("quality-metrics", check_quality_metrics),
                ("ambiguity-scan", check_ambiguity_scan),
                ("implement-trace", check_implement_trace),
                ("selection-order", check_selection_order),
                ("fault-derivation", check_fault_derivation),
        ):
            cfn(cc_fx, cfg, cc_rep)
        set_change_filter(None)
        cc_fail = [(c, s, lines) for c, s, lines in cc_rep.rows if s != PASS]
        if cc_fail:
            ok = False
            print("❌ selftest 能力补全正样本未全 PASS：")
            for c, s, lines in cc_fail:
                print(f"   {c}: {s}")
                for ln in lines[:8]:
                    print(f"      {ln}")
        else:
            print("✅ selftest 能力补全正样本："
                  "clarify/assumptions/selection/coverage/standards/presence/intake/trace/"
                  "architecture-fitness/test-evidence/quality-metrics/implement-trace/"
                  "selection-order/fault-derivation 全 PASS")

        def _cc_case(label, expect, mutate, strict=False):
            nonlocal ok
            case_dir = os.path.join(tmp, "cc-" + re.sub(r"[^\w]+", "-", label)[:40])
            build_fixture(src_root, case_dir, cfg)
            _seed_cc_change(case_dir, src_root)
            mutate(case_dir)
            set_change_filter(CC_CHANGE)
            set_strict(strict)
            rep = Report()
            dispatch_cc = {
                "clarify": check_clarify,
                "assumptions": check_assumptions,
                "selection": check_selection,
                "coverage": check_coverage,
                "standards": check_standards,
                "presence": check_presence,
                "intake": check_intake,
                "trace": check_trace,
                "architecture-fitness": check_architecture_fitness,
                "test-evidence": check_test_evidence,
                "quality-metrics": check_quality_metrics,
                "ambiguity-scan": check_ambiguity_scan,
                "implement-trace": check_implement_trace,
                "selection-order": check_selection_order,
                "fault-derivation": check_fault_derivation,
            }
            dispatch_cc[expect](case_dir, cfg, rep)
            set_strict(False)
            set_change_filter(None)
            hit = [c for c, s, _ in rep.rows if c == expect and s == FAIL]
            if hit:
                print(f"✅ selftest 抓住：{label}")
            else:
                ok = False
                print(f"❌ selftest 漏检：{label}（{expect} 未失败）")
                rep.print()

        def _rm_grid_row(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "clarify.md")
            _edit(p, "| 10 | 占位符/模糊表述 |", "| REMOVED | 占位符/模糊表述 |")
            # 删掉第 10 行整行
            with open(p, encoding="utf-8") as fh:
                lines = fh.readlines()
            out = []
            for ln in lines:
                if ln.startswith("| 10 | 占位符/模糊表述 |") or ln.startswith("| REMOVED | 占位符/模糊表述 |"):
                    continue
                out.append(ln)
            with open(p, "w", encoding="utf-8") as fh:
                fh.writelines(out)

        def _missing_no_disp(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "clarify.md")
            _edit(p,
                  "| 1 | 功能范围与行为 | 仅导出当前筛选结果为 CSV；按钮入口在列表页 | 必答 | Clear | 方向锚 + 决策 D2；architecture §2 |",
                  "| 1 | 功能范围与行为 | 仅导出当前筛选结果为 CSV；按钮入口在列表页 | 必答 | Missing |  |")

        def _q_missing_ab(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "clarify.md")
            with open(p, encoding="utf-8") as fh:
                t = fh.read()
            # 清空 Q1 的选 A / 选 B 后果列（第 8、9 列）；保留默认假设/优先级列
            t = t.replace(
                "| Q1 | 导出范围是「当前筛选结果」还是「整表/勾选行」？ | 导出查询语义 | clarify / architecture / coverage | 5 | 1 | 5 | 与列表同源筛选，行数可对账 | 需另做勾选协议与部分导出 API | 当前筛选结果（与列表同一 filter DSL） | 用户明确 | 默认当前筛选结果 | P0 |",
                "| Q1 | 导出范围是「当前筛选结果」还是「整表/勾选行」？ | 导出查询语义 | clarify / architecture / coverage | 5 | 1 | 5 |  |  | 当前筛选结果（与列表同一 filter DSL） | 用户明确 | 默认当前筛选结果 | P0 |",
            )
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(t)

        def _del_cand(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "selection-matrix.md")
            with open(p, encoding="utf-8") as fh:
                lines = fh.readlines()
            out = [ln for ln in lines if not ln.startswith("| C 前端导出 |")]
            with open(p, "w", encoding="utf-8") as fh:
                fh.writelines(out)

        def _bad_weight_total(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "selection-matrix.md")
            _edit(p, "| **加权分** | — | 65 | 48 | 29 |",
                  "| **加权分** | — | 99 | 48 | 29 |")

        def _del_adr_revisit(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "adr", "0001-order-export.md")
            _edit(p, "## Revisit Triggers", "## Deleted Triggers")

        def _no_high_risk_neg(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "evidence", "coverage-matrix.md")
            with open(p, encoding="utf-8") as fh:
                t = fh.read()
            # 把 PII 负样本改成“正”样本，保留该行使高风险缺负样本可被检出
            t = t.replace("| 负：无权限 403 |", "| 正：无权限 403 |")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(t)

        def _del_std_section(d):
            p = os.path.join(d, "standards", "java.md")
            _edit(p, "## 10. 禁止项", "## 已删除禁止项")

        def _wrong_grid_dim(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "clarify.md")
            _edit(p, "| 1 | 功能范围与行为 |", "| 1 | 功能 |")

        for label, expect, mut in (
                ("删网格一行 → clarify FAIL", "clarify", _rm_grid_row),
                ("Missing 不写处置 → clarify FAIL", "clarify", _missing_no_disp),
                ("问题卡缺选 A/B 后果 → clarify FAIL", "clarify", _q_missing_ab),
                ("删除一个候选 → selection FAIL", "selection", _del_cand),
                ("改加权分数字 → selection FAIL", "selection", _bad_weight_total),
                ("删除 ADR 的 Revisit Triggers → selection FAIL", "selection", _del_adr_revisit),
                ("高风险需求无负样本 → coverage FAIL", "coverage", _no_high_risk_neg),
                ("删除 standards/java.md 一节 → standards FAIL", "standards", _del_std_section),
                ("网格维度名改错 → clarify FAIL", "clarify", _wrong_grid_dim),
        ):
            _cc_case(label, expect, mut)

        def _intake_missing_dim(d):
            """data 面：领域与数据模型 Missing 无处置。"""
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "clarify.md")
            _edit(p,
                  "| 2 | 领域与数据模型 | Order 为主实体；导出行字段清单固定；审计日志独立实体 | 必答 | Clear | architecture §3；coverage REQ-FIELD |",
                  "| 2 | 领域与数据模型 | Order 为主实体；导出行字段清单固定；审计日志独立实体 | 必答 | Missing |  |")

        def _intake_api_missing_dim(d):
            """API 面：功能范围与行为 Missing 无处置（CC_SURFACE_DIM_REQ['API']）。"""
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "clarify.md")
            _edit(p,
                  "| 1 | 功能范围与行为 | 仅导出当前筛选结果为 CSV；按钮入口在列表页 | 必答 | Clear | 方向锚 + 决策 D2；architecture §2 |",
                  "| 1 | 功能范围与行为 | 仅导出当前筛选结果为 CSV；按钮入口在列表页 | 必答 | Missing |  |")

        def _intake_profile_must_dim(d):
            """画像「必答维度」显式列出的维 Missing 无处置（与 surface 派生正交对账）。"""
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "clarify.md")
            # 把「完成信号」标进必答维度，再置 Missing
            _edit(p,
                  "| 必答维度 | 功能范围与行为, 领域与数据模型, 非功能质量属性, 边界与失败处理, 约束与权衡 |",
                  "| 必答维度 | 功能范围与行为, 领域与数据模型, 非功能质量属性, 边界与失败处理, 约束与权衡, 完成信号 |")
            _edit(p,
                  "| 9 | 完成信号 | 样例填满且自检四条通过；真实项目则以 G0/G2 产物+矩阵证据为准 | 条件 | Clear | README 完成标准；DoR 勾选 |",
                  "| 9 | 完成信号 | 样例填满且自检四条通过；真实项目则以 G0/G2 产物+矩阵证据为准 | 必答 | Missing |  |")

        def _trace_drop_req(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "requirement-trace.md")
            with open(p, encoding="utf-8") as fh:
                lines = fh.readlines()
            with open(p, "w", encoding="utf-8") as fh:
                fh.writelines(ln for ln in lines if not ln.startswith("| REQ-FILTER |"))


        def _amb_rm_sec2p(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "clarify.md")
            with open(p, encoding="utf-8") as fh:
                t = fh.read()
            # 删除 §2′ 整节（到下一 ##）
            import re as _re
            t2, n = _re.subn(r"\n## 2′\. 歧义扫描[\s\S]*?(?=\n## )", "\n", t, count=1)
            if n == 0:
                t2 = t.replace("## 2′. 歧义扫描", "## REMOVED_AMB")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(t2)

        def _clarify_bad_source(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "clarify.md")
            with open(p, encoding="utf-8") as fh:
                t = fh.read()
            t = t.replace("| 用户明确 | 默认当前筛选结果 | P0 |",
                          "| 猜测 | 默认当前筛选结果 | P0 |", 1)
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(t)

        def _amb_rm_recall_count(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "clarify.md")
            with open(p, encoding="utf-8") as fh:
                lines = fh.readlines()
            out = [ln for ln in lines if not ln.startswith("| 加戏 |")]
            with open(p, "w", encoding="utf-8") as fh:
                fh.writelines(out)

        for label, expect, mut in (
                ("来源=猜测 → clarify FAIL", "clarify", _clarify_bad_source),
        ):
            _cc_case(label, expect, mut)
        def _amb_same_class(d):
            """≥4 行但歧义类去重后 <2 ⇒ FAIL。"""
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "clarify.md")
            with open(p, encoding="utf-8") as fh:
                t = fh.read()
            # 把 §2′ 表内非「术语」的类名一律改成「术语」
            sec = _h2_section(t, "歧义扫描")
            if sec:
                new_sec = sec
                for cls in ("边界", "例外", "度量", "角色", "时序", "所有权", "失败语义"):
                    new_sec = new_sec.replace(f"| {cls} |", "| 术语 |")
                t = t.replace(sec, new_sec)
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(t)

        def _amb_drop_p0_ex(d):
            """只删 §2″ 中一个 P0 REQ 的示例行（保留需求条目）。"""
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "clarify.md")
            with open(p, encoding="utf-8") as fh:
                t = fh.read()
            sec = _h2_section(t, "示例映射")
            if sec:
                lines = sec.splitlines(keepends=True)
                new_sec = "".join(
                    ln for ln in lines if not ln.startswith("| REQ-FILTER |")
                )
                t = t.replace(sec, new_sec)
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(t)

        def _amb_bad_example(d):
            """例子含不可判定措辞「优雅处理」。"""
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "clarify.md")
            with open(p, encoding="utf-8") as fh:
                t = fh.read()
            t = t.replace(
                "WHEN 列表 filter=status:paid THEN 导出行全部 status=paid",
                "WHEN 导出失败 THEN 系统应优雅处理",
                1,
            )
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(t)

        for label, expect, mut in (
                ("删 §2′ → ambiguity-scan FAIL", "ambiguity-scan", _amb_rm_sec2p),
                ("§7 少一个计数 → ambiguity-scan strict FAIL", "ambiguity-scan", _amb_rm_recall_count),
                ("同类凑数不足两类 → ambiguity-scan strict FAIL", "ambiguity-scan", _amb_same_class),
                ("P0 缺例子 → ambiguity-scan strict FAIL", "ambiguity-scan", _amb_drop_p0_ex),
                ("坏例子措辞 → ambiguity-scan strict FAIL", "ambiguity-scan", _amb_bad_example),
        ):
            _cc_case(label, expect, mut, strict=True)

        def _impl_good_contract():
            return (
                "# Execution Contract（implement-trace selftest）\n\n"
                "### T01 — sample slice\n\n"
                "- **Title**: sample\n"
                "- **Status**: done\n\n"
                "#### 改前读路径（必填）\n\n"
                "- **CodeGraph**：`codegraph explore \"Foo\"` → 入口 Foo.bar / 调用者 Baz / 状态写入 Store / 相邻测试 FooTest\n"
                "- **复用实现**：`src/Foo.java:42` + 复用校验逻辑 + 必须改变阈值阈值\n"
                "- **静态图盲区**：N/A: 无 Spring/MQ/迁移\n\n"
                "#### 改中走真实入口（必填）\n\n"
                "- **失败用例（调用方）**：`FooTest.rejectsBadRate` + 红输出指针 `evidence/red.txt`\n"
                "- **实现后**：正常 1 次 `pytest -k ok` → PASS；失败 1 次 `pytest -k bad` → FAIL as expected\n"
                "- **改接口**：N/A: 未改接口\n"
                "- **改状态**：N/A: 未改状态\n\n"
                "#### 改后验可用验可读（必填）\n\n"
                "- **diff vs 预计影响面**：漏掉：无／新增：无\n"
                "- **可读性维护任务**：把频率改为按设备型号配置 → 改 Foo.ratePolicy；保留上限校验；跑 FooTest\n"
                "- **只能靠原作者讲解**：可独立完成\n"
            )

        def _impl_seed_good(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "execution-contract.md")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(_impl_good_contract())

        def _impl_rm_pre(d):
            _impl_seed_good(d)
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "execution-contract.md")
            with open(p, encoding="utf-8") as fh:
                t = fh.read()
            t2, n = re.subn(
                r"\n#### 改前读路径[\s\S]*?(?=\n#### )", "\n", t, count=1)
            if n == 0:
                t2 = t.replace("改前读路径", "REMOVED_PRE")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(t2)

        def _impl_no_pathline(d):
            _impl_seed_good(d)
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "execution-contract.md")
            with open(p, encoding="utf-8") as fh:
                t = fh.read()
            t = t.replace("`src/Foo.java:42` + 复用校验逻辑 + 必须改变阈值阈值",
                          "复用校验逻辑（无行号）")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(t)

        def _impl_no_maint(d):
            _impl_seed_good(d)
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "execution-contract.md")
            with open(p, encoding="utf-8") as fh:
                t = fh.read()
            t = t.replace(
                "- **可读性维护任务**：把频率改为按设备型号配置 → 改 Foo.ratePolicy；保留上限校验；跑 FooTest\n",
                "- **说明**：略\n")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(t)

        # 正样本：好契约 → PASS
        good_impl = os.path.join(tmp, "impl-trace-good")
        build_fixture(src_root, good_impl, cfg)
        _seed_cc_change(good_impl, src_root)
        _impl_seed_good(good_impl)
        set_change_filter(CC_CHANGE)
        set_strict(True)
        gi_rep = Report()
        check_implement_trace(good_impl, cfg, gi_rep)
        set_change_filter(None)
        set_strict(False)
        gi_fail = [r for r in gi_rep.rows if r[0] == "implement-trace" and r[1] != PASS]
        if gi_fail:
            ok = False
            print("❌ selftest implement-trace 好样本未 PASS")
            gi_rep.print()
        else:
            print("✅ selftest implement-trace 好样本 PASS")

        for label, expect, mut in (
                ("删改前块 → implement-trace FAIL", "implement-trace", _impl_rm_pre),
                ("复用无 path:line → implement-trace FAIL", "implement-trace", _impl_no_pathline),
                ("改后缺维护任务 → implement-trace FAIL", "implement-trace", _impl_no_maint),
        ):
            _cc_case(label, expect, mut, strict=True)

        # --- selection-order 负样本 ---
        def _so_rm_sec0(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "selection-matrix.md")
            with open(p, encoding="utf-8") as fh:
                t = fh.read()
            # 删除 §0 选型顺序整节（到下一个 ## ）
            t2 = re.sub(
                r"(?ms)^## 0\.\s*选型顺序.*?(?=^## \d)",
                "",
                t,
            )
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(t2)

        def _so_ext_no_change(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "selection-matrix.md")
            with open(p, encoding="utf-8") as fh:
                lines = fh.readlines()
            out = []
            for ln in lines:
                if ln.startswith("| ③ |") or (ln.startswith("| ③") and "外查" in ln):
                    ln = ("| ③ | 有缺口再外查 | 触发外查 |"
                          " https://docs.example.com/mq | 无 |\n")
                out.append(ln)
            with open(p, "w", encoding="utf-8") as fh:
                fh.writelines(out)

        def _so_ext_only_cands(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "selection-matrix.md")
            with open(p, encoding="utf-8") as fh:
                t = fh.read()
            # 替换候选表为纯外部中间件
            new_cands = (
                "## 2. 候选\n\n"
                "| 候选 | 做法 | 优点 | 失败模式 | 运维成本 | 迁移成本 | 可逆性 |\n"
                "|------|------|------|----------|----------|----------|--------|\n"
                "| Kafka | 外部消息队列 | 吞吐高 | 运维复杂 | 高 | 高 | 难逆 |\n"
                "| Redis Stream | 外部流 | 简单 | 丢消息 | 中 | 中 | 部分 |\n"
            )
            t2 = re.sub(
                r"(?ms)^## 2\.\s*候选\n.*?(?=^## \d)",
                new_cands + "\n",
                t,
            )
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(t2)

        for label, expect, mut in (
                ("删 §0 → selection-order FAIL", "selection-order", _so_rm_sec0),
                ("③ 外查无「改变」→ selection-order FAIL", "selection-order", _so_ext_no_change),
                ("候选全外部中间件 → selection FAIL", "selection", _so_ext_only_cands),
        ):
            _cc_case(label, expect, mut, strict=True)


        # --- fault-derivation 负样本 ---
        def _fd_seed_good(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "test-strategy.md")
            body = (
                "# Test Strategy\n\n## 1. 风险分层（高/中/低）与依据\n\n"
                "| 风险项 | 层级 | 依据 |\n|--------|------|------|\n"
                "| 故障注入路径 | 高 | 指令 C dogfood |\n\n"
                "## 4′. 结构性风险 → 用例 → 断言（故障推导）\n\n"
                "| 信号 ID | 识别信号 | 触发证据（需求 / 代码路径） | 应推导用例 | 断言口径（可观察） | 层次 L1/L2/L3 | 环境 / 工具 | 绑定 AS-id |\n"
                "|---------|----------|------------------------------|------------|--------------------|---------------|-------------|------------|\n"
            )
            rows = []
            for i, name in enumerate(
                    ["时间边界", "跨节点乱序", "重复投递与并发", "部分成功后崩溃",
                     "极端负载与恢复", "依赖变慢或断连", "多实例共享状态"], 1):
                if i == 1:
                    rows.append(
                        f"| S{i} | {name} | selftest 变异时钟 | T-S1-deadline | "
                        f"截止后任务状态=expired 且通知数=1 | L1 | 可控时钟 | AS-S1 |\n")
                else:
                    rows.append(
                        f"| S{i} | {name} | 未触发: 本夹具无对应实现路径 | — | — | L1 | — | N/A: 未触发 |\n")
            body += "".join(rows)
            body += (
                "\n## 4″. 反向验证\n\n"
                "| 变异（故意错误的实现） | 应失败的用例 ID | 实际结果（命令 + 输出） | 结论（抓住 / 未抓住） |\n"
                "|------------------------|-----------------|-------------------------|------------------------|\n"
                "| 删截止校验 | T-S1-deadline | `python3 scripts/verify.py selftest` → 抓住 | 抓住 |\n"
            )
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(body)

        def _fd_rm_triggered(d):
            _fd_seed_good(d)
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "test-strategy.md")
            with open(p, encoding="utf-8") as fh:
                lines = fh.readlines()
            out = [ln for ln in lines if not ln.startswith("| S1 |")]
            with open(p, "w", encoding="utf-8") as fh:
                fh.writelines(out)

        def _fd_flaky_assert(d):
            _fd_seed_good(d)
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "test-strategy.md")
            with open(p, encoding="utf-8") as fh:
                t0 = fh.read()
            t0 = t0.replace("截止后任务状态=expired 且通知数=1",
                            "线程刚好醒来后方法返回成功")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(t0)

        def _fd_not_caught(d):
            _fd_seed_good(d)
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "test-strategy.md")
            with open(p, encoding="utf-8") as fh:
                t0 = fh.read()
            t0 = t0.replace("| 抓住 |", "| 未抓住 |")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(t0)

        def _fd_na_alongside(d):
            _fd_seed_good(d)
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "test-strategy.md")
            with open(p, encoding="utf-8") as fh:
                t0 = fh.read()
            t0 = t0.replace(
                "## 4′. 结构性风险 → 用例 → 断言（故障推导）\n",
                "## 4′. 结构性风险 → 用例 → 断言（故障推导）\n\n"
                "> N/A: S2/S5 不适用（无对应路径）\n\n",
            )
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(t0)

        # seed into cc positive: ensure order-export fixture has fault N/A or section
        # (positive sample may SKIP if no test-strategy — seed adds one via mutate on fixture)
        # Attach to _seed by writing N/A into CC change test-strategy if missing after seed
        # Handled: fault-derivation on cc positive — add seed patch before positive run

        for label, expect, mut in (
                ("删已触发 S1 → fault-derivation FAIL", "fault-derivation", _fd_rm_triggered),
                ("断言写线程刚好醒来 → fault-derivation FAIL", "fault-derivation", _fd_flaky_assert),
                ("§4″ 结论未抓住 → fault-derivation FAIL", "fault-derivation", _fd_not_caught),
                ("§4′ N/A 与数据行并存 → fault-derivation FAIL", "fault-derivation", _fd_na_alongside),
        ):
            _cc_case(label, expect, mut, strict=True)


        # intake/trace：非 strict 记 ADVISORY 且 PASS；strict 必须 FAIL
        for label, expect, mut in (
                ("类型必答维度 Missing 无处置 → intake strict FAIL", "intake", _intake_missing_dim),
                ("API 面必答维 Missing 无处置 → intake strict FAIL", "intake", _intake_api_missing_dim),
                ("画像必答维度 Missing 无处置 → intake strict FAIL", "intake", _intake_profile_must_dim),
                ("trace 缺 REQ 行 → trace strict FAIL", "trace", _trace_drop_req),
        ):
            _cc_case(label, expect, mut, strict=True)

        # 非 strict：同一缺口不得 FAIL
        soft_dir = os.path.join(tmp, "cc-intake-soft")
        build_fixture(src_root, soft_dir, cfg)
        _seed_cc_change(soft_dir, src_root)
        _intake_missing_dim(soft_dir)
        set_change_filter(CC_CHANGE)
        set_strict(False)
        soft_rep = Report()
        check_intake(soft_dir, cfg, soft_rep)
        set_change_filter(None)
        soft_fail = [r for r in soft_rep.rows if r[0] == "intake" and r[1] == FAIL]
        soft_adv = any("ADVISORY:" in ln for _, _, lines in soft_rep.rows for ln in lines)
        if soft_fail or not soft_adv:
            ok = False
            print("❌ selftest intake 非 strict 应 PASS+ADVISORY")
            soft_rep.print()
        else:
            print("✅ selftest intake 非 strict：PASS + ADVISORY 行")

        # fault-derivation：同一缺口非 strict 记 ADVISORY 且 PASS；strict 已在上面 FAIL
        soft_fd_dir = os.path.join(tmp, "cc-fault-soft")
        build_fixture(src_root, soft_fd_dir, cfg)
        _seed_cc_change(soft_fd_dir, src_root)
        _fd_rm_triggered(soft_fd_dir)
        set_change_filter(CC_CHANGE)
        set_strict(False)
        soft_fd_rep = Report()
        check_fault_derivation(soft_fd_dir, cfg, soft_fd_rep)
        set_change_filter(None)
        soft_fd_fail = [r for r in soft_fd_rep.rows
                        if r[0] == "fault-derivation" and r[1] == FAIL]
        soft_fd_adv = any("ADVISORY:" in ln for _, _, lines in soft_fd_rep.rows
                          for ln in lines)
        if soft_fd_fail or not soft_fd_adv:
            ok = False
            print("❌ selftest fault-derivation 非 strict 应 PASS+ADVISORY")
            soft_fd_rep.print()
        else:
            print("✅ selftest fault-derivation 非 strict：PASS + ADVISORY 行")

        def _fit_write(d, body):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "architecture-fitness.md")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(body)

        _FIT_HDR = (
            "# Architecture Fitness\n"
            "## 1. 架构约束\n"
            "| ID | 约束 | 来源 | 可执行核对 | 频率 |\n"
            "|----|------|------|------------|------|\n"
            "| C1 | stdlib | phase0 | `python3 scripts/verify.py commands` | 每次 |\n"
        )

        def _fit_manual(d):
            _fit_write(d, _FIT_HDR + """## 2. QAS fitness（命令 + 频率）
| QAS | 命令 | 频率 / 断言 | 证据指针 |
|-----|------|-------------|----------|
| QAS-1 | 人工对照 | 每次 | evidence/x |
## 3. Seam 影响面
| Seam | 触发？ | 命令（CodeGraph 或兜底） | 输出摘要 | N/A 理由（若 N/A） |
|------|--------|--------------------------|----------|-------------------|
| S1 | 是 | `python3 scripts/verify.py commands` | PASS=1 FAIL=0；evidence/commands | — |
## 4. ADR 一致性
| 引用 ADR | 可解析？ | Consequences | Revisit Triggers | 备注 |
|----------|----------|--------------|------------------|------|
| 本 change 新难回退 ADR | N/A | — | — | N/A 理由：无新 ADR |
""")

        def _fit_seam_no_out(d):
            _fit_write(d, _FIT_HDR + """## 2. QAS fitness（命令 + 频率）
| QAS | 命令 | 频率 / 断言 | 证据指针 |
|-----|------|-------------|----------|
| QAS-1 | `python3 scripts/verify.py commands` | 每次 | evidence/commands-out |
## 3. Seam 影响面
| Seam | 触发？ | 命令（CodeGraph 或兜底） | 输出摘要 | N/A 理由（若 N/A） |
|------|--------|--------------------------|----------|-------------------|
| S1 | 是 | `python3 scripts/verify.py commands` |  | — |
## 4. ADR 一致性
| 引用 ADR | 可解析？ | Consequences | Revisit Triggers | 备注 |
|----------|----------|--------------|------------------|------|
| 本 change 新难回退 ADR | N/A | — | — | N/A 理由：无新 ADR |
""")

        def _fit_print_fake(d):
            _fit_write(d, _FIT_HDR + """## 2. QAS fitness（命令 + 频率）
| QAS | 命令 | 频率 / 断言 | 证据指针 |
|-----|------|-------------|----------|
| QAS-1 | `python3 -c "print('ok')"` | 每次 | evidence/x |
## 3. Seam 影响面
| Seam | 触发？ | 命令（CodeGraph 或兜底） | 输出摘要 | N/A 理由（若 N/A） |
|------|--------|--------------------------|----------|-------------------|
| S1 | 是 | `python3 -c "print('seam-ok')"` | seam-ok | — |
## 4. ADR 一致性
| 引用 ADR | 可解析？ | Consequences | Revisit Triggers | 备注 |
|----------|----------|--------------|------------------|------|
| 本 change 新难回退 ADR | N/A | — | — | N/A 理由：无新 ADR |
""")

        def _fit_selfref(d):
            _fit_write(d, _FIT_HDR + """## 2. QAS fitness（命令 + 频率）
| QAS | 命令 | 频率 / 断言 | 证据指针 |
|-----|------|-------------|----------|
| QAS-1 | `python3 scripts/verify.py architecture-fitness --change cc-sample` | 每次 | evidence/x |
## 3. Seam 影响面
| Seam | 触发？ | 命令（CodeGraph 或兜底） | 输出摘要 | N/A 理由（若 N/A） |
|------|--------|--------------------------|----------|-------------------|
| S1 | 是 | `python3 scripts/verify.py commands` | PASS=1；evidence/commands | — |
## 4. ADR 一致性
| 引用 ADR | 可解析？ | Consequences | Revisit Triggers | 备注 |
|----------|----------|--------------|------------------|------|
| 本 change 新难回退 ADR | N/A | — | — | N/A 理由：无新 ADR |
""")

        def _fit_good(d):
            _fit_write(d, _FIT_HDR + """## 2. QAS fitness（命令 + 频率）
| QAS | 命令 | 频率 / 断言 | 证据指针 |
|-----|------|-------------|----------|
| QAS-1 | `python3 scripts/verify.py commands` | 每次；断言差集空 | evidence/architecture/commands-out.txt（PASS=） |
## 3. Seam 影响面
| Seam | 触发？ | 命令（CodeGraph 或兜底） | 输出摘要 | N/A 理由（若 N/A） |
|------|--------|--------------------------|----------|-------------------|
| S1 | 是 | `python3 scripts/verify.py architecture` | PASS=1 FAIL=0；evidence/architecture/architecture-out.txt | — |
## 4. ADR 一致性
| 引用 ADR | 可解析？ | Consequences | Revisit Triggers | 备注 |
|----------|----------|--------------|------------------|------|
| 本 change 新难回退 ADR | N/A | — | — | N/A 理由：夹具无新难回退 ADR |
""")

        for label, expect, mut in (
                ("高优 QAS 人工对照 → architecture-fitness strict FAIL",
                 "architecture-fitness", _fit_manual),
                ("Seam 无输出摘要 → architecture-fitness strict FAIL",
                 "architecture-fitness", _fit_seam_no_out),
                ("print 占位证据 → architecture-fitness strict FAIL",
                 "architecture-fitness", _fit_print_fake),
                ("QAS 自指 architecture-fitness → strict FAIL",
                 "architecture-fitness", _fit_selfref),
        ):
            _cc_case(label, expect, mut, strict=True)

        fit_soft = os.path.join(tmp, "cc-fit-soft")
        build_fixture(src_root, fit_soft, cfg)
        _seed_cc_change(fit_soft, src_root)
        _fit_manual(fit_soft)
        set_change_filter(CC_CHANGE)
        set_strict(False)
        fit_rep = Report()
        check_architecture_fitness(fit_soft, cfg, fit_rep)
        set_change_filter(None)
        fit_fail = [r for r in fit_rep.rows if r[0] == "architecture-fitness" and r[1] == FAIL]
        fit_adv = any("ADVISORY:" in ln for _, _, lines in fit_rep.rows for ln in lines)
        if fit_fail or not fit_adv:
            ok = False
            print("❌ selftest architecture-fitness 非 strict 应 PASS+ADVISORY")
        else:
            print("✅ selftest architecture-fitness 非 strict：PASS + ADVISORY 行")

        fit_ok_dir = os.path.join(tmp, "cc-fit-good")
        build_fixture(src_root, fit_ok_dir, cfg)
        _seed_cc_change(fit_ok_dir, src_root)
        _fit_good(fit_ok_dir)
        set_change_filter(CC_CHANGE)
        set_strict(True)
        fit_ok_rep = Report()
        check_architecture_fitness(fit_ok_dir, cfg, fit_ok_rep)
        set_strict(False)
        set_change_filter(None)
        if any(s == FAIL for c, s, _ in fit_ok_rep.rows if c == "architecture-fitness"):
            ok = False
            print("❌ selftest architecture-fitness 好样本 strict 应 PASS")
            fit_ok_rep.print()
        else:
            print("✅ selftest architecture-fitness 好样本 strict PASS")

        def _te_passing_no_result(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "evidence", "coverage-matrix.md")
            with open(p, encoding="utf-8") as fh:
                lines = fh.readlines()
            out = []
            for ln in lines:
                if ln.startswith("| REQ-FILTER |") and "T-FILTER-01" in ln:
                    ln = ln.replace("| planned |", "| passing |").replace("（示例）", "实跑 ")
                out.append(ln)
            with open(p, "w", encoding="utf-8") as fh:
                fh.writelines(out)
            tr = os.path.join(d, "openspec/changes", CC_CHANGE, "evidence", "test-results.md")
            with open(tr, "w", encoding="utf-8") as fh:
                fh.write("# Test Results\n## 汇总\n| 字段 | 值 |\n|------|----|\n| 命令 | `./mvnw test` |\n| 时间 | 2026-11-22T12:00Z |\n| 通过 | 0 |\n| 失败 | 0 |\n| 跳过 | 0 |\n## 明细\n| 测试 ID | 结果 | 证据 |\n|---------|------|------|\n| OTHER | pass | x |\n")

        def _te_all_planned_g3(d):
            y = os.path.join(d, "openspec/changes", CC_CHANGE, ".openspec.yaml")
            _edit(y, "status: designed", "status: in-progress")
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "evidence", "coverage-matrix.md")
            with open(p, encoding="utf-8") as fh:
                t = fh.read()
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(t.replace("| passing |", "| planned |"))

        def _qm_missing_lint(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "evidence", "quality-metrics.md")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("""# Quality Metrics
| 度量 | 命令 | 频率 | 结果 | 证据路径 | 豁免理由 |
|------|------|------|------|----------|----------|
| 复杂度 | `radon cc -s .` | 每次 PR | grade A | evidence/qm.txt | — |
| 重复率 | `jscpd .` | 每次 PR | 0% | evidence/qm.txt | — |
| 公共 API 文档 | `echo docs-ok` | 每次发布 | ok | evidence/qm.txt | — |
| 依赖/安全 | `pip audit` | 每周 | 0 | evidence/qm.txt | — |
""")

        def _cov_passing_placeholder(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "evidence", "coverage-matrix.md")
            with open(p, "a", encoding="utf-8") as fh:
                fh.write(
                    "| REQ-FILTER | 假绿 | 负：占位证据 | T-PLACEHOLDER | L1 | （示例）假绿 | passing |\n"
                )

        def _qm_proxy_metrics(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "evidence", "quality-metrics.md")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("""# Quality Metrics
| 度量 | 命令 | 频率 | 结果 | 证据路径 | 豁免理由 |
|------|------|------|------|----------|----------|
| lint | `python3 -m py_compile scripts/verify.py` | 每次 | exit=0 | evidence/lint.txt | — |
| 复杂度 | `wc -l scripts/verify.py` | 每次 | 5000 | evidence/wc.txt | — |
| 重复率 | `rg -n "def check_" scripts/verify.py` | 每次 | 2 | evidence/rg.txt | — |
| 公共 API 文档 | `rg -n quality-metrics WORKFLOW.md` | 每次 | hit | evidence/rg2.txt | — |
| 依赖/安全 | `python3 -V` | 每次 | 3.9 | evidence/ver.txt | — |
""")

        def _te_non_numeric_pass(d):
            tr = os.path.join(d, "openspec/changes", CC_CHANGE, "evidence", "test-results.md")
            with open(tr, "w", encoding="utf-8") as fh:
                fh.write("""# Test Results
## 汇总
| 字段 | 值 |
|------|----|
| 命令 | `python3 scripts/verify.py selftest` |
| 时间 | 2026-11-22T12:00Z |
| 通过 | 见 selftest 全绿行 |
| 失败 | 0 |
| 跳过 | 0 |
## 明细
| 测试 ID | 结果 | 类型 | 证据 |
|---------|------|------|------|
| T-X | pass | test | selftest |
""")

        def _te_claim_contradiction(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "test-strategy.md")
            with open(p, encoding="utf-8") as fh:
                text = fh.read()
            text = text.replace("| 性能（参考实现 100k） | 是 | 已执行 |",
                                "| 性能（参考实现 100k） | 是 | planned | owner=x；触发=y |")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(text)

        def _te_static_as_passing(d):
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "evidence", "coverage-matrix.md")
            with open(p, encoding="utf-8") as fh:
                lines = fh.readlines()
            out = []
            for ln in lines:
                if ln.startswith("| REQ-FILTER |") and "T-FILTER-01" in ln:
                    ln = ln.replace("| planned |", "| passing |").replace("（示例）", "`python3 scripts/verify.py selftest` → ")
                out.append(ln)
            with open(p, "w", encoding="utf-8") as fh:
                fh.writelines(out)
            tr = os.path.join(d, "openspec/changes", CC_CHANGE, "evidence", "test-results.md")
            with open(tr, "w", encoding="utf-8") as fh:
                fh.write("""# Test Results
## 汇总
| 字段 | 值 |
|------|----|
| 命令 | `rg -n section templates/test-strategy.md` |
| 时间 | 2026-11-22T12:00Z |
| 通过 | 1 |
| 失败 | 0 |
| 跳过 | 0 |
## 明细
| 测试 ID | 结果 | 类型 | 证据 |
|---------|------|------|------|
| T-FILTER-01 | pass | static-check | `rg -n section templates/test-strategy.md` |
""")

        for label, expect, mut in (
                ("passing 无匹配 test-results → test-evidence strict FAIL",
                 "test-evidence", _te_passing_no_result),
                ("G3 下 P0 全 planned → test-evidence strict FAIL",
                 "test-evidence", _te_all_planned_g3),
                ("缺 lint 度量行 → quality-metrics strict FAIL",
                 "quality-metrics", _qm_missing_lint),
                ("passing 占位证据 → coverage FAIL",
                 "coverage", _cov_passing_placeholder),
                ("代理指标 wc/rg/python3 -V → quality-metrics strict FAIL",
                 "quality-metrics", _qm_proxy_metrics),
                ("汇总通过非数字 → test-evidence strict FAIL",
                 "test-evidence", _te_non_numeric_pass),
                ("static-check 冒充 passing 测试 → test-evidence strict FAIL",
                 "test-evidence", _te_static_as_passing),
                ("声明「是 + planned」→ test-evidence strict FAIL",
                 "test-evidence", _te_claim_contradiction),
        ):
            _cc_case(label, expect, mut, strict=True)

        # soft: test-evidence gap should PASS+ADVISORY
        te_soft = os.path.join(tmp, "cc-te-soft")
        build_fixture(src_root, te_soft, cfg)
        _seed_cc_change(te_soft, src_root)
        _te_passing_no_result(te_soft)
        set_change_filter(CC_CHANGE)
        set_strict(False)
        te_rep = Report()
        check_test_evidence(te_soft, cfg, te_rep)
        set_change_filter(None)
        te_fail = [r for r in te_rep.rows if r[0] == "test-evidence" and r[1] == FAIL]
        te_adv = any("ADVISORY:" in ln for _, _, lines in te_rep.rows for ln in lines)
        if te_fail or not te_adv:
            ok = False
            print("❌ selftest test-evidence 非 strict 应 PASS+ADVISORY")
            te_rep.print()
        else:
            print("✅ selftest test-evidence 非 strict：PASS + ADVISORY 行")

        # --- presence 负样本（断言预期检查 FAIL；N/A 双 PASS 另测）---
        def _pres_del_selection(d):
            os.remove(os.path.join(d, "openspec/changes", CC_CHANGE, "selection-matrix.md"))

        def _pres_del_coverage(d):
            y = os.path.join(d, "openspec/changes", CC_CHANGE, ".openspec.yaml")
            _edit(y, "status: designed", "status: in-progress")
            p = os.path.join(d, "openspec/changes", CC_CHANGE, "evidence",
                             "coverage-matrix.md")
            if os.path.isfile(p):
                os.remove(p)
            p2 = os.path.join(d, "openspec/changes", CC_CHANGE, "coverage-matrix.md")
            if os.path.isfile(p2):
                os.remove(p2)

        def _pres_missing_status(d):
            y = os.path.join(d, "openspec/changes", CC_CHANGE, ".openspec.yaml")
            with open(y, encoding="utf-8") as fh:
                lines = [ln for ln in fh if not ln.lower().startswith("status:")]
            with open(y, "w", encoding="utf-8") as fh:
                fh.writelines(lines)

        for label, mut in (
                ("presence designed 缺 selection → FAIL", _pres_del_selection),
                ("presence in-progress 缺 coverage → FAIL", _pres_del_coverage),
                ("presence status 缺失 → FAIL", _pres_missing_status),
        ):
            _cc_case(label, "presence", mut)

        # N/A：文件在 → presence PASS；selection 见 N/A → PASS
        na_dir = os.path.join(tmp, "cc-presence-na")
        build_fixture(src_root, na_dir, cfg)
        _seed_cc_change(na_dir, src_root)
        with open(os.path.join(na_dir, "openspec/changes", CC_CHANGE,
                               "selection-matrix.md"), "w", encoding="utf-8") as fh:
            fh.write("> N/A: 纯文档变更\n")
        set_change_filter(CC_CHANGE)
        na_rep = Report()
        check_presence(na_dir, cfg, na_rep)
        check_selection(na_dir, cfg, na_rep)
        set_change_filter(None)
        na_ok = all(s == PASS for c, s, _ in na_rep.rows if c in ("presence", "selection"))
        if na_ok and len([c for c, _, _ in na_rep.rows if c in ("presence", "selection")]) == 2:
            print("✅ selftest 抓住：presence+selection N/A 双 PASS")
        else:
            ok = False
            print("❌ selftest 漏检：presence+selection N/A 双 PASS")
            na_rep.print()

        # N/A：coverage 显式理由 → presence + coverage 双 PASS
        cov_na_dir = os.path.join(tmp, "cc-coverage-na")
        build_fixture(src_root, cov_na_dir, cfg)
        _seed_cc_change(cov_na_dir, src_root)
        with open(os.path.join(cov_na_dir, "openspec/changes", CC_CHANGE,
                               "evidence", "coverage-matrix.md"),
                  "w", encoding="utf-8") as fh:
            fh.write("> N/A: 纯文档变更\n")
        set_change_filter(CC_CHANGE)
        cov_na_rep = Report()
        check_presence(cov_na_dir, cfg, cov_na_rep)
        check_coverage(cov_na_dir, cfg, cov_na_rep)
        set_change_filter(None)
        cov_na_ok = all(
            s == PASS for c, s, _ in cov_na_rep.rows if c in ("presence", "coverage"))
        if (cov_na_ok
                and len([c for c, _, _ in cov_na_rep.rows
                         if c in ("presence", "coverage")]) == 2):
            print("✅ selftest 抓住：presence+coverage N/A 双 PASS")
        else:
            ok = False
            print("❌ selftest 漏检：presence+coverage N/A 双 PASS")
            cov_na_rep.print()

        # 空 N/A 理由 → selection / coverage FAIL
        def _empty_na_selection(d):
            with open(os.path.join(d, "openspec/changes", CC_CHANGE,
                                   "selection-matrix.md"),
                      "w", encoding="utf-8") as fh:
                fh.write("> N/A:\n")

        def _empty_na_coverage(d):
            with open(os.path.join(d, "openspec/changes", CC_CHANGE,
                                   "evidence", "coverage-matrix.md"),
                      "w", encoding="utf-8") as fh:
                fh.write("> N/A:\n")

        _cc_case("selection 空 N/A 理由 → FAIL", "selection", _empty_na_selection)
        _cc_case("coverage 空 N/A 理由 → FAIL", "coverage", _empty_na_coverage)

    finally:
        set_change_filter(None)
        os.environ.pop("OPENSPEC_RUNTIME_COPIES", None)
        shutil.rmtree(tmp, ignore_errors=True)
    return ok


def _edit(path: str, old: str, new: str, count: int = -1):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    text = text.replace(old, new, count)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def emit_json(report, change_filter, scoped=False):
    """统一的 JSON 输出分支；返回码与文本汇总同一三元语义（0/1/2）。"""
    print(json.dumps(report.json_payload(change_filter, scoped=scoped),
                     ensure_ascii=False, indent=2))
    return report.exit_code(scoped=scoped)


def cmd_bootstrap(root):
    """为新 clone 生成**派生画像**（不伪造内容：全部由本仓源码现算）。

    为什么需要它：`.openspec/*.json` 与 `.codegraph/lifecycle.json` 含绝对路径/大库，
    被 .gitignore 排除 ⇒ clone 后不存在 ⇒ project-discovery / architecture-consistency /
    index-freshness 只能 SKIP。本命令把三个 SKIP 变成可执行的一步，且生成物可被
    同一套检查复算。
    不装外部工具：codegraph CLI 不在 PATH 时如实报「未生成」并给出安装命令，不静默造时间戳。
    """
    sys.path.insert(0, os.path.join(root, "scripts"))
    results = []
    try:
        from wf import architecture_profiler as AP
        from wf import project_discovery as PD

        try:
            PD.write_profile(root, root)
            results.append(("project-profile", "OK", ".openspec/project-profile.json"))
        except Exception as exc:  # noqa: BLE001
            results.append(("project-profile", "FAIL", f"{type(exc).__name__}: {exc}"))
        try:
            AP.write_profile(root, root)
            results.append(("architecture-profile", "OK", ".openspec/architecture-profile.json"))
        except Exception as exc:  # noqa: BLE001
            results.append(("architecture-profile", "FAIL", f"{type(exc).__name__}: {exc}"))
    except ImportError as exc:
        results.append(("wf", "FAIL", f"无法导入 scripts/wf：{exc}"))
    try:
        from wf import codegraph_lifecycle as CG

        probe = CG.probe(root)
        if not probe.get("exe"):
            results.append(("codegraph", "SKIP",
                            "codegraph 不在 PATH；先 bash scripts/ensure-codegraph.sh"
                            "（不自动装：安装器有全局 npm 写入副作用；"
                            "装好后 index-freshness 才可判，未装则如实 SKIP 不假通过）"))
        else:
            r = CG.ensure(root, root, granted_by="verify.py bootstrap")
            results.append(("codegraph", r.get("status") or "UNKNOWN",
                            r.get("reason") or ".codegraph/lifecycle.json"))
    except Exception as exc:  # noqa: BLE001
        results.append(("codegraph", "FAIL", f"{type(exc).__name__}: {exc}"))

    bad = skipped = 0
    for name, status, detail in results:
        icon = {"OK": "✅", "PASS": "✅"}.get(status, "⏭" if status == "SKIP" else "❌")
        print(f"{icon} {name}: {status} — {detail}")
        if status == "FAIL":
            bad += 1
        elif status == "SKIP":
            skipped += 1
    done = len(results) - bad - skipped
    if bad:
        print(f"bootstrap: {done}/{len(results)} 生成，{bad} 项失败 ⇒ exit 1（不要把未生成当作通过）",
              file=sys.stderr)
        return 1
    if skipped:
        # 与 verify 的 0/1/2 语义一致：2 = 无 FAIL 但存在未评估；不静默返回 0 冒充全部完成
        print(f"bootstrap: {done}/{len(results)} 生成，{skipped} 项未生成 ⇒ exit 2")
        print("下一步：补齐未生成项后重跑（codegraph 见上一行命令），再 python3 scripts/verify.py all")
        return 2
    print(f"bootstrap: {len(results)}/{len(results)} 生成 ⇒ exit 0")
    print("下一步：python3 scripts/verify.py all（派生指纹已可复算）")
    print("注：scope / requirement-ledger / reuse-first / decision-consistency 记为 N/A = 该能力未启用；"
          "SKIP 只表示「未生成」（跑 bootstrap 可消除）")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="openspec-workflow 可复跑校验器")
    ap.add_argument("check", choices=SUBCOMMANDS)
    ap.add_argument("--root", default=None, help="仓库根（默认 = 本脚本的上一级目录）")
    ap.add_argument("--change", default=None,
                    help="只扫描该活动 change 目录（未传=全扫；未知名⇒FAIL）")
    ap.add_argument("--json", action="store_true",
                    help="只输出机器可读 JSON 摘要（仅报告型子命令；selftest/record-skills 忽略）")
    ap.add_argument("--strict", action="store_true",
                    help="ADVISORY_CHECKS 有缺口时升为 FAIL（默认仅 ADVISORY: 行 + PASS）")
    args = ap.parse_args(argv)

    root = os.path.abspath(args.root or os.path.join(os.path.dirname(__file__), ".."))
    cfg = load_cfg(root)
    set_strict(args.strict)

    try:
        if args.check == "record-skills":
            record_skills(root, cfg)
            return 0

        if args.check == "bootstrap":
            return cmd_bootstrap(root)

        if args.check == "selftest":
            print(f"量具自证（root={root}）")
            return 0 if selftest(root, cfg) else 1

        if args.check == "archive":
            if not args.change:
                print("archive 需要 --change <归档目录名>", file=sys.stderr)
                return 2
            report = Report()
            check_archive(root, cfg, report, args.change)
            if args.json:
                return emit_json(report, args.change, scoped=True)
            report.print()
            return report.print_summary(scoped=True)

        report = Report()
        dispatch = {name: fn for name, fn in ALL_CHECKS}

        # --change 过滤：未知名立刻 FAIL；已知名则收窄 change_dirs
        if args.change:
            target = os.path.join(root, "openspec", "changes", args.change)
            if (args.change == "archive" or args.change.startswith(".")
                    or not os.path.isdir(target)):
                report.add("change-filter", FAIL,
                           [f"未知活动 change：{args.change!r}（openspec/changes/ 下无此目录）"])
                if args.json:
                    return emit_json(report, args.change, scoped=True)
                report.print()
                return report.print_summary(scoped=True)
            set_change_filter(args.change)

        try:
            if args.check == "all":
                run_all(root, cfg, report)
            else:
                dispatch[args.check](root, cfg, report)
        finally:
            set_change_filter(None)

        scoped = args.check != "all"
        if args.json:
            return emit_json(report, args.change, scoped=scoped)
        report.print()
        return report.print_summary(scoped=scoped)
    finally:
        set_strict(False)


if __name__ == "__main__":
    sys.exit(main())
