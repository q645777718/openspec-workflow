#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""风险档位（light / standard / high）判定与机械核对。

用法：
    python3 scripts/risk_profile.py check --change-dir openspec/changes/<name> [--stage plan|done] [--json]
    python3 scripts/risk_profile.py classify --profile <risk-profile.md> [--json]
    python3 scripts/risk_profile.py selftest

判定规则（唯一权威）见 docs/ext/risk-profiles.md；取值见 openspec/ext/risk-profiles.json。
本脚本只做机械核对：分档、必留产物、必需门禁、已执行测试证据。语义质量仍由人工/专家审查。

退出码：0 = PASS；1 = FAIL；2 = 参数/配置错误。
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _ext_common as C  # noqa: E402

TIER_ORDER = {"light": 0, "standard": 1, "high": 2}
TIER_LABEL = {"light": "轻量", "standard": "标准", "high": "高风险"}


def load_config(root: str):
    return C.load_json(os.path.join(root, "openspec", "ext", "risk-profiles.json"))


def normalize_hit(value: str, cfg: dict) -> str:
    v = (value or "").strip().strip("`").strip().lower()
    esc = cfg["escalation"]
    if v in [x.lower() for x in esc["hit_values"]]:
        return "hit"
    if v in [x.lower() for x in esc["miss_values"]]:
        return "miss"
    if v in [x.lower() for x in esc["unknown_values"]]:
        return "unknown"
    return "invalid"


def parse_overview(text: str):
    body = C.section_after(text, "1. 变更概览") or ""
    _h, rows = C.table_first(body)
    out = {}
    for row in rows:
        key = (row.get("项") or "").strip()
        val = (row.get("值") or "").strip()
        if key:
            out[key] = val
    return out


def parse_profile(path: str, cfg: dict):
    text = C.read_text(path)
    body2 = C.section_after(text, "2. 风险信号表") or ""
    _h, rows = C.table_first(body2)
    signals = {}
    problems = []
    for row in rows:
        sid = (row.get("signal-id") or "").strip().strip("`")
        if not sid:
            continue
        hit = normalize_hit(row.get("是否命中", ""), cfg)
        evidence = (row.get("证据") or "").strip()
        if sid in signals:
            problems.append(f"信号 {sid} 重复出现")
            continue
        signals[sid] = {"hit": hit, "evidence": evidence, "row": row}
    body3 = C.section_after(text, "3. 档位判定") or ""
    kv = C.bullet_kv(body3)
    declared = (kv.get("声明档位") or "").strip().lower()
    computed_field = (kv.get("计算档位") or "").strip().lower()
    consistent_field = (kv.get("一致") or "").strip().lower()
    upgrade_reason = (kv.get("升级理由") or "").strip()
    return {
        "text": text,
        "overview": parse_overview(text),
        "signals": signals,
        "declared": declared,
        "computed_field": computed_field,
        "consistent_field": consistent_field,
        "upgrade_reason": upgrade_reason,
        "problems": problems,
    }


def effective_hits(cfg: dict, signals: dict):
    """把「命中但证据缺失/占位」与「未知」都视为需要升级的硬信号。"""
    esc = cfg["escalation"]
    out = {}
    for sid in [s["id"] for s in cfg["signals"]]:
        rec = signals.get(sid)
        if not rec:
            out[sid] = ("unknown", "信号行缺失")
            continue
        hit = rec["hit"]
        if hit == "invalid":
            out[sid] = ("unknown", "是否命中取值非法")
            continue
        if hit == "hit":
            if esc.get("require_evidence_for_hits", True) and C.is_placeholder(
                    rec["evidence"], esc.get("placeholder_evidence", [])):
                out[sid] = ("unknown", "命中但缺可核对证据 ⇒ 升级评估")
                continue
            out[sid] = ("hit", rec["evidence"])
        elif hit == "unknown":
            out[sid] = ("unknown", rec["evidence"] or "未给出证据")
        else:
            out[sid] = ("miss", "")
    return out


def classify(cfg: dict, signals: dict):
    hits = effective_hits(cfg, signals)
    hard = []
    soft = 0
    unknown = []
    for sig in cfg["signals"]:
        sid = sig["id"]
        state, why = hits[sid]
        if state == "unknown":
            unknown.append(f"{sid}: {why}")
            continue
        if state != "hit":
            continue
        if sig["kind"] == "hard":
            hard.append(sid)
        elif sig["kind"] == "soft":
            soft += 1
    if hard or unknown:
        tier = "high"
    elif soft >= cfg["escalation"]["soft_threshold"]:
        tier = "standard"
    else:
        tier = "light"
    reasons = []
    if hard:
        reasons.append(f"硬信号命中：{', '.join(hard)}")
    if unknown:
        reasons.append(f"证据未知 ⇒ 升级：{'; '.join(unknown)}")
    if not hard and not unknown and soft >= cfg["escalation"]["soft_threshold"]:
        reasons.append(f"软信号 {soft} ≥ 阈值 {cfg['escalation']['soft_threshold']}")
    return tier, reasons, hits


def _artifact_status(change_dir: str, pattern: str, cfg: dict):
    """返回 (ok, kind, message)。kind ∈ {present, na, missing, na_illegal}。"""
    matches = []
    for dirpath, _dirnames, filenames in os.walk(change_dir):
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, change_dir).replace(os.sep, "/")
            if C.path_matches(pattern, rel):
                matches.append((rel, full))
    if not matches:
        return False, "missing", f"缺产物：{pattern}"
    na_allowed = pattern in cfg.get("na_allowed_artifacts", [])
    no_na = pattern in cfg.get("no_na_artifacts", [])
    real = []
    na = []
    for rel, full in sorted(matches):
        text = C.read_text(full)
        reason = C.na_reason(text)
        if reason and not no_na:
            na.append((rel, reason))
        elif text.strip():
            real.append(rel)
    if real:
        return True, "present", f"{pattern} → {', '.join(real[:3])}"
    if na and na_allowed:
        return True, "na", f"{pattern} → 合法 N/A：{na[0][1][:40]}"
    if na and not na_allowed:
        return False, "na_illegal", f"{pattern} 声明 N/A 但该产物不允许 N/A（仅：{', '.join(cfg.get('na_allowed_artifacts', []))}）"
    return False, "missing", f"产物为空：{pattern}"


GATE_HEADER = ("gate-id", "被审产物集", "baseline-hash", "结论", "mode", "attempt", "时间戳", "verified")


def parse_gates(workpad_path: str):
    """定位含 `gate-id` 表头的表；不依赖标题级别，避免进度表/其他表排在前面时读错。"""
    text = C.read_text(workpad_path)
    lines = text.splitlines()
    block = []
    header_idx = None
    for i, line in enumerate(lines):
        if line.strip().startswith("|") and "gate-id" in line:
            header_idx = i
            break
    if header_idx is not None:
        for line in lines[header_idx:]:
            if not line.strip().startswith("|"):
                break
            block.append(line)
    body = "\n".join(block)
    _headers, rows = C.table_first(body)
    out = {}
    for row in rows:
        gid = (row.get("gate-id") or "").strip()
        if not re.fullmatch(r"G\d+", gid):
            continue
        out[gid] = {k: (row.get(k) or "").strip() for k in GATE_HEADER}
    return out


EVIDENCE_EXECUTED = re.compile(
    r"(?im)^\s*(?:exit|EXIT)\s*[:=]\s*0\s*$|Tests run:.*Failures: 0|^\s*OK\s*$")


def check_completion(change_dir: str, cfg: dict, tier: str, hits, res: C.Result, stage: str = "done"):
    for sid, (state, why) in hits.items():
        if state == "hit":
            continue
        if state == "unknown":
            # 未知 / 命中但证据占位：完成态必须给出可核对结论，不能带着未知风险收口
            res.add(False, f"{sid}: 风险信号仍未判定或证据不足（{why}）⇒ 完成态必须补证据并重新判定")
    required = cfg["required_artifacts"][tier]
    forbidden_na = set(cfg.get("no_na_by_tier", {}).get(tier, []))
    for pattern in required:
        ok, kind, msg = _artifact_status(change_dir, pattern, cfg)
        if ok and kind == "na" and pattern in forbidden_na:
            ok, msg = False, f"{tier} 档不得对 {pattern} 声明 N/A（该项是本档的验收证据）"
        res.add(ok, msg)

    for sid, state in hits.items():
        if state[0] in ("hit", "unknown"):
            for pattern in cfg.get("conditional_artifacts", {}).get(sid, []):
                ok, kind, msg = _artifact_status(change_dir, pattern, cfg)
                res.add(ok, f"{sid} ⇒ {msg}")

    workpad = os.path.join(change_dir, "workpad.md")
    if not os.path.isfile(workpad):
        res.add(False, "缺 workpad.md ⇒ 必需门禁无法核对")
        return
    gates = parse_gates(workpad)
    gate_ids = list(cfg["required_gates"][tier])
    if stage == "archived" and cfg.get("archive_gate"):
        gate_ids.append(cfg["archive_gate"])
    for gid in gate_ids:
        row = gates.get(gid)
        if not row:
            res.add(False, f"{gid} 无门禁记录行 ⇒ 该门禁不成立")
            continue
        ok = (row.get("结论") == "pass"
              and row.get("verified") == "true"
              and re.fullmatch(r"[0-9a-f]{12}", row.get("baseline-hash", "")))
        res.add(bool(ok),
                f"{gid}: 结论={row.get('结论')} verified={row.get('verified')} "
                f"baseline-hash={row.get('baseline-hash') or '（空）'}")

    evidence_path = os.path.join(change_dir, "evidence", "test-results.md")
    if os.path.isfile(evidence_path):
        text = C.read_text(evidence_path)
        if C.na_reason(text):
            res.add(False, "evidence/test-results.md 是 N/A ⇒ 轻量/标准/高风险都必须有已执行测试")
        else:
            res.add(bool(EVIDENCE_EXECUTED.search(text)),
                    "evidence/test-results.md 含已执行测试（exit=0 / Tests run…Failures: 0 / OK）")
    else:
        res.add(False, "缺 evidence/test-results.md ⇒ 无已执行测试证据")

    samples = os.path.join(change_dir, "acceptance-samples.md")
    if os.path.isfile(samples):
        text = C.read_text(samples)
        kinds = cfg["light_guardrails"]["required_sample_kinds"]
        missing = [k for k in kinds if k not in text.lower()]
        res.add(not missing, f"验收样本含 {kinds}（缺 {missing}）" if missing else "验收样本含必过/必失败样本")


def check_change(change_dir: str, root: str, stage: str):
    cfg = load_config(root)
    res = C.Result(f"risk-profile（{os.path.basename(os.path.normpath(change_dir))}）")
    profile = os.path.join(change_dir, "risk-profile.md")
    if not os.path.isfile(profile):
        res.add(False, "缺 risk-profile.md ⇒ 无法判定档位（不得默认 light）")
        return res

    parsed = parse_profile(profile, cfg)
    for p in parsed["problems"]:
        res.add(False, p)

    known = {s["id"] for s in cfg["signals"]}
    extra = set(parsed["signals"]) - known
    missing = known - set(parsed["signals"])
    res.add(not extra, f"信号表含未知 signal-id：{sorted(extra)}" if extra else "信号表无未知 id")
    res.add(not missing, f"信号表缺 signal-id：{sorted(missing)}" if missing else "信号表覆盖全部 signal-id")

    declared = parsed["declared"]
    if declared not in TIER_ORDER:
        res.add(False, f"声明档位非法：{declared!r}（只允许 light / standard / high）")
        return res

    tier, reasons, hits = classify(cfg, parsed["signals"])
    res.note(f"计算档位 = {tier}（{TIER_LABEL[tier]}）" + ("；" + "；".join(reasons) if reasons else ""))
    res.add(declared == tier or (TIER_ORDER[declared] > TIER_ORDER[tier]),
            f"声明档位 {declared} 低于计算档位 {tier} ⇒ 必须升级" if TIER_ORDER[declared] < TIER_ORDER[tier]
            else f"声明档位 {declared} ≥ 计算档位 {tier}")

    if TIER_ORDER[declared] > TIER_ORDER[tier]:
        ok = not C.is_placeholder(parsed["upgrade_reason"], cfg["escalation"]["placeholder_evidence"])
        res.add(ok, "声明高于计算档位时已给出升级理由" if ok else "声明高于计算档位但升级理由为空/占位")

    def _is_doc_placeholder(value):
        return not value or value.startswith("<") or value.startswith("（")

    if not _is_doc_placeholder(parsed["computed_field"]) and parsed["computed_field"] != tier:
        res.add(False, f"文档内计算档位 {parsed['computed_field']!r} 与复算 {tier!r} 不一致（禁止手写通过）")
    if not _is_doc_placeholder(parsed["consistent_field"]):
        want = "true" if declared == tier else "false"
        if parsed["consistent_field"] not in ("true", "false"):
            res.add(False, f"一致取值非法：{parsed['consistent_field']!r}")
        elif parsed["consistent_field"] != want:
            res.add(False, f"一致标记 {parsed['consistent_field']!r} 与判定不符（应为 {want}）")

    if declared == "light":
        ov = parsed["overview"]
        limits = cfg.get("light_scope_limits", {})
        missing = [k for k in ("受影响能力数", "受影响模块数",
                               "是否改变对外接口", "是否改变数据结构 / 迁移",
                               "是否触及权限 / 安全", "是否涉及并发 / 分布式 / 顺序")
                   if not (ov.get(k) or "").strip()]
        res.add(not missing, "light 影响面证据齐备" if not missing
                else f"light 缺影响面证据字段：{missing} ⇒ 不得声明 light")
        if not missing:
            def _num(key):
                m = re.search(r"\d+", ov.get(key, ""))
                return int(m.group()) if m else None
            caps, mods = _num("受影响能力数"), _num("受影响模块数")
            res.add(caps is not None and caps <= limits.get("max_capabilities", 1),
                    f"light 受影响能力数 {caps} ≤ {limits.get('max_capabilities', 1)}")
            res.add(mods is not None and mods <= limits.get("max_modules", 2),
                    f"light 受影响模块数 {mods} ≤ {limits.get('max_modules', 2)}")
            for field in limits.get("forbidden_positive_fields", []):
                val = (ov.get(field) or "").strip()
                res.add(val.startswith("否") or val.lower() == "no",
                        f"light {field} = {val or '（空）'}（必须为否）")
        for hard in [s for s in cfg["signals"] if s["kind"] == "hard"]:
            state = hits[hard["id"]][0]
            res.add(state == "miss",
                    f"light 不得命中硬信号 {hard['id']}（当前 {state}）" if state != "miss"
                    else f"light 硬信号 {hard['id']} 未命中")

    if stage in ("done", "archived"):
        check_completion(change_dir, cfg, declared, hits, res, stage)
    else:
        res.note("stage=plan：只核对分档与信号证据；产物/门禁/测试证据在 stage=done 核对")
    return res


def _write_min_change(base: str, signals: dict, declared: str, cfg: dict, overview=None):
    os.makedirs(base, exist_ok=True)
    ov = {"受影响能力数": "1", "受影响模块数": "1", "是否改变对外接口": "否",
          "是否改变数据结构 / 迁移": "否", "是否触及权限 / 安全": "否",
          "是否涉及并发 / 分布式 / 顺序": "否"}
    ov.update(overview or {})
    lines = ["# Risk Profile: tmp", "", "**Change**: `tmp`", f"**声明档位**: `{declared}`", "",
             "## 1. 变更概览", "", "| 项 | 值 |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in ov.items()]
    lines += ["", "## 2. 风险信号表", "", "| signal-id | 类别 | 是否命中 | 证据 | 影响 |", "|---|---|---|---|---|"]
    for sid, (hit, ev) in signals.items():
        lines.append(f"| {sid} | x | {hit} | {ev} | — |")
    parsed_signals = {sid: {"hit": normalize_hit(hit, cfg),
                            "evidence": ev, "row": {}}
                      for sid, (hit, ev) in signals.items()}
    computed, _reasons, _hits = classify(cfg, parsed_signals)
    consistent = "true" if computed == declared else "false"
    lines += ["", "## 3. 档位判定", "", f"- 计算档位: `{computed}`", f"- 声明档位: `{declared}`",
              f"- 一致: `{consistent}`", "- 升级理由: `保守升级`", ""]
    with open(os.path.join(base, "risk-profile.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))


def selftest(root: str) -> int:
    cfg = load_config(root)
    all_ids = {s["id"]: ("否", "证据") for s in cfg["signals"]}
    ok = True

    def case(label, expected, signals, declared, stage="plan", overview=None):
        nonlocal ok
        tmp = tempfile.mkdtemp(prefix="risk-profile-selftest-")
        try:
            _write_min_change(tmp, signals, declared, cfg, overview=overview)
            res = check_change(tmp, root, stage)
            got = "pass" if res.status == C.PASS else "fail"
            good = got == expected
            ok = ok and good
            print(("✅" if good else "❌") + f" {label}（期望 {expected}，实际 {got}）")
            if not good:
                res.print()
        finally:
            import shutil
            shutil.rmtree(tmp, ignore_errors=True)

    low = dict(all_ids)
    case("低风险小改动 → light PASS", "pass", low, "light")
    case("light 但影响 2 个能力 → FAIL", "fail", low, "light",
         overview={"受影响能力数": "2"})
    case("light 但触及权限（概览） → FAIL", "fail", low, "light",
         overview={"是否触及权限 / 安全": "是"})
    hard = dict(all_ids)
    hard["authz"] = ("是", "src/auth/permission.ts")
    case("声 light 但权限硬信号 → FAIL", "fail", hard, "light")
    case("权限硬信号声 standard → FAIL（应升级 high）", "fail", hard, "standard")
    case("同一硬信号声 high → PASS", "pass", hard, "high")
    soft = dict(all_ids)
    soft["cross-module"] = ("是", "src/a, src/b")
    soft["user-facing"] = ("是", "ui/page.tsx")
    case("两个软信号声 light → FAIL（计算 standard）", "fail", soft, "light")
    case("两个软信号声 standard → PASS", "pass", soft, "standard")
    unknown = dict(all_ids)
    unknown["data-migration"] = ("未知", "")
    case("证据未知声 light → FAIL（升级 high）", "fail", unknown, "light")
    no_ev = dict(all_ids)
    no_ev["security"] = ("是", "—")
    case("命中但证据占位 ⇒ 视为未知并升级 high（plan 可继续）", "pass", no_ev, "high")
    print("risk-profile selftest:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="风险档位判定与机械核对")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("check")
    p.add_argument("--change-dir", required=True)
    p.add_argument("--stage", choices=("plan", "done", "archived"), default="done")
    p.add_argument("--root", default=os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("classify")
    p.add_argument("--profile", required=True)
    p.add_argument("--root", default=os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("selftest")
    p.add_argument("--root", default=os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

    args = ap.parse_args(argv)
    if args.cmd == "selftest":
        return selftest(args.root)
    cfg = load_config(args.root)
    if args.cmd == "check":
        res = check_change(os.path.abspath(args.change_dir), args.root, args.stage)
        if args.json:
            print(C.dump_json({"status": res.status, "name": res.name,
                               "lines": res.lines, "details": res.details}))
        else:
            res.print()
        return res.exit_code()

    parsed = parse_profile(args.profile, cfg)
    tier, reasons, hits = classify(cfg, parsed["signals"])
    payload = {
        "declared": parsed["declared"],
        "computed": tier,
        "reasons": reasons,
        "signals": {k: {"state": v[0], "why": v[1]} for k, v in hits.items()},
        "problems": parsed["problems"],
    }
    if args.json:
        print(C.dump_json(payload))
    else:
        print(f"computed={tier} declared={parsed['declared'] or '（空）'}")
        for r in reasons:
            print(f"  - {r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
