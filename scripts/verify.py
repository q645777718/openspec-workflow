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
    python3 scripts/verify.py experts        # 12 个专家边界段不变量
    python3 scripts/verify.py skill-count    # 允许清单法（技能计数漂移扫描）
    python3 scripts/verify.py record-skills  # 记录技能库基线（有意同步上游后重录）
    python3 scripts/verify.py selftest       # 量具自证：好样本必须过、坏样本必须被抓

可选参数：
    --root PATH   指定仓库根（默认 = 本脚本上一级目录）

运行时副本路径可从环境变量 OPENSPEC_RUNTIME_COPIES 覆盖（路径分隔符分隔）。
副本不存在时报 SKIP 而非 FAIL —— 模板被他人克隆时那些路径本就不存在。

依赖：Python 3 标准库，无需安装任何东西。
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile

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
# 检查 4：12 个专家边界段的不变量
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

MINIMAL_FILES = ["AGENTS.md", "WORKFLOW.md", "README.md"]
MINIMAL_DIRS = [".opencode/agents", ".opencode/skills", "scripts", "openspec"]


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


def run_all(root, cfg):
    report = Report()
    check_revision(root, cfg, report)
    check_copies(root, cfg, report)
    check_skills(root, cfg, report)
    check_experts(root, cfg, report)
    check_skill_count(root, cfg, report)
    check_specs(root, cfg, report)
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
    ap.add_argument("check", choices=["all", "revision", "copies", "skills", "experts",
                                      "skill-count", "specs", "record-skills", "selftest"])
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
        "skill-count": check_skill_count,
        "specs": check_specs,
    }
    if args.check == "all":
        check_revision(root, cfg, report)
        check_copies(root, cfg, report)
        check_skills(root, cfg, report)
        check_experts(root, cfg, report)
        check_skill_count(root, cfg, report)
        check_specs(root, cfg, report)
    else:
        dispatch[args.check](root, cfg, report)

    report.print()
    fails = report.failed()
    print(f"\n{'❌' if fails else '✅'} {len(report.rows) - len(fails)}/{len(report.rows)} 通过"
          + (f"，失败：{[c for c, _, _ in fails]}" if fails else ""))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
