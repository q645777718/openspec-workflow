#!/usr/bin/env python3
"""Generic Phase 0 decision-gap scanner/auditor.

This is a deterministic pre-pass, not an intent classifier. It answers two
questions:

1. Does this requirement touch an asset/index/cache/generated-file/local-tool
   surface, a phase-artifact/gate/hash surface, or an asynchronous/event/bulk-job
   state surface?
2. If yes, which *generic* decisions must be resolved before asking about
   columns/dimensions? It also audits a model answer for coverage of those
   generic dimensions and for unsupported N/A claims.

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

    def na_terms(self) -> tuple[str, ...]:
        # Match the dimension's own label/id only. Using any_of terms here would
        # let an N/A for one dimension falsely count as evidence for another.
        return (self.label, self.id, self.id.replace("_", " "),
                self.id.replace("_", "-"))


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

EVENT_DIMENSIONS: tuple[Dimension, ...] = (
    Dimension(
        id="event_idempotency",
        label="幂等与重复投递",
        question="幂等键是什么？同一事件重复投递时，业务副作用是否只发生一次？",
        kind="decision",
        fact_sources=("消费者/事件处理器代码", "幂等表或去重键", "契约/事件 schema"),
        any_of=("幂等", "重复", "eventid", "messageid", "去重", "dedup",
                "processed", "已处理", "exactly-once", "至少一次"),
    ),
    Dimension(
        id="event_ordering",
        label="顺序与旧事件覆盖",
        question="事件按什么版本/序列/时间判定先后？旧事件或迟到事件能否覆盖新状态？",
        kind="fatal_candidate",
        fact_sources=("事件版本/序列字段", "状态更新代码", "消费重试/重投配置"),
        all_of=(("顺序", "乱序", "order", "version", "版本", "序列", "sequence",
                 "时间戳", "timestamp", "stale", "迟到", "旧事件", "旧状态"),
                ("覆盖", "冲突", "旧", "迟到", "stale", "out-of-order", "重复",
                 "乱序", "幂等")),
    ),
    Dimension(
        id="event_side_effects",
        label="重复处理副作用",
        question="重复处理或重投时，审计、通知、库存/余额等副作用如何避免重复？",
        kind="risk",
        fact_sources=("审计/通知代码", "事务边界", "调用方契约"),
        any_of=("副作用", "审计", "通知", "回写", "重复处理", "二次",
                "exactly-once", "至少一次"),
    ),
    Dimension(
        id="event_conflict",
        label="冲突与失败处理",
        question="冲突、重试耗尽、死信或人工补偿如何处理？失败是否可见？",
        kind="risk",
        fact_sources=("错误处理器/重试配置", "死信或补偿实现", "告警/审计记录"),
        any_of=("冲突", "补偿", "重试", "降级", "死信", "dlq", "失败", "告警"),
    ),
    Dimension(
        id="event_observable",
        label="可观察结果",
        question="最终状态如何查询/验收？乱序、重复、失败各有一条可复跑断言吗？",
        kind="decision",
        fact_sources=("查询接口/状态表", "验收样本", "集成测试"),
        any_of=("可观察", "验收", "断言", "查询状态", "最终状态", "可复跑", "测试"),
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
ASYNC_SIGNALS = re.compile(
    r"事件驱动|领域事件|消息队列|消息|异步|回写|重投|重试|消费|订阅|"
    r"event[- ]driven|message|async|consumer|subscriber|outbox|"
    r"幂等|乱序|重复投递|旧事件|迟到事件",
    re.I,
)
BULK_SIGNALS = re.compile(
    r"导出|批量|全量|导入|报表|对账|生成文件|export|batch|bulk",
    re.I,
)
LONG_TASK_SIGNALS = re.compile(
    r"万行|百万|十万|10\s*万|100\s*万|大文件|超时|秒内|分钟内|时限|"
    r"后台任务|长任务|长时间|异步任务",
    re.I,
)
SCOPE_ONLY_QUERY = re.compile(
    r"覆盖哪些|哪些(?:维度|栏位|字段)|(?:维度|栏位|字段)[^？?\n]{0,6}有哪些|"
    r"which\s+(?:columns|dimensions)|what\s+(?:columns|dimensions)",
    re.I,
)
# Evidence that an N/A claim was checked against the repository, not asserted.
# Do not use a bare "/" here: it would match the slash inside every "N/A".
EVIDENCE_MARKER = re.compile(
    r"`|https?://|\.md\b|\.py\b|\.java\b|\.json\b|\.yml\b|\.yaml\b|"
    r"(?:^|\s)(?:docs|scripts|openspec|templates|eval|examples|src|tests|"
    r"config|\.opencode)/|"
    r"配置|命令|脚本|仓库|已查|ADR|路径|证据[:：]",
    re.I,
)

GUIDANCE = (
    "facts_first: 先用依赖清单/脚本/CI/ADR/现有测试查事实；查不到再问用户",
    "ask_only_if_decision_changes_outcome: 只有答案会改变正确性/可复现性/升级/维护时才问",
    "do_not_escalate_all_risks_to_fatal: 普通风险、未决决策、fatal 阻断分开标注",
    "na_needs_evidence: N/A 必须给出仓库证据（路径/命令/配置）；无证据按未决决策提问",
)


def _hits(pattern: re.Pattern[str], text: str) -> list[str]:
    seen: list[str] = []
    for m in pattern.finditer(text):
        value = m.group(0).strip()
        if value and value.lower() not in {s.lower() for s in seen}:
            seen.append(value)
    return seen


def _event_hits(requirement: str) -> tuple[list[str], list[str], list[str]]:
    async_hits = _hits(ASYNC_SIGNALS, requirement)
    bulk_hits = _hits(BULK_SIGNALS, requirement)
    long_hits = _hits(LONG_TASK_SIGNALS, requirement)
    # A bulk/long-running job usually implies a background task and a status
    # write-back. Require both signals so a plain "export current page" or a
    # synchronous CRUD form does not trigger event-order questions.
    bulk_job = bool(bulk_hits and long_hits)
    event_hits = list(async_hits)
    if bulk_job:
        event_hits += bulk_hits + long_hits
    return event_hits, async_hits, bulk_hits + (long_hits if bulk_job else [])


def scan_requirement(requirement: str) -> dict:
    asset_hits = _hits(ASSET_SIGNALS, requirement)
    stage_hits = _hits(STAGE_SIGNALS, requirement)
    event_hits, async_hits, job_hits = _event_hits(requirement)
    dimensions: list[Dimension] = []
    if asset_hits:
        dimensions.extend(ASSET_DIMENSIONS)
    if stage_hits:
        dimensions.extend(STAGE_DIMENSIONS)
    if event_hits:
        dimensions.extend(EVENT_DIMENSIONS)
    scope_parts = []
    if asset_hits:
        scope_parts.append("asset")
    if stage_hits:
        scope_parts.append("stage")
    if event_hits:
        scope_parts.append("event")
    scope = "+".join(scope_parts) if scope_parts else "none"
    return {
        "requirement_sha256": _sha256(requirement),
        "scope": scope,
        "applicable": bool(dimensions),
        "signals": {
            "asset": asset_hits,
            "stage": stage_hits,
            "event": event_hits,
            "async": async_hits,
            "bulk_or_long": job_hits,
        },
        "dimensions": [asdict(d) for d in dimensions],
        "guidance": list(GUIDANCE),
    }


def _unverified_na(output: str, dim: Dimension) -> bool:
    """True when an applicable dimension is marked N/A without repository evidence."""
    terms = tuple(t.lower() for t in dim.na_terms() if t)
    # Split clause-wise: a path on the same line but in a different clause is
    # not evidence for this N/A claim.
    for segment in re.split(r"[；;\n]", output):
        low = segment.lower()
        if "n/a" not in low and "不适用" not in segment:
            continue
        if any(term in low for term in terms) and not EVIDENCE_MARKER.search(segment):
            return True
    return False


def audit_output(requirement: str, output: str) -> dict:
    scan = scan_requirement(requirement)
    low = output.lower()
    rows = []
    missing: list[str] = []
    covered: list[str] = []
    unverified_na: list[str] = []
    for dim in scan["dimensions"]:
        d = Dimension(**dim)
        is_covered = d.covered_by(low)
        bad_na = _unverified_na(output, d)
        if bad_na:
            unverified_na.append(d.id)
            is_covered = False
        rows.append({
            "id": d.id,
            "label": d.label,
            "kind": d.kind,
            "covered": is_covered,
            "unverified_na": bad_na,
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
        "unverified_na": unverified_na,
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
        if result.get("unverified_na"):
            print("unverified N/A: " + ", ".join(result["unverified_na"]))
        if result["shallow_scope_question"]:
            print("warning: 只问了栏位/维度，未覆盖通用决策缺口")
    else:
        print(f"applicable={result['applicable']} scope={result['scope']}")
        for dim in result["dimensions"]:
            print(f"  - {dim['id']} ({dim['kind']}): {dim['question']}")
        if not result["applicable"]:
            print("N/A: 未命中资产/索引类、阶段产物类或异步事件类信号")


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
