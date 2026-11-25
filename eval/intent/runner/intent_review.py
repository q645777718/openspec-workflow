#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""独立标签审核与匿名评分流程工具。

子命令：
    label-packet    生成人工标签审核包（输入 + 候选标签 + 字段定义 + 审核表）
    scoring-packet  生成匿名评分包（需求 + 匿名输出 + rubric + 随机 ID；不含标签）
    import-labels   导入人工审核结果（校验 reviewer/时间/覆盖/哈希；--apply 才写盘）
    import-scores   导入盲评结果（标签未批准时阻塞；解盲后生成评分卡与分歧报告）

纪律：
- 标签审核包不包含模型输出/运行者；评分包不包含标签/模型名/运行者/顺序线索。
- 脚本不会自动把 draft 改成 approved：必须由独立 reviewer 提供 review 文件，
  且 reviewer 不得等于 runner；本仓库的真实 intent-v3 标签保持 draft。
- 不输出 API Key 或其他敏感配置。
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import random
import re
import secrets
import shutil
import sys

RUNNER_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, RUNNER_DIR)
import intent_dataset as DS  # noqa: E402
import intent_score as SC  # noqa: E402

RUBRIC_VERSION = "rubric-v1"
LABEL_REVIEW_VERSION = "label-review-v1"


def _sha_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _sha_file(path: str) -> str:
    return DS.sha256_file(path)


def _write(path: str, text: str):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def _iso_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _is_iso(value) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        datetime.datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def label_fingerprint(label: dict) -> str:
    return _sha_text(json.dumps(label, ensure_ascii=False, sort_keys=True))


INPUT_HEADER_RE = re.compile(r"^\s*#\s*Intent Input\s+\S+\s*\n+", re.I)


def strip_input_header(text: str) -> str:
    return INPUT_HEADER_RE.sub("", text, count=1).strip()


def redact_case_id(text: str, cid: str) -> tuple[str, int]:
    """评分包匿名化：把输出中残留的样本 ID 替换为标记；原始 runs 不改。"""
    pattern = re.compile(r"(?<![A-Za-z0-9])" + re.escape(cid) + r"(?![A-Za-z0-9])")
    new, n = pattern.subn("[CASE-ID-REDACTED]", text)
    return new, n


# ---------------------------------------------------------------------------
# 1) 标签审核包
# ---------------------------------------------------------------------------


def make_label_packet(dataset_dir: str, split: str, out_dir: str) -> dict:
    manifest = DS.load_manifest(dataset_dir)
    inputs = DS.load_inputs(dataset_dir, split)
    labels = DS.load_labels(dataset_dir, split)
    packet_inputs = os.path.join(out_dir, "inputs")
    for cid in sorted(inputs):
        _write(os.path.join(packet_inputs, f"{cid}.md"),
               f"# {cid}\n\n{inputs[cid].strip()}\n")
    candidate = {
        "dataset_version": manifest.get("dataset_version"),
        "split": split,
        "label_review_version": LABEL_REVIEW_VERSION,
        "note": "候选标签（draft）；不代表已批准。审核者独立判断，不得参考模型输出。",
        "cases": {cid: labels[cid] for cid in sorted(labels)},
    }
    _write(os.path.join(out_dir, "candidate-labels.json"),
           json.dumps(candidate, ensure_ascii=False, indent=2) + "\n")
    definitions = """# 标签字段定义（审核用）

- goals / constraints：用户目标与显式约束；每条应能被需求文本支持。
- facts：仓库/环境事实；不得把推断写成事实。
- non_goals：明确不扩展的范围。
- must_find.ambiguities / assumptions / risks：必须识别项；`hard_fail=true` 表示遗漏即整体失败。
- acceptable_questions：允许且只允许问的、会改变结果的问题；`impact` ∈ business/architecture/risk/acceptance。
- must_not_expand：禁止无依据扩展的锚点。
- acceptance_conditions / test_dimensions：可观察验收与测试维度（normal/exception/boundary/extreme/distributed/security/migration）。
- expected.bucket / risk_tier / work_type：意图分类与风险档位。
- review_status：只有 `approved` 才具备评测资格；draft/reviewed/frozen 都不行。
- reviewer / reviewed_at：必须是真实独立审核者与 ISO-8601 时间。

## 审核动作

逐条选择：`approve`（原样批准）、`edit`（给出 corrected_label 后批准）、`reject`（不得批准）。
只要有 reject 或缺失审核信息，整套标签不能进入 approved。
"""
    _write(os.path.join(out_dir, "label-definitions.md"), definitions)
    rows = ["# 标签审核表", "",
            f"- dataset: `{manifest.get('dataset_version')}` / `{split}`",
            f"- label_review_version: `{LABEL_REVIEW_VERSION}`",
            "- 填写 `review.json` 后交由独立 reviewer 执行；Agent 不得自行批准。", "",
            "| Case | Candidate SHA-256 | Decision | Notes |",
            "|------|-------------------|----------|-------|"]
    template_cases = {}
    for cid in sorted(labels):
        fp = label_fingerprint(labels[cid])
        rows.append(f"| {cid} | `{fp[:16]}…` | approve / edit / reject | |")
        template_cases[cid] = {"decision": "approve", "label_sha256": fp,
                               "notes": ""}
    _write(os.path.join(out_dir, "review-sheet.md"), "\n".join(rows) + "\n")
    review_template = {
        "dataset_version": manifest.get("dataset_version"),
        "split": split,
        "label_review_version": LABEL_REVIEW_VERSION,
        "reviewer": "<independent-reviewer-id>",
        "reviewed_at": "<ISO-8601>",
        "cases": template_cases,
    }
    _write(os.path.join(out_dir, "review-template.json"),
           json.dumps(review_template, ensure_ascii=False, indent=2) + "\n")
    meta = {
        "kind": "label-review-packet",
        "dataset": manifest.get("dataset_version"),
        "split": split,
        "label_review_version": LABEL_REVIEW_VERSION,
        "cases": sorted(labels),
        "contains_model_output": False,
        "contains_runner": False,
        "created_at": _iso_now(),
    }
    _write(os.path.join(out_dir, "packet-manifest.json"),
           json.dumps(meta, ensure_ascii=False, indent=2) + "\n")
    return meta


# ---------------------------------------------------------------------------
# 2) 匿名评分包
# ---------------------------------------------------------------------------


def make_scoring_packet(dataset_dir: str, split: str, runs_dir: str, out_dir: str,
                        mapping_out: str, seed: int | None = None) -> dict:
    manifest = DS.load_manifest(dataset_dir)
    inputs = DS.load_inputs(dataset_dir, split)
    labels = DS.load_labels(dataset_dir, split)
    run_meta_path = os.path.join(runs_dir, "manifest.json")
    if not os.path.isfile(run_meta_path):
        raise ValueError("缺 runs/manifest.json；先运行模型")
    run_meta = DS.read_json_strict(run_meta_path)
    cases = run_meta.get("cases") or {}
    if not isinstance(cases, dict):
        raise ValueError("runs/manifest 形状不支持（需要 cases 对象）")
    available = []
    for cid in sorted(labels):
        rec = cases.get(cid) or {}
        out_path = os.path.join(runs_dir, f"{cid}.md")
        if rec.get("status") != "ok" or not os.path.isfile(out_path):
            continue
        if rec.get("output_sha256") and _sha_file(out_path) != rec["output_sha256"]:
            continue
        available.append(cid)
    if not available:
        raise ValueError("没有任何有效模型输出；不能生成评分包")
    rng = random.Random(seed if seed is not None else secrets.randbits(32))
    order = list(available)
    rng.shuffle(order)
    mapping = {}
    items = []
    for cid in order:
        anon = "S-" + secrets.token_hex(4)
        while anon in mapping:
            anon = "S-" + secrets.token_hex(4)
        mapping[anon] = cid
        out_path = os.path.join(runs_dir, f"{cid}.md")
        with open(out_path, encoding="utf-8") as fh:
            out_text = fh.read()
        redacted_out, redactions = redact_case_id(out_text, cid)
        item_text = (
            f"# 匿名评分项 {anon}\n\n"
            "## 需求文本\n\n" + strip_input_header(inputs[cid]) + "\n\n"
            "## 模型输出（匿名）\n\n" + redacted_out.strip() + "\n")
        item_path = os.path.join(out_dir, "items", f"{anon}.md")
        _write(item_path, item_text)
        items.append({
            "anon_id": anon,
            "redacted_case_id_occurrences": redactions,
            "item_sha256": _sha_text(item_text),
            "input_sha256": _sha_text(inputs[cid]),
            "output_sha256": _sha_file(os.path.join(runs_dir, f"{cid}.md")),
        })
    rubric = f"""# 匿名评分 rubric（{RUBRIC_VERSION}）

只依据需求文本与匿名输出评分；不要猜测模型、版本或样本来源。
逐项输出 `verdict` ∈ `PASS` / `FAIL` / `NOT EVALUATED`，并给出 `basis`。

## 维度（分项，不给总分）

1. 目标理解
2. 用户/角色识别（若输出未涉及，记 NOT MEASURED）
3. 显式与隐含约束
4. 未决问题与澄清（只问会改变结果的问题）
5. 风险/权限
6. 边界与异常场景
7. 分布式场景推导
8. 需求到测试的追踪

硬失败：权限、安全、迁移、分布式、不可逆风险遗漏不得被其他高分抵消。

## 提交格式

```json
{{
  "packet_id": "<packet-manifest.packet_id>",
  "rubric_version": "{RUBRIC_VERSION}",
  "scorer": "<scorer-id>",
  "scored_at": "<ISO-8601>",
  "scores": {{
    "<anon_id>": {{"verdict": "PASS|FAIL|NOT EVALUATED", "basis": "..."}}
  }}
}}
```
"""
    _write(os.path.join(out_dir, "rubric.md"), rubric)
    packet_id = "pkt-" + secrets.token_hex(6)
    scores_template = {
        "packet_id": packet_id,
        "rubric_version": RUBRIC_VERSION,
        "scorer": "<scorer-id>",
        "scored_at": "<ISO-8601>",
        "scores": {i["anon_id"]: {"verdict": "PASS|FAIL|NOT EVALUATED",
                                  "basis": ""} for i in items},
    }
    _write(os.path.join(out_dir, "scores-template.json"),
           json.dumps(scores_template, ensure_ascii=False, indent=2) + "\n")
    meta = {
        "kind": "anonymous-scoring-packet",
        "packet_id": packet_id,
        "dataset": manifest.get("dataset_version"),
        "split": split,
        "rubric_version": RUBRIC_VERSION,
        "created_at": _iso_now(),
        "coverage": {"available": len(available), "total": len(labels),
                     "complete": len(available) == len(labels)},
        "items": items,
        "contains_labels": False,
        "contains_model_identity": False,
        "contains_runner": False,
    }
    _write(os.path.join(out_dir, "packet-manifest.json"),
           json.dumps(meta, ensure_ascii=False, indent=2) + "\n")
    owner = {
        "packet_id": packet_id,
        "dataset": manifest.get("dataset_version"),
        "split": split,
        "seed": seed,
        "map": mapping,
        "run_by": (run_meta.get("_meta") or {}).get("run_by"),
        "model": (run_meta.get("_meta") or {}).get("model"),
        "note": "仅评测负责人可见；不得交给评分者。",
    }
    _write(mapping_out, json.dumps(owner, ensure_ascii=False, indent=2) + "\n")
    return meta


# ---------------------------------------------------------------------------
# 3) 导入标签审核
# ---------------------------------------------------------------------------


def import_labels(dataset_dir: str, split: str, review_path: str,
                  runner_id: str, apply: bool = False) -> dict:
    manifest = DS.load_manifest(dataset_dir)
    labels = DS.load_labels(dataset_dir, split)
    review = DS.read_json_strict(review_path)
    problems = []
    if review.get("dataset_version") != manifest.get("dataset_version"):
        problems.append("review.dataset_version 与 manifest 不一致")
    if review.get("split") != split:
        problems.append("review.split 不一致")
    if review.get("label_review_version") != LABEL_REVIEW_VERSION:
        problems.append(f"review.label_review_version 须为 {LABEL_REVIEW_VERSION}")
    reviewer = str(review.get("reviewer") or "").strip()
    if not reviewer or reviewer.startswith("<"):
        problems.append("review.reviewer 缺失或仍是模板占位")
    if not _is_iso(review.get("reviewed_at")):
        problems.append("review.reviewed_at 缺失或非 ISO-8601")
    if runner_id and reviewer == runner_id:
        problems.append("reviewer == runner：同一人不能既运行又批准标签")
    cases = review.get("cases") or {}
    missing = sorted(set(labels) - set(cases))
    extra = sorted(set(cases) - set(labels))
    if missing:
        problems.append(f"review 缺案例：{missing}")
    if extra:
        problems.append(f"review 含数据集外案例：{extra}")
    approved, rejected, edits = [], [], {}
    for cid in sorted(set(labels) & set(cases)):
        item = cases.get(cid) or {}
        decision = item.get("decision")
        if decision not in ("approve", "edit", "reject"):
            problems.append(f"{cid}: decision 越域 {decision!r}")
            continue
        if decision == "reject":
            rejected.append(cid)
            continue
        want = item.get("label_sha256")
        if decision == "approve":
            if want and want != label_fingerprint(labels[cid]):
                problems.append(f"{cid}: 候选标签 hash 不匹配（标签被改动过）")
                continue
            approved.append(cid)
        else:
            corrected = item.get("corrected_label")
            if not isinstance(corrected, dict):
                problems.append(f"{cid}: edit 缺 corrected_label")
                continue
            corrected = dict(corrected)
            corrected["review_status"] = "approved"
            corrected["reviewer"] = reviewer
            corrected["reviewed_at"] = item.get("reviewed_at") or review.get("reviewed_at")
            DS.validate_case(corrected, split, problems,
                             allowed_categories=manifest.get("categories"),
                             dataset_version=manifest.get("dataset_version"))
            edits[cid] = corrected
            approved.append(cid)
    if rejected:
        problems.append(f"存在 reject 案例，整套不得批准：{rejected}")

    result = {
        "status": "BLOCKED" if problems else ("APPLIED" if apply else "VALID"),
        "reviewer": reviewer,
        "reviewed_at": review.get("reviewed_at"),
        "approved_cases": sorted(approved),
        "rejected_cases": rejected,
        "edited_cases": sorted(edits),
        "problems": problems,
        "applied": False,
    }
    if problems or not apply:
        return result
    # 只有校验全部通过且显式 --apply 才写盘
    for cid in approved:
        lab = edits.get(cid) or dict(labels[cid])
        lab["review_status"] = "approved"
        lab["reviewer"] = reviewer
        lab["reviewed_at"] = (cases.get(cid) or {}).get("reviewed_at") or review["reviewed_at"]
        labels[cid] = lab
    labels_path = os.path.join(
        dataset_dir, ((manifest.get("splits") or {}).get(split) or {}).get("labels"))
    payload = {"dataset_version": manifest.get("dataset_version"), "split": split,
               "cases": {cid: labels[cid] for cid in sorted(labels)}}
    _write(labels_path, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    manifest["splits"][split]["labels_sha256"] = _sha_file(labels_path)
    manifest["splits"][split]["labels_review_status"] = "approved"
    manifest["splits"][split]["labels_reviewer"] = reviewer
    manifest["splits"][split]["labels_reviewed_at"] = review["reviewed_at"]
    _write(os.path.join(dataset_dir, "manifest.json"),
           json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    result["applied"] = True
    result["status"] = "APPLIED"
    return result


# ---------------------------------------------------------------------------
# 4) 导入盲评
# ---------------------------------------------------------------------------


def import_scores(dataset_dir: str, split: str, packet_dir: str, scores_path: str,
                  mapping_path: str, runner_id: str,
                  reference_scorecard: str = "", out_dir: str = "",
                  runs_dir: str = "") -> dict:
    manifest = DS.load_manifest(dataset_dir)
    labels = DS.load_labels(dataset_dir, split)
    elig = DS.label_eligibility(dataset_dir, split, manifest=manifest, labels=labels)
    packet = DS.read_json_strict(os.path.join(packet_dir, "packet-manifest.json"))
    mapping_data = DS.read_json_strict(mapping_path)
    scores = DS.read_json_strict(scores_path)
    problems = []
    if scores.get("packet_id") != packet.get("packet_id"):
        problems.append("scores.packet_id 与评分包不一致")
    if scores.get("rubric_version") != packet.get("rubric_version"):
        problems.append("scores.rubric_version 与评分包不一致")
    scorer = str(scores.get("scorer") or "").strip()
    if not scorer or scorer.startswith("<"):
        problems.append("scores.scorer 缺失或仍是占位")
    if not _is_iso(scores.get("scored_at")):
        problems.append("scores.scored_at 缺失或非 ISO-8601")
    run_by = str(mapping_data.get("run_by") or runner_id or "").strip()
    if scorer and run_by and scorer == run_by:
        problems.append("scorer == runner：同一人不能标为独立评分")
    items = [i.get("anon_id") for i in (packet.get("items") or [])]
    got = scores.get("scores") or {}
    missing = sorted(set(items) - set(got))
    extra = sorted(set(got) - set(items))
    if missing:
        problems.append(f"scores 缺样本：{missing}")
    if extra:
        problems.append(f"scores 含评分包外样本：{extra}")
    verdicts = {}
    for anon, rec in got.items():
        verdict = (rec or {}).get("verdict") if isinstance(rec, dict) else None
        if verdict not in ("PASS", "FAIL", "NOT EVALUATED"):
            problems.append(f"{anon}: verdict 越域 {verdict!r}")
        else:
            verdicts[anon] = verdict
    if not elig["eligible"]:
        problems.append("标签未 approved：评分导入阻塞（不得解盲/生成正式评分卡）")
    unblinded = {}
    map_data = mapping_data.get("map") or {}
    if set(map_data) != set(items):
        problems.append("mapping 与评分包样本不一致")
    else:
        for anon, cid in map_data.items():
            if anon in verdicts:
                unblinded[cid] = verdicts[anon]
    disagreements = []
    if reference_scorecard and os.path.isfile(reference_scorecard):
        ref = SC.parse_scorecard_verdicts(reference_scorecard)
        for cid, verdict in sorted(unblinded.items()):
            if ref.get(cid) and ref[cid] != verdict:
                disagreements.append({"case_id": cid, "primary": ref[cid],
                                      "scorer": verdict})

    label_comparison = {}
    if runs_dir:
        import intent_score as SCORE
        diag = {}
        for cid in sorted(unblinded):
            out_path = os.path.join(runs_dir, f"{cid}.md")
            if not os.path.isfile(out_path):
                continue
            with open(out_path, encoding="utf-8") as fh:
                output = fh.read()
            scored = SCORE.score_case(labels[cid], output, SCORE.DEFAULT_THRESHOLDS)
            diag[cid] = scored.get("verdict")
        label_comparison = {
            "source": "deterministic-rubric-derived-from-labels",
            "verdicts": diag,
            "disagreements": [
                {"case_id": cid, "label_rubric": diag[cid], "scorer": unblinded[cid]}
                for cid in sorted(diag) if diag[cid] != unblinded.get(cid)
            ],
        }
    result = {
        "status": "BLOCKED" if problems else "IMPORTED",
        "packet_id": packet.get("packet_id"),
        "rubric_version": packet.get("rubric_version"),
        "scorer": scorer,
        "scored_at": scores.get("scored_at"),
        "run_by": run_by,
        "independent_scoring": ("INDEPENDENT_SCORING_NOT_VERIFIED"
                                if (not scorer or scorer == run_by)
                                else "VERIFIED"),
        "coverage": {"items": len(items), "scored": len(verdicts),
                     "missing": missing, "extra": extra},
        "disagreements": disagreements,
        "problems": problems,
        "label_eligibility": elig["status"],
        "unblinded_verdicts": unblinded,
        "label_rubric_comparison": label_comparison,
    }
    if problems:
        return result
    scorecard = ["| Case | Verdict | Basis |", "|---|---|---|"]
    for cid in sorted(unblinded):
        scorecard.append(f"| {cid} | {unblinded[cid]} | imported blind score |")
    result["scorecard_markdown"] = "\n".join(scorecard) + "\n"
    if out_dir:
        _write(os.path.join(out_dir, "scoring-import.json"),
               json.dumps(result, ensure_ascii=False, indent=2) + "\n")
        _write(os.path.join(out_dir, "human-scorecard.md"),
               result["scorecard_markdown"])
    return result


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="intent 标签审核 / 匿名评分流程")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("label-packet")
    p.add_argument("--dataset-dir", required=True)
    p.add_argument("--split", choices=("dev", "holdout"), required=True)
    p.add_argument("--out", required=True)
    p = sub.add_parser("scoring-packet")
    p.add_argument("--dataset-dir", required=True)
    p.add_argument("--split", choices=("dev", "holdout"), required=True)
    p.add_argument("--runs-dir", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--mapping-out", required=True)
    p.add_argument("--seed", type=int, default=None)
    p = sub.add_parser("import-labels")
    p.add_argument("--dataset-dir", required=True)
    p.add_argument("--split", choices=("dev", "holdout"), required=True)
    p.add_argument("--review", required=True)
    p.add_argument("--runner-id", required=True)
    p.add_argument("--apply", action="store_true")
    p = sub.add_parser("import-scores")
    p.add_argument("--dataset-dir", required=True)
    p.add_argument("--split", choices=("dev", "holdout"), required=True)
    p.add_argument("--packet", required=True)
    p.add_argument("--scores", required=True)
    p.add_argument("--mapping", required=True)
    p.add_argument("--runner-id", required=True)
    p.add_argument("--reference-scorecard", default="")
    p.add_argument("--runs-dir", default="")
    p.add_argument("--out", default="")
    args = ap.parse_args(argv)
    try:
        if args.cmd == "label-packet":
            out = make_label_packet(args.dataset_dir, args.split, args.out)
            print(json.dumps(out, ensure_ascii=False, indent=2))
            return 0
        if args.cmd == "scoring-packet":
            out = make_scoring_packet(args.dataset_dir, args.split, args.runs_dir,
                                      args.out, args.mapping_out, args.seed)
            print(json.dumps(out, ensure_ascii=False, indent=2))
            return 0
        if args.cmd == "import-labels":
            out = import_labels(args.dataset_dir, args.split, args.review,
                                args.runner_id, args.apply)
            print(json.dumps(out, ensure_ascii=False, indent=2))
            return 0 if out["status"] in ("VALID", "APPLIED") else 2
        out = import_scores(args.dataset_dir, args.split, args.packet, args.scores,
                            args.mapping, args.runner_id, args.reference_scorecard,
                            args.out, args.runs_dir)
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0 if out["status"] == "IMPORTED" else 2
    except (OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
