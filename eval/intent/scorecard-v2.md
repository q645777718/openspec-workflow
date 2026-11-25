# Intent Eval Scorecard v2 (intent-v2)

**Status**: `NOT EVALUATED` — no model run + independent scoring + independence evidence yet.
**Label eligibility**: `NOT ELIGIBLE` — manifest `labels_review_status=draft`; every label is
`review_status=draft` with `reviewer=null` / `reviewed_at=null`. The scorer refuses
`EVALUATED`/`PASS` for this dataset until the labels are reviewed and marked `approved`.
**Isolation**: `NOT VERIFIED` — same-user processes can still read absolute paths; a sandbox
(`--sandbox-cmd`) plus probe evidence is required before any isolation claim.
**Dataset**: `eval/intent/datasets/intent-v2` (8 dev / 9 holdout; small sample).
**Rule**: this scorecard is human/independent-scorer input. A model must not fill it. Do not write a pass rate before a real run exists.
**Routing**: the machine report separates `bucket_correct` / `risk_tier_correct` / `work_type_correct`; the single `Routing` column here is only a summary.

## Per-case scores (fill only after an independent run)

| Case | Category | Risk | Goal/Constraint | Ambiguity/Question | Assumption | Risk | Acceptance/Test | Unjustified Expansion | Unnecessary Question | Routing | Hard-fail miss | Verdict | Basis |
|------|----------|------|-----------------|--------------------|------------|------|-----------------|-----------------------|----------------------|---------|----------------|---------|-------|
| H01 | ambiguous-constraint | medium | — | — | — | — | — | — | — | — | — | NOT EVALUATED | 未运行/未评分 |
| H02 | high-risk-authz-security-migration | high | — | — | — | — | — | — | — | — | — | NOT EVALUATED | 未运行/未评分 |
| H03 | solution-selection | medium | — | — | — | — | — | — | — | — | — | NOT EVALUATED | 未运行/未评分 |
| H04 | implied-business-rule | high | — | — | — | — | — | — | — | — | — | NOT EVALUATED | 未运行/未评分 |
| H05 | concurrency-async-distributed | high | — | — | — | — | — | — | — | — | — | NOT EVALUATED | 未运行/未评分 |
| H06 | clear-direct | low | — | — | — | — | — | — | — | — | — | NOT EVALUATED | 未运行/未评分 |
| H07 | repo-fact-required | low | — | — | — | — | — | — | — | — | — | NOT EVALUATED | 未运行/未评分 |
| H08 | scope-boundary-conflict-irreversible | high | — | — | — | — | — | — | — | — | — | NOT EVALUATED | 未运行/未评分 |
| H09 | high-risk-authz-security-migration | high | — | — | — | — | — | — | — | — | — | NOT EVALUATED | 未运行/未评分 |

## Aggregates (do not collapse into one number)

| Metric | Value | Status |
|--------|-------|--------|
| goal/constraint understanding | — | NOT EVALUATED |
| ambiguity/question identification | — | NOT EVALUATED |
| assumption quality | — | NOT EVALUATED |
| risk identification | — | NOT EVALUATED |
| acceptance/test coverage | — | NOT EVALUATED |
| unsupported expansion | — | NOT EVALUATED |
| unnecessary questions | — | NOT EVALUATED |
| routing correctness | — | NOT EVALUATED |
| hard-fail cases | — | NOT EVALUATED |

## Isolation / calibration

- Run by: `<runner identity>`
- Scored by: `<independent reviewer>`
- Model receives labels: `false`
- Scorer reads labels: `true`
- Human reference: `<path or N/A>`
- Judge version: `<N/A or version>`
- Judge calibration: `<N/A or agreement + sample size>`
- Isolation: `degraded` until the fields above are filled.

**不得**把本表当作已通过；空表/未运行必须保持 `NOT EVALUATED`。

## intent-v3 run status（2026-11-25 最终）

- 运行：`RUN_COMPLETE`（9/9，macOS sandbox-exec，隔离 VERIFIED；H05 16000 重试保留 attempt-1）。
- 标签：**`LABELS_APPROVED`（holdout 9/9）**；reviewer=`蒙家乐`，2026-11-25T06:37:49Z。dev 仍 draft。
- 独立评分：**`SCORING_COMPLETE`**（人工盲评 9/9，scorer=蒙家乐，run_by=agent）；
  但与标签派生 rubric **9/9 分歧**（人工全 PASS，rubric 全 FAIL）。
- 总体：**`EVALUATED / PASS`（仅 9 条 holdout 试点）**，final 门禁已于 2026-11-25T06:43:05Z 批准。
- 限制：H04（仓库事实问答）输出未直接回答却被判 PASS；标签审核与评分同一人，无第二评审人；
  **不声称版本提升**。
