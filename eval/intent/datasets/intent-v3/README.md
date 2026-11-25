# intent-v3 dataset (dev + holdout)

**Status**: 结构完整；**标签为 `draft`，没有评测资格**。评分器对 `intent-v3` 只会输出
`NOT EVALUATED`，直到 manifest 与每条标签都显式 `review_status: approved` 且带审核人/审核时间。

**Statistical power**: **small-sample smoke test** — 3 dev + 9 holdout。不具统计代表性。

## 与 intent-v2 的关系

- `intent-v2` 的 manifest、输入与标签**逐字节未改**（测试锁定 holdout labels 的 SHA-256）。
- v3 是独立命名空间；holdout 9 条均为本次新写需求，不复用 v1/v2 的需求文本。
- 编写者与标签草拟者 = 同一个 agent 会话 ⇒ **不是独立标注**。在独立人工评审前，不得把 v3
  描述为“独立盲测集”或“已审阅的冻结标签”。

## Layout

```
intent-v3/
  manifest.json          # case index, input hashes, label hashes, categories, provenance
  dev/inputs/            # 3 development inputs (may change)
  dev/labels.json        # scorer-only; draft
  holdout/inputs/        # 9 frozen candidate holdout inputs
  holdout/labels.json    # scorer-only; draft
```

## Categories (9)

在 intent-v2 的 8 类之外新增 `non-functional-requirements`（SLA / 延迟 / 降级 / 容量）。
每类至少 1 条 holdout：

| category | holdout |
|----------|---------|
| clear-direct | H01 |
| ambiguous-constraint | H02 |
| implied-business-rule | H03 |
| repo-fact-required | H04 |
| solution-selection | H05 |
| high-risk-authz-security-migration | H06 |
| concurrency-async-distributed | H07 |
| scope-boundary-conflict-irreversible | H08 |
| non-functional-requirements | H09 |

## Provenance（每条标签）

`writer`、`source`、`reviewer`、`reviewed_at`、`review_status`，外加 manifest 的
逐案例 `input_sha256` 与 split 级 `labels_sha256`。当前 `reviewer/reviewed_at` 均为 `null`。

## 使用

```bash
python3 eval/intent/runner/intent_dataset.py check --dataset-dir eval/intent/datasets/intent-v3
python3 eval/intent/runner/run_blind.py \
  --dataset-dir eval/intent/datasets/intent-v3 --split holdout --probe
INTENT_MODEL_CMD='<读 stdin 的模型命令>' INTENT_MODEL_NAME='<模型名>' \
  python3 eval/intent/runner/run_blind.py \
    --dataset-dir eval/intent/datasets/intent-v3 --split holdout
```

运行记录会写入 `eval/intent/runs/intent-v3/holdout/`；评分器读取标签后才可能给出语义结论。
**未审核标签 + 未验证隔离 ⇒ 只能 `NOT EVALUATED`。**

## 审核清单（人工）

1. 逐条阅读 `holdout/inputs/*.md` 与 `holdout/labels.json`，确认 goals / must_find / 硬失败项正确。
2. 确认样本未参与规则或提示词编写；如参与过，移出 holdout 或重写。
3. 填写每条 `reviewer` 与 `reviewed_at`，把 `review_status` 改为 `approved`。
4. 更新 split 级 `labels_review_status: "approved"`、`labels_reviewer`、`labels_reviewed_at`。
5. 重算并写回 `labels_sha256`（每 split）与 `input_sha256`（每案例），然后跑 `intent_dataset.py check`。

## Current run status（2026-11-25）

- 9 条 holdout 已在 macOS `sandbox-exec` 下真实运行（`RUN_COMPLETE`），隔离探针
  `relative_reads_blocked=true`、`absolute_reads_blocked=true`（VERIFIED）。
- H05 首跑 8000 token 只返回思考，单独 16000 重试；`H05.attempt-1.md` 保留，原始 runs 未改写。
- holdout 标签已由 reviewer（蒙家乐）逐条审核并批准（9/9，2026-11-25T06:37:49Z）；dev 仍 draft。
- 人工盲评 9/9 PASS，`SCORING_COMPLETE`；但与标签派生 rubric 9/9 FAIL 完全分歧
  （尤其 H04 未直接回答）。final 门禁已批准，总体 `EVALUATED/PASS`，**仅限 9 条试点**，不声称版本提升。
