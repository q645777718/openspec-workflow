#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""阶段化规则包：组装、完整性校验与上下文负担量化。

用法：
    python3 scripts/rules_pack.py verify [--json]
    python3 scripts/rules_pack.py compose --phase 3 [--out /tmp/pack3.md]
    python3 scripts/rules_pack.py measure [--json] [--out docs/testing/rule-pack-burden.json]

纪律（唯一权威）见 docs/ext/rule-packs.md：
- 核心包常驻；阶段包按需加载；同一节不得在多个包重复定义；
- 核心不变量必须全部落在核心包；
- 体积下降不得以删门禁为代价（每阶段包必须含本阶段门禁与出口）；
- 语义性的「禁读」边界不做机判，报告中必须显式标注为人工核对项。

退出码：0 = PASS；1 = FAIL；2 = 参数/配置错误。
"""

from __future__ import annotations

import argparse
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _ext_common as C  # noqa: E402


def load_config(root: str):
    return C.load_json(os.path.join(root, "openspec", "ext", "rule-packs.json"))


def anchor_key(anchor: dict):
    return f"{anchor['file']}::{anchor['heading']}"


def resolve_anchor(root: str, anchor: dict):
    path = os.path.join(root, anchor["file"])
    if not os.path.isfile(path):
        return None, f"源文件不存在：{anchor['file']}"
    text = C.read_text(path)
    body, err = C.extract_section(text, anchor["heading"])
    if err:
        return None, f"{anchor['file']}: {err}"
    # 计算行范围，用于重复/包含检测
    start = None
    end = None
    lines = text.split("\n")
    hs = C.headings(text)
    for i, lvl, title in hs:
        if title == anchor["heading"] or title.startswith(anchor["heading"]):
            start = i
            level = lvl
            for j, lvl2, _t in hs:
                if j > i and lvl2 <= level:
                    end = j
                    break
            if end is None:
                end = len(lines)
            break
    return {"body": body, "start": start, "end": end, "source": anchor["file"]}, None


def _pack_layers(cfg: dict, phase: str, profile: str):
    """Resolve core + phase layers for profile full|slim.

    full (default): existing core + phases[phase] — keeps legacy callers compatible.
    slim: profiles.slim overlay when present; otherwise a reduced subset of full.
    """
    profile = (profile or "full").strip().lower()
    if profile not in {"full", "slim"}:
        return None, None, f"未知 profile：{profile!r}（只允许 full|slim）"
    if phase not in cfg["phases"]:
        return None, None, f"未知 phase：{phase}"
    if profile == "full" or "profiles" not in cfg or "slim" not in cfg.get("profiles", {}):
        return cfg["core"], cfg["phases"][phase], None
    slim = cfg["profiles"]["slim"]
    core = slim.get("core") or cfg["core"]
    pack = (slim.get("phases") or {}).get(phase) or cfg["phases"][phase]
    return core, pack, None


_PHASE_DEFAULT_ACTION = {
    "0": "interview", "1": "design", "2": "qc",
    "3": "implement", "4": "review", "5": "archive",
}


def default_action(phase: str) -> str:
    return _PHASE_DEFAULT_ACTION.get(str(phase), f"phase-{phase}")


def compose_pack(root: str, cfg: dict, phase: str, profile: str = "full",
                 action: str | None = None):
    parts = []
    provenance = []
    core, pack, err = _pack_layers(cfg, phase, profile)
    if err:
        return None, err
    profile = (profile or "full").strip().lower()
    action = (action or default_action(phase)).strip().lower()
    for anchor in core["anchors"]:
        got, err = resolve_anchor(root, anchor)
        if err:
            return None, err
        provenance.append(f"{anchor['file']}#{anchor['heading']} → core/{profile}")
        parts.append(f"<!-- source: {anchor['file']} :: {anchor['heading']} (core/{profile}) -->\n{got['body']}")
    for rel in core.get("files", []):
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            return None, f"核心包文件不存在：{rel}"
        provenance.append(f"{rel} → core/{profile}")
        parts.append(f"<!-- source: {rel} (core/{profile}) -->\n{C.read_text(path)}")
    for anchor in pack.get("anchors", []):
        got, err = resolve_anchor(root, anchor)
        if err:
            return None, err
        provenance.append(f"{anchor['file']}#{anchor['heading']} → phase {phase}/{profile}")
        parts.append(
            f"<!-- source: {anchor['file']} :: {anchor['heading']} "
            f"(phase {phase}/{profile}) -->\n{got['body']}")
    for rel in pack.get("files", []):
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            return None, f"Phase {phase} 包文件不存在：{rel}"
        provenance.append(f"{rel} → phase {phase}/{profile}")
        parts.append(f"<!-- source: {rel} (phase {phase}/{profile}) -->\n{C.read_text(path)}")
    # Action overlay: optional anchors/files + inject slot declaration.
    actions = pack.get("actions") or {}
    action_cfg = actions.get(action) or {}
    for anchor in action_cfg.get("anchors", []):
        got, err = resolve_anchor(root, anchor)
        if err:
            return None, err
        provenance.append(
            f"{anchor['file']}#{anchor['heading']} → action {action}/{profile}")
        parts.append(
            f"<!-- source: {anchor['file']} :: {anchor['heading']} "
            f"(action {action}/{profile}) -->\n{got['body']}")
    for rel in action_cfg.get("files", []):
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            return None, f"Action {action} 包文件不存在：{rel}"
        provenance.append(f"{rel} → action {action}/{profile}")
        parts.append(f"<!-- source: {rel} (action {action}/{profile}) -->\n{C.read_text(path)}")
    inject = action_cfg.get("inject") or []
    if inject:
        slot_lines = "\n".join(f"- `{k}`" for k in inject)
        parts.append(
            f"## Action inject slots（action={action}）\n\n"
            "执行方必须从当前票/证据填入下列键；不得用空壳冒充已注入。\n\n"
            f"{slot_lines}\n")
        provenance.append(f"inject:{','.join(inject)} → action {action}")
    header = (
        f"# Resolved rule pack — phase {phase}（{pack.get('label', cfg['phases'][phase].get('label', ''))}）"
        f" profile={profile} action={action}\n\n"
        "> 本文件由 scripts/rules_pack.py 从权威规则集组装；不要手改。\n"
        "> 权威源：AGENTS.md / WORKFLOW.md / docs/glossary.md；派生规则见 docs/ext/rule-packs.md。\n"
        f"> profile={profile} action={action}"
        "（slim 与 full 共用同一套权限与门禁规则，仅裁剪上下文锚点）。\n\n"
        "## 来源清单\n\n" + "\n".join(f"- {p}" for p in provenance) + "\n\n---\n\n"
    )
    return header + "\n\n".join(parts), None


def measure_text(text: str):
    lines = text.count("\n") + (1 if text and not text.endswith("\n") else 0)
    chars = len(text)
    cjk = len(re.findall(r"[\u3400-\u4dbf\u4e00-\u9fff]", text))
    method = "approx:cjk+ascii/4"
    tokens = None
    try:  # 优先真实 tokenizer（仅当环境已安装；非硬依赖）
        import tiktoken  # type: ignore
        enc = tiktoken.get_encoding("cl100k_base")
        tokens = len(enc.encode(text))
        method = "tiktoken:cl100k_base"
    except Exception:
        non_cjk = chars - cjk
        tokens = cjk + math.ceil(non_cjk / 4)
    return {"lines": lines, "chars": chars, "cjk_chars": cjk, "tokens": tokens, "method": method}


def full_baseline_measure(root: str, cfg: dict):
    texts = []
    files = []
    for rel in cfg["full_baseline"]:
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            return None, f"基线文件不存在：{rel}"
        texts.append(C.read_text(path))
        files.append(rel)
    text = "\n\n".join(texts)
    out = measure_text(text)
    out["files"] = files
    return out, None


def gate_ids(root: str):
    path = os.path.join(root, "openspec", "config.yaml")
    if not os.path.isfile(path):
        return set()
    text = C.read_text(path)
    return set(re.findall(r"^\s{2}(G[A-Z0-9]+):\s*$", text, re.M))


def skills(root: str):
    base = os.path.join(root, ".opencode", "skills")
    if not os.path.isdir(base):
        return set()
    return {d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d))}


def verify(root: str):
    cfg = load_config(root)
    res = C.Result("rules-packs")
    details = {"phases": {}, "duplicates": [], "core_invariants": []}

    # 1) 核心包可解析
    core_ok = True
    core_ranges = []
    for anchor in cfg["core"]["anchors"]:
        got, err = resolve_anchor(root, anchor)
        if err:
            res.add(False, f"核心包：{err}")
            core_ok = False
        else:
            core_ranges.append((anchor["file"], got["start"], got["end"], anchor_key(anchor)))
    for rel in cfg["core"]["files"]:
        res.add(os.path.isfile(os.path.join(root, rel)), f"核心包文件存在：{rel}")
    details["core_invariants"] = [anchor_key(a) for a in cfg["core"]["anchors"]]

    # 2) 每阶段：可解析、含本阶段出口、技能/专家存在、门禁存在
    gates = gate_ids(root)
    skill_set = skills(root)
    phase_alias = {"0": "Phase 0", "1": "Phase 1", "2": "Phase 2",
                   "3": "Phase 3", "4": "Phase 4", "5": "Phase 5"}
    all_ranges = list(core_ranges)
    for phase, pack in sorted(cfg["phases"].items()):
        details["phases"][phase] = {"anchors": [], "tokens": None}
        expected_phase_anchor = phase_alias[phase]
        has_own = any(a["file"] == "WORKFLOW.md" and a["heading"].startswith(expected_phase_anchor)
                      for a in pack["anchors"])
        res.add(has_own, f"Phase {phase} 包含本阶段执行节（{expected_phase_anchor}）")
        if not has_own:
            continue
        for anchor in pack["anchors"]:
            got, err = resolve_anchor(root, anchor)
            if err:
                res.add(False, f"Phase {phase}：{err}")
                continue
            all_ranges.append((anchor["file"], got["start"], got["end"], anchor_key(anchor)))
            details["phases"][phase]["anchors"].append(anchor_key(anchor))
        for rel in pack.get("files", []):
            res.add(os.path.isfile(os.path.join(root, rel)), f"Phase {phase} 文件存在：{rel}")
        if pack.get("gate"):
            res.add(pack["gate"] in gates, f"Phase {phase} 门禁 {pack['gate']} 在配置清单中存在")
        expert = pack.get("expert")
        if expert:
            res.add(os.path.isfile(os.path.join(root, ".opencode", "agents", f"{expert}.md")),
                    f"Phase {phase} 专家存在：{expert}")
        pack_skills = pack.get("skills", [])
        if pack_skills:
            missing = sorted(set(pack_skills) - skill_set)
            res.add(not missing, f"Phase {phase} 技能存在：缺 {missing}" if missing else
                    f"Phase {phase} 技能存在（{len(pack_skills)} 个）")
        elif not pack.get("skills_na_reason"):
            res.add(False, f"Phase {phase} 无技能且未声明 N/A 理由")
        else:
            res.note(f"Phase {phase} 技能 N/A：{pack['skills_na_reason']}")

    # 3) 重复定义（同文件行范围相交）
    seen = {}
    for i in range(len(all_ranges)):
        file, start, end, key = all_ranges[i]
        for j in range(i + 1, len(all_ranges)):
            other_file, other_start, other_end, other_key = all_ranges[j]
            # 同一节被重复收录（key 相同）也必须报：按索引比较，不做元组去重
            if file == other_file and start < other_end and other_start < end:
                pair = tuple(sorted((key, other_key)))
                if pair not in seen:
                    seen[pair] = True
                    details["duplicates"].append(list(pair))
    res.add(not details["duplicates"],
            f"无重复定义节；发现 {len(details['duplicates'])} 对相交节" if details["duplicates"]
            else "无重复定义节（同一节只在一个包中出现）")

    # 4) 每个阶段包体积必须小于全量基线（且核心不变量仍在）
    full, err = full_baseline_measure(root, cfg)
    if err:
        res.add(False, err)
    else:
        details["full"] = full
        for phase in sorted(cfg["phases"]):
            text, err = compose_pack(root, cfg, phase)
            if err:
                res.add(False, f"Phase {phase} 组装失败：{err}")
                continue
            m = measure_text(text)
            details["phases"][phase]["tokens"] = m["tokens"]
            details["phases"][phase]["lines"] = m["lines"]
            res.add(m["tokens"] < full["tokens"],
                    f"Phase {phase} 包 {m['tokens']} tokens < 全量 {full['tokens']} tokens"
                    if m["tokens"] < full["tokens"]
                    else f"Phase {phase} 包未减少上下文（{m['tokens']} ≥ {full['tokens']}）")
    # 5) slim profile anchors must also resolve (catches P4 Review vs Code Review drift)
    slim = (cfg.get("profiles") or {}).get("slim") or {}
    for phase, pack in sorted((slim.get("phases") or {}).items()):
        for anchor in pack.get("anchors", []):
            got, err = resolve_anchor(root, anchor)
            res.add(err is None,
                    f"slim Phase {phase} 锚点可解析：{anchor.get('heading')}"
                    if err is None else f"slim Phase {phase}：{err}")
        for action_name, action_cfg in sorted((pack.get("actions") or {}).items()):
            for anchor in action_cfg.get("anchors", []):
                got, err = resolve_anchor(root, anchor)
                res.add(err is None,
                        f"slim Phase {phase} action={action_name} 锚点可解析"
                        if err is None else
                        f"slim Phase {phase} action={action_name}：{err}")

    res.note("语义边界（禁读 / 中间推理隔离）不做机判：由 Phase 2/4 独立审查与 context-manifest 人工核对。")
    return res, details


def cmd_verify(root, as_json):
    res, details = verify(root)
    if as_json:
        print(C.dump_json({"status": res.status, "lines": res.lines, "details": details}))
    else:
        res.print()
    return res.exit_code()


def cmd_measure(root, as_json, out, profile="full"):
    cfg = load_config(root)
    full, err = full_baseline_measure(root, cfg)
    if err:
        print(f"FAIL: {err}", file=sys.stderr)
        return 1
    payload = {"profile": profile, "full": full, "phases": {}}
    for phase in sorted(cfg["phases"]):
        text, err = compose_pack(root, cfg, phase, profile=profile)
        if err:
            print(f"FAIL: {err}", file=sys.stderr)
            return 1
        payload["phases"][phase] = measure_text(text)
        payload["phases"][phase]["reduction_pct"] = round(
            (1 - payload["phases"][phase]["tokens"] / full["tokens"]) * 100, 1)
    payload["method"] = full["method"]
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(C.dump_json(payload) + "\n")
    if as_json:
        print(C.dump_json(payload))
    else:
        print(f"measure method={payload['method']} profile={profile}")
        print(f"full: {full['files']} lines={full['lines']} chars={full['chars']} tokens={full['tokens']}")
        for phase, m in payload["phases"].items():
            print(f"phase {phase}: lines={m['lines']} chars={m['chars']} "
                  f"tokens={m['tokens']} ↓{m['reduction_pct']}%")
    return 0


def cmd_compose(root, phase, out, profile="full"):
    cfg = load_config(root)
    text, err = compose_pack(root, cfg, phase, profile=profile)
    if err:
        print(f"FAIL: {err}", file=sys.stderr)
        return 1
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"written: {out} ({measure_text(text)['tokens']} tokens)")
    else:
        print(text)
    return 0


def main(argv=None):
    root_default = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    ap = argparse.ArgumentParser(description="阶段化规则包组装与完整性校验")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("verify")
    p.add_argument("--root", default=root_default)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("measure")
    p.add_argument("--root", default=root_default)
    p.add_argument("--json", action="store_true")
    p.add_argument("--out", default="")
    p.add_argument("--profile", choices=["full", "slim"], default="full",
                   help="full = 旧基线；slim = /sdd 日常档（实际注入给 agent 的那份）")
    p = sub.add_parser("compose")
    p.add_argument("--phase", required=True, choices=["0", "1", "2", "3", "4", "5"])
    p.add_argument("--root", default=root_default)
    p.add_argument("--out", default="")
    p.add_argument("--profile", choices=["full", "slim"], default="full")
    args = ap.parse_args(argv)
    if args.cmd == "verify":
        return cmd_verify(args.root, args.json)
    if args.cmd == "measure":
        return cmd_measure(args.root, args.json, args.out, args.profile)
    return cmd_compose(args.root, args.phase, args.out, args.profile)


if __name__ == "__main__":
    sys.exit(main())
