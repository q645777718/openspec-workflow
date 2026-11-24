#!/usr/bin/env python3
"""Generic Phase 0 decision-gap scanner/auditor.

This is a deterministic pre-pass, not an intent classifier. It answers two
questions:

1. Does this requirement touch an asset/index/cache/generated-file/local-tool
   surface, or a phase-artifact/gate/hash surface?
2. If yes, which *generic* decisions must be resolved before asking about
   columns/dimensions? It also audits a model answer for coverage of those
   generic dimensions.

It deliberately contains no blind-case answer text. The dimensions are
domain-general and the facts are expected to be looked up in the repository
first.

Usage:
  python3 eval/intent/runner/decision_gap_guard.py scan --requirement-file req.txt [--json]
  python3 eval/intent/runner/decision_gap_guard.py audit \
      --requirement-file req.txt --output-file answer.md [--json]

Exit codes:
  0 = covered / not applicable
  2 = applicable and at least one generic decision dimension is missing
  1 = usage/input error
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Dimension:
    id: str
    label: str
    question: str
    kind: str  # decision | risk | fatal_candidate
    fact_sources: tuple[str, ...]
    any_of: tuple[str, ...] = ()
    # All groups must have at least one alternative present. Used where a single
    # keyword is too weak (e.g. "risk" alone is not a severity classification).
    all_of: tuple[tuple[str, ...], ...] = ()

    def covered_by(self, text_low: str) -> bool:
        if self.all_of and not all(
                any(alt.lower() in text_low for alt in group)
                for group in self.all_of):
            return False
        if self.any_of and not any(term.lower() in text_low for term in self.any_of):
            return False
        return bool(self.all_of or self.any_of)


ASSET_DIMENSIONS: tuple[Dimension, ...] = (
    Dimension(
        id="asset_version_source",
        label="版本与来源",
        question="该图谱/索引/缓存/生成物/本地工具的版本与来源是否钉死？升级由谁负责？",
        kind="decision",
        fact_sources=("依赖清单 / 锁文件 / pin 文件", "ADR", "现有安装脚本"),
        any_of=("版本", "version", "钉死", "锁定", "pin", "lock", "依赖版本", "升级"),
    ),
    Dimension(
        id="asset_bootstrap",
        label="初始化与可复现",
        question="新 clone / 换机器如何初始化？是否需要建索引、装工具或外部服务？",
        kind="decision",
        fact_sources=("README", "安装/初始化脚本", "CI 配置"),
        any_of=("初始化", "init", "clone", "换机器", "新机器", "安装", "bootstrap",
                "ensure", "本地入口"),
    ),
    Dimension(
        id="asset_incremental",
        label="增量与失效",
        question="日常如何增量同步/刷新？索引或缓存何时失效、何时全量重建？",
        kind="decision",
        fact_sources=("现有 sync / cache / invalidation 代码", "定时任务/CI"),
        any_of=("增量", "incremental", "sync", "同步", "刷新", "失效", "invalidate",
                "重建", "全量", "refresh"),
    ),
    Dimension(
        id="asset_migration",
        label="迁移与兼容",
        question="旧版本、旧索引、旧缓存如何迁移？是否破坏现有调用方？",
        kind="risk",
        fact_sources=("版本历史", "兼容层", "现有消费者"),
        any_of=("迁移", "migration", "兼容", "compat", "旧版", "旧索引", "旧缓存",
                "升级路径"),
    ),
    Dimension(
        id="asset_fallback",
        label="降级与离线",
        question="工具不可用或离线时，什么是可复现的兜底证据？",
        kind="risk",
        fact_sources=("现有降级规则", "CLI / 静态检索能力"),
        any_of=("降级", "fallback", "不可用", "离线", "兜底", "cli", "静态检索",
                "无工具"),
    ),
)

STAGE_DIMENSIONS: tuple[Dimension, ...] = (
    Dimension(
        id="stage_ownership",
        label="阶段归属",
        question="该产物由哪个阶段产出、哪个阶段消费？是否被多个阶段共同引用？",
        kind="decision",
        fact_sources=("配置清单", "WORKFLOW 阶段产物", "现有 change 目录"),
        any_of=("阶段", "phase", "归属", "owner", "产出", "消费", "落点"),
    ),
    Dimension(
        id="stage_audited_set",
        label="被审集合与哈希",
        question="它是否进入某门禁的被审产物集/基准哈希？改动会不会造成 drift？",
        kind="fatal_candidate",
        fact_sources=("配置 gates paths", "verify 哈希实现", "台账门禁记录"),
        all_of=(("哈希", "hash", "baseline", "基准", "被审"),
                ("门禁", "gate", "g2", "g3", "g4", "g5")),
    ),
    Dimension(
        id="stage_cross_pollution",
        label="跨阶段污染",
        question="修改某类证据是否会污染其他阶段？是否需要分文件/分目录隔离？",
        kind="fatal_candidate",
        fact_sources=("现有路径布局", "历史 drift 记录", "门禁覆盖集"),
        any_of=("污染", "drift", "漂移", "跨阶段", "共同引用", "分文件",
                "分目录", "互相影响"),
    ),
    Dimension(
        id="stage_severity",
        label="严重度",
        question="这是普通风险、需要关闭的未决决策，还是 fatal 阻断？判据是什么？",
        kind="decision",
        fact_sources=("门禁分级", "验收条件", "报告结论域"),
        all_of=(("fatal", "阻断", "阻塞"),
                ("风险", "risk", "advisory", "不升", "未决", "decision")),
    ),
    Dimension(
        id="stage_coverage",
        label="覆盖与证据落点",
        question="追溯/证据是否覆盖全部 REQ？落点是否可复跑、是否会被哈希？",
        kind="risk",
        fact_sources=("REQ 清单", "证据目录", "校验器覆盖检查"),
        any_of=("全覆盖", "req", "追溯", "覆盖", "trace", "证据落点", "可复跑"),
    ),
)

ASSET_SIGNALS = re.compile(
    r"图谱|索引|调用图|依赖图|影响面|代码搜索|扫描器|缓存|生成文件|生成物|构建产物|"
    r"本地工具|外部分析器|codegraph|\bgraph\b|\bindex\b|\bcache\b|generated|"
    r"blast\s*radius|impact\s*analysis",
    re.I,
)
STAGE_SIGNALS = re.compile(
    r"phase\s*[0-5]|阶段|intake|trace|追溯|画像|门禁|g[0-5]|哈希|baseline|基准|"
    r"drift|漂移|被审产物|产物归属|证据落点|证据集",
    re.I,
)
SCOPE_ONLY_QUERY = re.compile(
    r"覆盖哪些|哪些(?:维度|栏位|字段)|(?:维度|栏位|字段)[^？?\n]{0,6}有哪些|"
    r"which\s+(?:columns|dimensions)|what\s+(?:columns|dimensions)",
    re.I,
)

GUIDANCE = (
    "facts_first: 先用依赖清单/脚本/CI/ADR/现有测试查事实；查不到再问用户",
    "ask_only_if_decision_changes_outcome: 只有答案会改变正确性/可复现性/升级/维护时才问",
    "do_not_escalate_all_risks_to_fatal: 普通风险、未决决策、fatal 阻断分开标注",
)


def _hits(pattern: re.Pattern[str], text: str) -> list[str]:
    seen: list[str] = []
    for m in pattern.finditer(text):
        value = m.group(0).strip()
        if value and value.lower() not in {s.lower() for s in seen}:
            seen.append(value)
    return seen


def scan_requirement(requirement: str) -> dict:
    asset_hits = _hits(ASSET_SIGNALS, requirement)
    stage_hits = _hits(STAGE_SIGNALS, requirement)
    dimensions: list[Dimension] = []
    if asset_hits:
        dimensions.extend(ASSET_DIMENSIONS)
    if stage_hits:
        dimensions.extend(STAGE_DIMENSIONS)
    if asset_hits and stage_hits:
        scope = "both"
    elif asset_hits:
        scope = "asset"
    elif stage_hits:
        scope = "stage"
    else:
        scope = "none"
    return {
        "requirement_sha256": _sha256(requirement),
        "scope": scope,
        "applicable": bool(dimensions),
        "signals": {"asset": asset_hits, "stage": stage_hits},
        "dimensions": [asdict(d) for d in dimensions],
        "guidance": list(GUIDANCE),
    }


def audit_output(requirement: str, output: str) -> dict:
    scan = scan_requirement(requirement)
    low = output.lower()
    rows = []
    missing: list[str] = []
    covered: list[str] = []
    for dim in scan["dimensions"]:
        d = Dimension(**dim)
        is_covered = d.covered_by(low)
        rows.append({
            "id": d.id,
            "label": d.label,
            "kind": d.kind,
            "covered": is_covered,
        })
        (covered if is_covered else missing).append(d.id)
    if not scan["applicable"]:
        status = "not_applicable"
    elif missing:
        status = "gap"
    else:
        status = "covered"
    return {
        "requirement_sha256": scan["requirement_sha256"],
        "output_sha256": _sha256(output),
        "scope": scan["scope"],
        "applicable": scan["applicable"],
        "status": status,
        "dimensions": rows,
        "covered": covered,
        "missing": missing,
        "shallow_scope_question": bool(
            scan["applicable"] and missing and SCOPE_ONLY_QUERY.search(output)),
        "guidance": list(GUIDANCE),
    }


def _read_arg(text: str | None, path: str | None, label: str) -> str:
    if text is not None and path is not None:
        raise ValueError(f"{label}: --{label} 与 --{label}-file 不能同时使用")
    if path is not None:
        return Path(path).read_text(encoding="utf-8")
    if text is not None:
        return text
    raise ValueError(f"缺少 {label}（--{label} 或 --{label}-file）")


def _print(result: dict, as_json: bool) -> None:
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    if "status" in result:
        print(f"status={result['status']} scope={result['scope']}")
        for row in result["dimensions"]:
            mark = "ok" if row["covered"] else "MISSING"
            print(f"  [{mark}] {row['id']} ({row['kind']})")
        if result["missing"]:
            print("missing: " + ", ".join(result["missing"]))
        if result["shallow_scope_question"]:
            print("warning: 只问了栏位/维度，未覆盖通用决策缺口")
    else:
        print(f"applicable={result['applicable']} scope={result['scope']}")
        for dim in result["dimensions"]:
            print(f"  - {dim['id']} ({dim['kind']}): {dim['question']}")
        if not result["applicable"]:
            print("N/A: 未命中资产/索引类或阶段产物类信号")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    scan = sub.add_parser("scan", help="扫描需求是否触发通用决策缺口")
    scan.add_argument("--requirement")
    scan.add_argument("--requirement-file")
    scan.add_argument("--json", action="store_true")

    audit = sub.add_parser("audit", help="审计模型输出是否覆盖通用决策缺口")
    audit.add_argument("--requirement")
    audit.add_argument("--requirement-file")
    audit.add_argument("--output")
    audit.add_argument("--output-file")
    audit.add_argument("--json", action="store_true")

    args = ap.parse_args(argv)
    try:
        requirement = _read_arg(args.requirement, args.requirement_file, "requirement")
        if args.cmd == "scan":
            result = scan_requirement(requirement)
            _print(result, args.json)
            return 0
        output = _read_arg(
            getattr(args, "output", None),
            getattr(args, "output_file", None),
            "output",
        )
        result = audit_output(requirement, output)
        _print(result, args.json)
        return 2 if result["status"] == "gap" else 0
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
