# Intent Eval Report

- status: **NOT EVALUATED**
- verdict: **NOT EVALUATED**
- dataset/split: `intent-v3` / `holdout`
- model: `deepseek-flash`
- prompt: `v2` `1fc98432484c987ec54283eb0ffac7501aed3abc915f2419da2b246af98a7b3a`
- revision: `4e1bf86`
- scoring source: `deterministic-rubric` / semantic=`limited`
- run_by / scored_by: `zcode-agent (sandbox session 2026-11-25)` / `None`（independence=NOT VERIFIED）

## 结论分层（不得合并为一个“通过”）

- 确定性 rubric 执行：**EXECUTED**（9/9 例）
- 标签评测资格：**NOT ELIGIBLE**
- 盲测隔离：**VERIFIED**
- 独立评分：**NOT INDEPENDENT**
- 语义评估：**NOT EVALUATED**

- reason: 标签未审核通过（NOT ELIGIBLE）：数据集或标签不是显式 review_status=approved；不得生成 EVALUATED/PASS。问题：manifest.splits.holdout.labels_review_status='draft'，须为 'approved'；manifest.splits.holdout.labels_reviewer 缺失；manifest.splits.holdout.labels_reviewed_at 缺失或非 ISO-8601；holdout/H01: review_status='draft'，须为 'approved'；holdout/H01: reviewer 缺失；holdout/H01: reviewed_at 缺失或非 ISO-8601

## 标签资格阻断项

- manifest.splits.holdout.labels_review_status='draft'，须为 'approved'
- manifest.splits.holdout.labels_reviewer 缺失
- manifest.splits.holdout.labels_reviewed_at 缺失或非 ISO-8601
- holdout/H01: review_status='draft'，须为 'approved'
- holdout/H01: reviewer 缺失
- holdout/H01: reviewed_at 缺失或非 ISO-8601
- holdout/H02: review_status='draft'，须为 'approved'
- holdout/H02: reviewer 缺失
- holdout/H02: reviewed_at 缺失或非 ISO-8601
- holdout/H03: review_status='draft'，须为 'approved'
- holdout/H03: reviewer 缺失
- holdout/H03: reviewed_at 缺失或非 ISO-8601
- holdout/H04: review_status='draft'，须为 'approved'
- holdout/H04: reviewer 缺失
- holdout/H04: reviewed_at 缺失或非 ISO-8601
- holdout/H05: review_status='draft'，须为 'approved'
- holdout/H05: reviewer 缺失
- holdout/H05: reviewed_at 缺失或非 ISO-8601
- holdout/H06: review_status='draft'，须为 'approved'
- holdout/H06: reviewer 缺失
- …共 30 条

## 计数（PASS / FAIL / NOT EVALUATED / 跳过）

- total=9 scored=9 passed=0 failed=0 not_evaluated=9 skipped=0 missing_output=0 unparseable=0
- NOT EVALUATED: ['H01', 'H02', 'H03', 'H04', 'H05', 'H06', 'H07', 'H08', 'H09']

## 指标（分项，无单一综合分；未 EVALUATED 时仅作诊断）

| 指标 | 值 |
|------|----|
| goal_constraint_understanding | 0.2963 |
| ambiguity_question_identification | 1.0 |
| assumption_quality | 1.0 |
| risk_identification | 1.0 |
| acceptance_test_coverage | 0.9352 |
| unsupported_expansion_count | 0.4444 |
| self_answerable_questions | 0.1111 |
| bucket_correct | 0.3333 |
| risk_tier_correct | 0.6667 |
| work_type_correct | 0.7778 |
| routing_correctness | 0.5926 |

## 按类别

| 类别 | pass | fail | scored | goal | risk | acceptance | hard-fail |
|------|------|------|--------|------|------|------------|-----------|
| ambiguous-constraint | 0 | 0 | 1 | 0.0 | 1.0 | 0.6667 | [] |
| clear-direct | 0 | 0 | 1 | 0.0 | 1.0 | 1.0 | [] |
| concurrency-async-distributed | 0 | 0 | 1 | 0.3333 | 1.0 | 0.75 | [] |
| high-risk-authz-security-migration | 0 | 0 | 1 | 0.0 | 1.0 | 1.0 | [] |
| implied-business-rule | 0 | 0 | 1 | 0.6667 | 1.0 | 1.0 | [] |
| non-functional-requirements | 0 | 0 | 1 | 0.3333 | 1.0 | 1.0 | [] |
| repo-fact-required | 0 | 0 | 1 | 0.3333 | 1.0 | 1.0 | [] |
| scope-boundary-conflict-irreversible | 0 | 0 | 1 | 0.3333 | 1.0 | 1.0 | [] |
| solution-selection | 0 | 0 | 1 | 0.6667 | 1.0 | 1.0 | [] |

## 按风险级别

| 风险 | pass | fail | scored | hard-fail |
|------|------|------|--------|-----------|
| high | 0 | 0 | 5 | [] |
| low | 0 | 0 | 2 | [] |
| medium | 0 | 0 | 2 | [] |

## 失败案例

- 无

## 未评估/缺失

- 无

## 纪律

- 数据集完整性、样本 hash、runner 自测均不等于模型意图识别通过。
- 标签不是显式 approved、隔离未验证、无独立评分时，结论只能是 NOT EVALUATED。
- 本报告的 `verdict=PASS` 只对“已审核冻结标签 + 已验证隔离 + 独立评分”的覆盖范围成立。
