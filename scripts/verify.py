#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
openspec-workflow 可复跑校验器

把此前靠人工临场命令（且证据落在 /tmp）的 5 类判据，变成仓库内可复跑的一条命令。
纪律出处：AGENTS.md「可复跑优先」；缺口来源：归档 review-report.md 的遗留 L-12。

用法：
    python3 scripts/verify.py all            # 跑全部检查；任一 FAIL → 退出码 1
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
    python3 scripts/verify.py dispatch       # Command 式派发：台账下一跳 Command 形状 + row-id ∈ 配置清单派发表
    python3 scripts/verify.py scope          # 范围闭包：源条目清单 vs 范围表（双向差集）/ 叶子粒度 / 交付落点 / 推迟升级 / 原理上限登记
    python3 scripts/verify.py record-skills  # 记录技能库基线（有意同步上游后重录）
    python3 scripts/verify.py selftest       # 量具自证：好样本必须过、坏样本必须被抓

可选参数：
    --root PATH   指定仓库根（默认 = 本脚本上一级目录）

运行时副本路径可从环境变量 OPENSPEC_RUNTIME_COPIES 覆盖（路径分隔符分隔）。
副本不存在时报 SKIP 而非 FAIL —— 模板被他人克隆时那些路径本就不存在。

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
    """规范化：去 BOM / 行尾归一 / 去行尾空白 / 末尾空行压成一个 LF。"""
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    text = raw.decode("utf-8")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [ln.rstrip(" \t") for ln in text.split("\n")]
    text = "\n".join(lines).rstrip("\n")
    return text + "\n" if text else ""


def file_hash(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(norm_text(fh.read()).encode("utf-8")).hexdigest()


def aggregate(rel_paths, root: str) -> str:
    """聚合哈希前 12 位。路径用「仓库相对路径」（既定约定），字典序。"""
    parts = []
    for rel in sorted(rel_paths):
        parts.append(rel + "\n" + file_hash(os.path.join(root, rel)) + "\n")
    return hashlib.sha256("".join(parts).encode("utf-8")).hexdigest()[:12]


# ---------------------------------------------------------------------------
# 报告
# ---------------------------------------------------------------------------

PASS, FAIL, SKIP = "PASS", "FAIL", "SKIP"


class Report:
    def __init__(self):
        self.rows = []          # (check, status, lines)

    def add(self, check, status, lines=None):
        self.rows.append((check, status, lines or []))

    def failed(self):
        return [r for r in self.rows if r[1] == FAIL]

    def print(self, verbose=True):
        for check, status, lines in self.rows:
            mark = {"PASS": "  ✅", "FAIL": "  ❌", "SKIP": "  ⏭️ "}[status]
            print(f"{mark} {check}: {status}")
            if verbose and (status == FAIL or lines):
                for ln in lines:
                    print(f"       {ln}")


# ---------------------------------------------------------------------------
# 配置
# ---------------------------------------------------------------------------


def load_cfg(root: str):
    with open(os.path.join(root, "scripts", "invariants.json"), encoding="utf-8") as fh:
        return json.load(fh)


def runtime_copies(cfg):
    env = os.environ.get("OPENSPEC_RUNTIME_COPIES")
    if env:
        return [p for p in env.split(os.pathsep) if p]
    return list(cfg.get("runtime_copies", []))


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
    changes_root = os.path.join(root, "openspec", "changes")
    if os.path.isdir(changes_root):
        for name in sorted(os.listdir(changes_root)):
            if name == "archive" or name.startswith("."):
                continue
            change_dir = os.path.join(changes_root, name)
            if not os.path.isdir(change_dir):
                continue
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

    changes_root = os.path.join(root, "openspec", "changes")
    checked_any = False
    if os.path.isdir(changes_root):
        for name in sorted(os.listdir(changes_root)):
            if name == "archive" or name.startswith("."):
                continue
            change_dir = os.path.join(changes_root, name)
            if not os.path.isdir(change_dir):
                continue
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
    report.add("closed-loop", FAIL if problems else PASS, lines)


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

    changes_root = os.path.join(root, "openspec", "changes")
    checked_any = False
    if os.path.isdir(changes_root):
        for name in sorted(os.listdir(changes_root)):
            if name == "archive" or name.startswith("."):
                continue
            change_dir = os.path.join(changes_root, name)
            if not os.path.isdir(change_dir):
                continue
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
                    lines.append(f"{name} {tid} refactor={kind}: OK")

    if not checked_any:
        lines.append("无已完成实现票的活动 change（仅技能/规则层核对）")

    lines += problems
    report.add("refactor-log", FAIL if problems else PASS, lines)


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
    report.add("human-brief", FAIL if problems else PASS, lines)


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
R_HEAD = re.compile(r"^### R(\d+)", re.M)
ROW_RE = re.compile(r"^(\|\s*V\S+.*\|)\s*$", re.M)


def spec_files(root):
    """共享规约 + 各 change 的 delta 规约（不含归档 —— 归档是只读历史）。"""
    out = []
    for base in ("openspec/specs", "openspec/changes"):
        top = os.path.join(root, base)
        if not os.path.isdir(top):
            continue
        for dirpath, dirnames, filenames in os.walk(top):
            if "archive" in dirpath.split(os.sep):
                continue
            for name in filenames:
                if name == "spec.md":
                    out.append(os.path.join(dirpath, name))
    return sorted(out)


def check_specs(root, cfg, report):
    files = spec_files(root)
    if not files:
        report.add("specs", SKIP, ["未找到任何 spec（openspec/specs/ 与 openspec/changes/*/specs/）"])
        return
    problems, checked = [], 0
    for path in files:
        rel = os.path.relpath(path, root)
        checked += 1
        with open(path, encoding="utf-8") as fh:
            text = fh.read()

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
    """取 `**name**：value` 形态的字段值；值为反引号包裹时取反引号内首个记号（剥离同行附加说明）。"""
    pat = r"\*\*\s*`?" + re.escape(name) + r"`?\s*\*\*\s*[：:]\s*(.+)"
    m = re.search(pat, text)
    if not m:
        return None
    raw = m.group(1).strip()
    bt = re.match(r"`([^`]+)`", raw)
    return (bt.group(1) if bt else raw).strip()


def change_dirs(root):
    """活动 change 目录（不含归档 —— 归档是只读历史，不纳入核对）。"""
    base = os.path.join(root, "openspec", "changes")
    if not os.path.isdir(base):
        return []
    return [os.path.join(base, n) for n in sorted(os.listdir(base))
            if os.path.isdir(os.path.join(base, n)) and n != "archive"]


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


def _contract_landing_files(root, name):
    """解析契约『落地文件集』，使 G3/G4 从不可复算变为可复算。"""
    contract = os.path.join(root, "openspec", "changes", name, "execution-contract.md")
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


def gate_files(gate_paths, gate_id, name, root):
    """按该门禁声明的 glob 展开出被审产物集文件集合；G3/G4 未声明时解析契约落地文件集。"""
    pats = gate_paths.get(gate_id)
    if not pats:
        if gate_id in ("G3", "G4"):
            return _contract_landing_files(root, name)
        return None
    hits = []
    for pat in pats:
        hits.extend(glob.glob(os.path.join(root, pat.replace("{name}", name)), recursive=True))
    rels = sorted(os.path.relpath(h, root) for h in hits if os.path.isfile(h))
    return rels or None


def check_workpad(root, cfg, report):
    """台账核对：字段齐备 / 哈希复算（drift）/ mode 与结论一致 / attempt 语义 / 时间戳单调不减。"""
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
    """报告形状核对：头部字段齐备 / 结论取值域 / return 时返工模式必填 / 被审产物集非空。"""
    problems, notes, checked = [], [], 0
    found = []
    for d in change_dirs(root):
        for fname in REPORT_ENUMS:
            p = os.path.join(d, fname)
            if os.path.isfile(p):
                found.append(p)
    if not found:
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
    props = all_proposals(root)
    # 跨 change 的"范围外"计数（R1d 的输入）
    oos_count = {}
    for p in props:
        with open(p, encoding="utf-8") as fh:
            rows = _mapping_rows(fh.read())
        for r in (rows or []):
            if STATE_OOS in r["body"]:
                oos_count[r["id"]] = oos_count.get(r["id"], 0) + 1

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
        report.add("scope", SKIP, ["无声明外部范围权威的活动变更 ⇒ 本条不适用"])
        return
    lines = [f"核对 {audited} 份提案的闭包（跨 {len(props)} 份提案统计推迟次数）"] + notes + problems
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
                if not (re.search(r"^##\s+(Status|状态)\s*$", atext, re.M)
                        or re.search(r"^[-*]\s*(\*\*)?(Status|状态)(\*\*)?\s*[:：]", atext, re.M)):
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


SUBCOMMANDS = ["all", "revision", "copies", "skills", "experts", "delivery-chain",
               "skill-count", "closed-loop", "refactor-log", "human-brief", "constituent-depth",
               "business-landing", "pinned-skills",
               "specs", "workpad", "reports", "scope", "architecture", "guard",
               "metrics", "commands", "dispatch", "test-quality", "acceptance-coverage",
               "completion",
               "record-skills", "selftest"]

_CMD_ROW = re.compile(r"\|\s*`python3 scripts/verify\.py ([a-z][a-z-]*)`")

_DISPATCH_ROW = re.compile(
    r"^\s*-\s*\{id:\s*([^,\s]+)\s*,\s*event:\s*([^,\s]+)\s*,\s*expert:\s*([^,\s]+)\s*,"
    r"\s*priority:\s*(\d+)\s*,\s*kind:\s*([^,\s]+)\s*,\s*trigger:"
)
_CMD_TABLE_ROW = re.compile(
    r"^\|\s*([A-Za-z0-9_-]+)\s*\|\s*([A-Za-z0-9_-]+)\s*\|\s*([^|]+?)\s*\|\s*$"
)
_KINDS = {"support", "cross_phase_return"}


def load_dispatch_table(root):
    """解析配置清单 `dispatch_table` 固定形状行（仅标准库）。"""
    path = os.path.join(root, "openspec", "config.yaml")
    if not os.path.isfile(path):
        return None, ["缺少配置清单 openspec/config.yaml"]
    rows, errors, seen = [], [], set()
    in_table = False
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            if re.match(r"^dispatch_table:\s*$", line):
                in_table = True
                continue
            if in_table and re.match(r"^\S", line):
                break
            if not in_table:
                continue
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            m = _DISPATCH_ROW.match(line)
            if not m:
                errors.append(f"派发表行形状不符：{line.strip()[:120]}")
                continue
            rid, event, expert, prio, kind = m.group(1), m.group(2), m.group(3), int(m.group(4)), m.group(5)
            if rid in seen:
                errors.append(f"派发表行标识重复：{rid}")
            seen.add(rid)
            if kind not in _KINDS:
                errors.append(f"派发表 {rid} 的 kind={kind} 不在 {_KINDS}")
            rows.append({"id": rid, "event": event, "expert": expert, "priority": prio, "kind": kind})
    if in_table is False:
        return [], ["配置清单未声明 dispatch_table"]
    return rows, errors


def load_expert_slugs(root):
    """从规则文档专家清单表提取 slug（`slug` 列）。"""
    path = os.path.join(root, "AGENTS.md")
    if not os.path.isfile(path):
        return set()
    slugs = set()
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    for m in re.finditer(r"^\|\s*`([a-z0-9-]+)`\s*\|", text, re.M):
        slugs.add(m.group(1))
    return slugs


def parse_workpad_commands(pad_text):
    """解析台账「下一跳 Command」表；无段或无数据行 → 空列表。"""
    lines = pad_text.splitlines()
    start = None
    for i, ln in enumerate(lines):
        if re.match(r"^###\s+下一跳 Command\b", ln):
            start = i + 1
            break
    if start is None:
        return []
    cmds, header_seen = [], False
    for ln in lines[start:]:
        if ln.startswith("### ") or ln.startswith("## "):
            break
        if not ln.strip().startswith("|"):
            continue
        # 仅认表头单元格名，避免 event 字段值（如 fake_event）误触发
        if re.search(r"\|\s*row-id\s*\|", ln, re.I) and "---" not in ln:
            header_seen = True
            continue
        if re.match(r"^\|\s*-+", ln):
            continue
        if not header_seen:
            continue
        m = _CMD_TABLE_ROW.match(ln)
        if m:
            cmds.append({"row-id": m.group(1).strip(), "expert": m.group(2).strip(),
                         "event": m.group(3).strip()})
    return cmds


def check_dispatch(root, cfg, report):
    """Command 形状核对：配置清单派发表合法；台账若有下一跳 Command 则三字段齐全且 row-id∈表。

    不做「是否应当触发」的漏派语义机判。失败含 ERROR / WHY / FIX。
    """
    problems, lines = [], []

    def fail(err, why, fix):
        problems.append(f"ERROR: {err}\nWHY: {why}\nFIX: {fix}")

    table, terr = load_dispatch_table(root)
    if terr and table is None:
        for e in terr:
            fail(e, "派发表不可解析", "恢复 openspec/config.yaml 的 dispatch_table 段")
        report.add("dispatch", FAIL, lines + problems)
        return
    for e in terr:
        fail(e, "派发表行不合法", "按固定形状修正该行（id/event/expert/priority/kind/trigger）")
    ids = {r["id"] for r in (table or [])}
    lines.append(f"派发表行数 = {len(table or [])}")
    experts = load_expert_slugs(root)
    if not experts:
        fail("无法从规则文档解析专家 slug", "表外专家核对前提缺失", "检查 AGENTS.md 专家清单表")
    else:
        for r in table or []:
            if r["expert"] not in experts:
                fail(f"派发表 {r['id']} 的 expert={r['expert']} ∉ 专家清单",
                     "表外不得派；expert 必须是清单内 slug",
                     "改 expert 或先把角色写入专家清单")

    pads = [os.path.join(d, "workpad.md") for d in change_dirs(root)]
    pads = [p for p in pads if os.path.isfile(p)]
    cmd_total = 0
    for pad in pads:
        name = os.path.basename(os.path.dirname(pad))
        with open(pad, encoding="utf-8") as fh:
            cmds = parse_workpad_commands(fh.read())
        if not cmds:
            lines.append(f"{name}: 无「下一跳 Command」数据行 ⇒ 形状核对无对象")
            continue
        cmd_total += len(cmds)
        for c in cmds:
            rid, exp, ev = c["row-id"], c["expert"], c["event"]
            if not rid or not exp or not ev:
                fail(f"{name}: Command 缺字段 {c}",
                     "下一跳 Command 必填 row-id / expert / event",
                     "补全三字段后再派发")
                continue
            if rid not in ids:
                fail(f"{name}: row-id={rid} ∉ 派发表",
                     "表外不得派",
                     "改用配置清单中的 id，或先增补 dispatch_table 行")
            if experts and exp not in experts:
                fail(f"{name}: expert={exp} ∉ 专家清单",
                     "不得发明清单外专家",
                     "改用清单内 slug")
        lines.append(f"{name}: Command 行 {len(cmds)} 条已核对")

    lines.append(f"合计 Command 行 = {cmd_total}")
    report.add("dispatch", FAIL if problems else PASS, lines + problems)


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
    report.add("constituent-depth", FAIL if problems else PASS, lines)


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
    report.add("business-landing", FAIL if problems else PASS, lines)


# 检查 11：完整性对账（completion-verification R3/R5）
#
# 对每个**活动 change**（不含归档）按其 `status` 推出必需产物集；缺失成员若未被
# 台账 `### 申报（删除 / 改名）` 段覆盖 ⇒ FAIL（等价 drift）。
# 复用 change_dirs / 台账解析；不新增产物类、不做第二定义点。
# ---------------------------------------------------------------------------

COMPLETION_DECL_HEAD = "### 申报（删除 / 改名）"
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


MINIMAL_FILES = ["AGENTS.md", "WORKFLOW.md", "README.md", "CONTEXT.md"]
MINIMAL_DIRS = [".opencode/agents", ".opencode/skills", "scripts", "openspec", "templates"]


SELFTEST_CHANGE = "selftest-sample"


def seed_sample_change(fixture: str, cfg: dict):
    """在夹具内造一个**合成 change**，供台账/报告类夹具使用。

    为什么必须自带：夹具若指向某个**真实 change** 的文件，该 change 一旦**被归档**
    （目录移入 archive）其路径即失效 ⇒ 夹具抛异常、selftest 循环中断、**余下夹具静默不跑**。
    这是本脚本自测抓到的一个真实缺陷（失效是静默的：好样本仍过、已跑的夹具仍被抓住）。
    自带合成 change 后，夹具与任何真实 change 的存在性解耦。
    """
    root = os.path.join(fixture, "openspec", "changes", SELFTEST_CHANGE)
    os.makedirs(root, exist_ok=True)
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
                       "## 10. Walking Skeleton\n\n跨 seam 合成骨架。\n"),
                      ("tasks.md", "# 合成任务清单（selftest）\n"),
                      ("execution-contract.md",
                       "# 合成契约（selftest）\n\n"
                       "- **Title**: 合成\n"
                       "- **What it delivers**: 合成\n"
                       "- **Blocked by**: —\n"
                       "- **Status**: ready-for-agent\n"
                       "- **attempt**: 0\n"
                       "- **Acceptance criteria**:\n"
                       "  - [ ] 合成\n\n"
                       "## W0 — Walking Skeleton\n\n"
                       "- **DoD 层**: L3\n\n合成骨架。\n"),
                      (".openspec.yaml", "schema: spec-driven\nname: %s\nstatus: designed\n" % SELFTEST_CHANGE),
                      ("specs/selftest/spec.md", fixture_spec)):
        p = os.path.join(root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(body)
    # G0 行：哈希必须与复算一致，否则好样本自己就不通过
    files = gate_files(load_gate_paths(fixture), "G0", SELFTEST_CHANGE, fixture)
    h = aggregate(files, fixture) if files else "0" * 12
    pad = os.path.join(root, "workpad.md")
    with open(pad, "w", encoding="utf-8") as fh:
        fh.write("fixture:fixture@fixture\ntarget=nogit\nchange=%s\n\n"
                 "## 门禁记录\n\n"
                 "| gate-id | 被审产物集 | baseline-hash | 结论 | mode | attempt | 时间戳 | verified |\n"
                 "|---------|-----------|---------------|------|------|---------|--------|----------|\n"
                 "| G0 | 合成被审产物集 | %s | pass | %s | 1 | 2026-01-01T00:00+0800 | true |\n"
                 % (SELFTEST_CHANGE, h, NO_MODE))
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
    seed_sample_change(dst_root, cfg)


def run_all(root, cfg):
    report = Report()
    check_revision(root, cfg, report)
    check_copies(root, cfg, report)
    check_skills(root, cfg, report)
    check_experts(root, cfg, report)
    check_skill_count(root, cfg, report)
    check_specs(root, cfg, report)
    check_workpad(root, cfg, report)
    check_reports(root, cfg, report)
    check_scope(root, cfg, report)
    check_architecture(root, cfg, report)
    check_guard(root, cfg, report)
    check_metrics(root, cfg, report)
    check_commands(root, cfg, report)
    check_dispatch(root, cfg, report)
    check_test_quality(root, cfg, report)
    check_completion(root, cfg, report)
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
             lambda d, c: _edit(os.path.join(d, ".opencode/agents/engineering-frontend-developer.md"),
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
            ("台账写入表外 row-id 的下一跳 Command → dispatch 必须失败", "dispatch",
             lambda d, c: open(os.path.join(d, "openspec/changes", SELFTEST_CHANGE, "workpad.md"),
                               "a", encoding="utf-8").write(
                 "\n### 下一跳 Command\n\n"
                 "| row-id | expert | event |\n"
                 "|--------|--------|-------|\n"
                 "| NOT-IN-TABLE | agents-orchestrator | fake_event |\n")),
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
    finally:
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


def main(argv=None):
    ap = argparse.ArgumentParser(description="openspec-workflow 可复跑校验器")
    ap.add_argument("check", choices=SUBCOMMANDS)
    ap.add_argument("--root", default=None, help="仓库根（默认 = 本脚本的上一级目录）")
    args = ap.parse_args(argv)

    root = os.path.abspath(args.root or os.path.join(os.path.dirname(__file__), ".."))
    cfg = load_cfg(root)

    if args.check == "record-skills":
        record_skills(root, cfg)
        return 0

    if args.check == "selftest":
        print(f"量具自证（root={root}）")
        return 0 if selftest(root, cfg) else 1

    report = Report()
    dispatch = {
        "revision": check_revision,
        "copies": check_copies,
        "skills": check_skills,
        "experts": check_experts,
        "delivery-chain": check_delivery_chain,
        "skill-count": check_skill_count,
        "closed-loop": check_closed_loop,
        "refactor-log": check_refactor_log,
        "human-brief": check_human_brief,
        "constituent-depth": check_constituent_depth,
        "business-landing": check_business_landing,
        "pinned-skills": check_pinned_skills,
        "specs": check_specs,
        "workpad": check_workpad,
        "reports": check_reports,
        "scope": check_scope,
        "architecture": check_architecture,
        "guard": check_guard,
        "metrics": check_metrics,
        "commands": check_commands,
        "dispatch": check_dispatch,
        "test-quality": check_test_quality,
        "acceptance-coverage": check_acceptance_coverage,
        "completion": check_completion,
    }
    if args.check == "all":
        check_revision(root, cfg, report)
        check_copies(root, cfg, report)
        check_skills(root, cfg, report)
        check_experts(root, cfg, report)
        check_delivery_chain(root, cfg, report)
        check_skill_count(root, cfg, report)
        check_closed_loop(root, cfg, report)
        check_refactor_log(root, cfg, report)
        check_human_brief(root, cfg, report)
        check_constituent_depth(root, cfg, report)
        check_business_landing(root, cfg, report)
        check_pinned_skills(root, cfg, report)
        check_specs(root, cfg, report)
        check_workpad(root, cfg, report)
        check_reports(root, cfg, report)
        check_scope(root, cfg, report)
        check_commands(root, cfg, report)
        check_dispatch(root, cfg, report)
        check_test_quality(root, cfg, report)
        check_acceptance_coverage(root, cfg, report)
        check_completion(root, cfg, report)
    else:
        dispatch[args.check](root, cfg, report)

    report.print()
    fails = report.failed()
    print(f"\n{'❌' if fails else '✅'} {len(report.rows) - len(fails)}/{len(report.rows)} 通过"
          + (f"，失败：{[c for c, _, _ in fails]}" if fails else ""))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
