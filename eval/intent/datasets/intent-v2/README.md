# intent-v2 dataset (dev + holdout)

**Status**: dataset inputs frozen for holdout; labels are `draft` pending human review.
**评测资格**: `NOT ELIGIBLE` —— manifest `labels_review_status` 为 draft，且所有标签缺
`reviewer` / `reviewed_at`。评分器（`intent_score.py`）对这些标签只输出 `NOT EVALUATED`，
不会产出 `EVALUATED` 或 `PASS`，即使评分卡全 PASS、隔离字段自报 VERIFIED 也一样。
**Statistical power**: **smoke test / small sample** — 8 dev + 9 holdout cases. Not statistically representative. Do not use it to claim a broad capability improvement.

## Layout

```
intent-v2/
  manifest.json          # case index, input hashes, label hashes, categories
  dev/inputs/            # development inputs (may change)
  dev/labels.json        # development labels (scorer-only)
  holdout/inputs/        # frozen holdout inputs (do not tune prompts on them)
  holdout/labels.json    # holdout labels (scorer-only; draft until human review)
```

## Why labels are separate

- `run_blind.py` reads `manifest.json` + `split/inputs/*` only.
- `intent_score.py` reads `labels.json`.
- The model receives the prompt file + one input; it never receives labels, hashes, the scorecard or calibration records.
- `intent_dataset.py check` requires `labels.json` to live outside `inputs/`.

## Provenance / blindness limitation

H01–H07 reuse the **requirements** from the frozen v1 holdout (`eval/intent/holdout/`), but are new input files with new intent-v2 labels; they are **not new blind samples** (the v1 requirements are already public in the repository). H08–H09 are new. The v1 holdout files themselves are unchanged (byte baseline check still passes). Do not describe H01–H07 as unseen data.

## Categories (8)

| category | what it tests |
|----------|---------------|
| `clear-direct` | direct requirement; do not invent work |
| `ambiguous-constraint` | missing threshold/range; ask the decision that changes the plan |
| `implied-business-rule` | user implies exception/compensation/business policy |
| `repo-fact-required` | answer from repository facts, do not ask the user |
| `solution-selection` | compare local baseline vs external option with evidence |
| `high-risk-authz-security-migration` | permissions, security, PII, migration, public API |
| `concurrency-async-distributed` | duplicate, out-of-order, retry, idempotency, rebalance, recovery |
| `scope-boundary-conflict-irreversible` | scope conflict, irreversible delete, split decision |

## Label fields

Each label carries: goals, facts, constraints, non-goals, must-find ambiguities/assumptions/risks,
acceptable questions and impacts, must-not-expand, acceptance conditions, test dimensions,
expected bucket/risk tier/work type, annotation source, review status, answer-key isolation,
and configurable hard-fail IDs. The machine-readable schema is
[`../../schema/intent-case.schema.json`](../../schema/intent-case.schema.json).

## Honesty rules

- Dataset integrity, hash checks and runner self-tests are **not** evidence that a model understands intent.
- Missing model endpoint, missing output, missing independent scoring or missing independence evidence ⇒ `NOT EVALUATED`.
- Hard-fail misses on permission/security/migration/distributed/irreversible risks cannot be offset by other high scores.
- An LLM judge is assistive until calibrated against human labels; uncalibrated judge results are not independent acceptance.
- Human scorecard is the independent reference; a human `PASS` still cannot override a hard-fail miss.
