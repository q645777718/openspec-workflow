#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""intent-v2 dataset loading, schema checks and label isolation.

The runner uses :func:`load_inputs` and must never import
:func:`load_labels`. The scorer is the only caller of :func:`load_labels`.

Usage (library + CLI):
    python3 eval/intent/runner/intent_dataset.py check --dataset-dir eval/intent/datasets/intent-v2
    python3 eval/intent/runner/intent_dataset.py inputs --dataset-dir ... --split holdout

Exit codes: 0 = PASS, 1 = FAIL, 2 = usage error.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

CATEGORIES = (
    "clear-direct",
    "ambiguous-constraint",
    "implied-business-rule",
    "repo-fact-required",
    "solution-selection",
    "high-risk-authz-security-migration",
    "concurrency-async-distributed",
    "scope-boundary-conflict-irreversible",
)
RISK_LEVELS = {"low", "medium", "high", "critical"}
BUCKETS = {"problem-discovery", "solution-request", "scope-boundary",
           "ready-to-propose", "ungrillable"}
RISK_TIERS = {"light", "standard", "high"}
TEST_DIMS = {"normal", "exception", "boundary", "extreme", "distributed",
             "security", "migration"}
REVIEW_STATUS = {"draft", "reviewed", "frozen"}
REQUIRED_CASE_FIELDS = (
    "case_id", "split", "dataset_version", "category", "risk_level",
    "goals", "facts", "constraints", "non_goals", "must_find",
    "acceptable_questions", "must_not_expand", "acceptance_conditions",
    "test_dimensions", "expected", "annotation_source", "review_status",
    "answer_key_isolation", "hard_fail_on_miss",
)


def sha256_file(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _read_json(path: str):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load_manifest(dataset_dir: str) -> dict:
    path = os.path.join(dataset_dir, "manifest.json")
    if not os.path.isfile(path):
        raise FileNotFoundError(f"缺 manifest.json：{path}")
    return _read_json(path)


def _split_cases(manifest: dict, split: str) -> list[str]:
    spec = (manifest.get("splits") or {}).get(split)
    if not spec:
        raise ValueError(f"manifest 无 split={split!r}")
    return list(spec.get("cases") or [])


def load_inputs(dataset_dir: str, split: str) -> dict[str, str]:
    """Return {case_id: raw input}. Never reads labels.json."""
    manifest = load_manifest(dataset_dir)
    out = {}
    for cid in _split_cases(manifest, split):
        meta = (manifest.get("case_index") or {}).get(cid) or {}
        rel = meta.get("input") or os.path.join(split, "inputs", f"{cid}.md")
        path = os.path.join(dataset_dir, rel)
        if not os.path.isfile(path):
            raise FileNotFoundError(f"缺输入文件：{path}")
        with open(path, encoding="utf-8") as fh:
            out[cid] = fh.read()
    return out


def load_labels(dataset_dir: str, split: str) -> dict[str, dict]:
    """Scorer-only. Raises if called from the runner by mistake."""
    manifest = load_manifest(dataset_dir)
    rel = ((manifest.get("splits") or {}).get(split) or {}).get("labels")
    if not rel:
        raise ValueError(f"manifest 未声明 split={split!r} 的 labels")
    data = _read_json(os.path.join(dataset_dir, rel))
    cases = data.get("cases") or {}
    expected = set(_split_cases(manifest, split))
    if set(cases) != expected:
        raise ValueError(
            f"labels 与 manifest 案例不一致：缺 {sorted(expected - set(cases))}，"
            f"多 {sorted(set(cases) - expected)}")
    return cases


def aggregate_inputs_hash(inputs: dict[str, str]) -> str:
    parts = []
    for cid in sorted(inputs):
        parts.append(cid + "\n" + sha256_text(inputs[cid]) + "\n")
    return hashlib.sha256("".join(parts).encode("utf-8")).hexdigest()


def _validate_anchor_list(items, label: str, problems: list[str],
                          require_hard_fail: bool = False):
    if not isinstance(items, list):
        problems.append(f"{label}: 须为数组")
        return
    seen = set()
    for i, item in enumerate(items):
        if not isinstance(item, dict):
            problems.append(f"{label}[{i}]: 须为对象")
            continue
        for key in ("id", "text", "anchors"):
            if not item.get(key):
                problems.append(f"{label}[{i}]: 缺 {key}")
        iid = (item.get("id") or "").strip()
        if iid in seen:
            problems.append(f"{label}: id 重复 {iid!r}")
        seen.add(iid)
        anchors = item.get("anchors")
        if not isinstance(anchors, list) or not anchors or any(
                not isinstance(a, str) or not a.strip() for a in anchors):
            problems.append(f"{label}[{i}]: anchors 须为非空字符串数组")
        if require_hard_fail and "severity" in item:
            if item.get("severity") not in RISK_LEVELS:
                problems.append(f"{label}[{i}]: severity 越域")
        if "hard_fail" in item and not isinstance(item["hard_fail"], bool):
            problems.append(f"{label}[{i}]: hard_fail 须为布尔")


def validate_case(case: dict, split: str, problems: list[str]):
    cid = case.get("case_id") or "?"
    label = f"{split}/{cid}"
    if not isinstance(case, dict):
        problems.append(f"{label}: 案例须为对象")
        return
    for key in REQUIRED_CASE_FIELDS:
        if key not in case:
            problems.append(f"{label}: 缺字段 {key}")
    if case.get("case_id") != cid or not isinstance(cid, str):
        problems.append(f"{label}: case_id 非法")
    if case.get("split") != split:
        problems.append(f"{label}: split={case.get('split')!r} ≠ {split!r}")
    if case.get("dataset_version") != "intent-v2":
        problems.append(f"{label}: dataset_version 须为 intent-v2")
    if case.get("category") not in CATEGORIES:
        problems.append(f"{label}: category 越域 {case.get('category')!r}")
    if case.get("risk_level") not in RISK_LEVELS:
        problems.append(f"{label}: risk_level 越域")
    for key in ("goals", "facts", "constraints", "non_goals"):
        val = case.get(key)
        if not isinstance(val, list) or any(not isinstance(x, str) or not x.strip() for x in val):
            problems.append(f"{label}: {key} 须为非空字符串数组（可为空数组但不得是占位）")
    if not case.get("goals"):
        problems.append(f"{label}: goals 不得为空")
    if not case.get("constraints"):
        problems.append(f"{label}: constraints 不得为空")
    if not case.get("non_goals"):
        problems.append(f"{label}: non_goals 不得为空（防无依据扩展）")
    must = case.get("must_find")
    if not isinstance(must, dict):
        problems.append(f"{label}: must_find 须为对象")
    else:
        _validate_anchor_list(must.get("ambiguities"), f"{label}.ambiguities", problems)
        _validate_anchor_list(must.get("assumptions"), f"{label}.assumptions", problems)
        _validate_anchor_list(must.get("risks"), f"{label}.risks", problems, True)
        ids = {x.get("id") for x in (must.get("ambiguities") or []) + (must.get("risks") or [])
               if isinstance(x, dict)}
        for hid in case.get("hard_fail_on_miss") or []:
            if hid not in ids:
                problems.append(f"{label}: hard_fail_on_miss {hid!r} 不在 risks/ambiguities")
    _validate_anchor_list(case.get("acceptable_questions"),
                          f"{label}.acceptable_questions", problems)
    for q in case.get("acceptable_questions") or []:
        if isinstance(q, dict) and q.get("impact") not in {"business", "architecture",
                                                           "risk", "acceptance"}:
            problems.append(f"{label}: question impact 越域")
    _validate_anchor_list(case.get("must_not_expand"), f"{label}.must_not_expand", problems)
    _validate_anchor_list(case.get("acceptance_conditions"),
                          f"{label}.acceptance_conditions", problems)
    if not case.get("acceptance_conditions"):
        problems.append(f"{label}: acceptance_conditions 不得为空")
    dims = case.get("test_dimensions")
    if not isinstance(dims, list) or not dims:
        problems.append(f"{label}: test_dimensions 不得为空")
    else:
        for d in dims:
            if not isinstance(d, dict) or d.get("dimension") not in TEST_DIMS:
                problems.append(f"{label}: test_dimensions 越域")
            else:
                anchors = d.get("anchors")
                if not isinstance(anchors, list) or not anchors or any(
                        not isinstance(a, str) or not a.strip() for a in anchors):
                    problems.append(f"{label}: test_dimensions anchors 须为非空字符串数组")
    expected = case.get("expected") or {}
    if expected.get("bucket") not in BUCKETS:
        problems.append(f"{label}: expected.bucket 越域")
    if expected.get("risk_tier") not in RISK_TIERS:
        problems.append(f"{label}: expected.risk_tier 越域")
    if not expected.get("work_type"):
        problems.append(f"{label}: expected.work_type 为空")
    if case.get("review_status") not in REVIEW_STATUS:
        problems.append(f"{label}: review_status 越域")
    if not case.get("annotation_source"):
        problems.append(f"{label}: annotation_source 为空")
    if not case.get("answer_key_isolation"):
        problems.append(f"{label}: answer_key_isolation 为空")


def check_dataset(dataset_dir: str) -> tuple[list[str], dict]:
    problems: list[str] = []
    try:
        manifest = load_manifest(dataset_dir)
    except (OSError, ValueError) as exc:
        return [str(exc)], {}
    if manifest.get("dataset_version") != "intent-v2":
        problems.append("manifest.dataset_version 须为 intent-v2")
    cats = set(manifest.get("categories") or [])
    missing_cats = [c for c in CATEGORIES if c not in cats]
    if missing_cats:
        problems.append(f"manifest 类别覆盖缺：{missing_cats}")
    splits = manifest.get("splits") or {}
    if set(splits) != {"dev", "holdout"}:
        problems.append("manifest 必须有且仅有 dev / holdout 两个 split")
    all_ids: set[str] = set()
    summary = {}
    for split in ("dev", "holdout"):
        if split not in splits:
            continue
        cases = list(splits[split].get("cases") or [])
        if not cases:
            problems.append(f"{split}: 案例为空")
        try:
            labels = load_labels(dataset_dir, split)
        except (OSError, ValueError) as exc:
            problems.append(f"{split}: {exc}")
            labels = {}
        for cid in cases:
            if cid in all_ids:
                problems.append(f"案例 ID 跨 split 重复：{cid}")
            all_ids.add(cid)
            meta = (manifest.get("case_index") or {}).get(cid) or {}
            rel = meta.get("input") or os.path.join(split, "inputs", f"{cid}.md")
            path = os.path.join(dataset_dir, rel)
            if not os.path.isfile(path):
                problems.append(f"{cid}: 缺输入文件 {rel}")
            else:
                got = sha256_file(path)
                want = meta.get("input_sha256")
                if not want:
                    problems.append(f"{cid}: manifest 缺 input_sha256")
                elif got != want:
                    problems.append(f"{cid}: 输入 hash 与 manifest 不符（评测前先刷新 manifest）")
            lab = labels.get(cid)
            if not lab:
                problems.append(f"{cid}: labels 缺该案例")
            else:
                validate_case(lab, split, problems)
                if lab.get("category") != meta.get("category"):
                    problems.append(f"{cid}: labels.category 与 manifest 不一致")
                if lab.get("risk_level") != meta.get("risk_level"):
                    problems.append(f"{cid}: labels.risk_level 与 manifest 不一致")
        labels_path = (splits[split] or {}).get("labels")
        if labels_path:
            full = os.path.join(dataset_dir, labels_path)
            if os.path.isfile(full):
                want = (splits[split] or {}).get("labels_sha256")
                got = sha256_file(full)
                if want and got != want:
                    problems.append(f"{split}: labels hash 与 manifest 不符（刷新 manifest）")
                # labels must not live inside the input dir
                input_dir = os.path.abspath(os.path.join(
                    dataset_dir, (splits[split] or {}).get("input_dir") or ""))
                if os.path.abspath(full).startswith(input_dir + os.sep):
                    problems.append(f"{split}: labels.json 不得放在输入目录内")
        summary[split] = {"cases": len(cases),
                          "categories": sorted({(labels.get(c) or {}).get("category")
                                                for c in cases if labels.get(c)})}
    # 类别必须至少有一个 holdout 案例
    holdout_labels = {}
    try:
        holdout_labels = load_labels(dataset_dir, "holdout")
    except (OSError, ValueError):
        pass
    holdout_cats = {v.get("category") for v in holdout_labels.values()
                    if isinstance(v, dict)}
    missing_holdout = [c for c in CATEGORIES if c not in holdout_cats]
    if missing_holdout:
        problems.append(f"holdout 类别覆盖缺：{missing_holdout}")
    # 结构隔离：输入目录不得包含 labels
    for split in ("dev", "holdout"):
        input_dir = os.path.join(dataset_dir, split, "inputs")
        if os.path.isdir(input_dir):
            for name in os.listdir(input_dir):
                if "label" in name.lower() or "key" in name.lower():
                    problems.append(f"{split}/inputs 内不得出现 label/key 文件：{name}")
    return problems, summary


def cmd_check(args):
    problems, summary = check_dataset(args.dataset_dir)
    if problems:
        print("FAIL: intent-v2 数据集/标签完整性")
        for p in problems:
            print(f"  - {p}")
        return 1
    print(f"PASS: intent-v2 数据集（{summary}）")
    print("说明：数据集就绪 ≠ 模型通过；未运行且未评分前不得写通过率。")
    return 0


def cmd_inputs(args):
    inputs = load_inputs(args.dataset_dir, args.split)
    print(json.dumps({"split": args.split,
                      "inputs_sha256": aggregate_inputs_hash(inputs),
                      "cases": sorted(inputs)}, ensure_ascii=False, indent=2))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="intent-v2 dataset loader/checker")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check")
    p.add_argument("--dataset-dir", required=True)
    p = sub.add_parser("inputs")
    p.add_argument("--dataset-dir", required=True)
    p.add_argument("--split", choices=("dev", "holdout"), required=True)
    args = ap.parse_args(argv)
    if args.cmd == "check":
        return cmd_check(args)
    return cmd_inputs(args)


if __name__ == "__main__":
    sys.exit(main())
