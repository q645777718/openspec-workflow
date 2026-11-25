# Intent Eval Status

- overall: **NOT EVALUATED**
- run: **RUN_COMPLETE** — 9/9 条有效输出
- labels: **LABELS_NOT_APPROVED** — 标签未全部 approved：manifest.splits.holdout.labels_review_status='draft'，须为 'approved'；manifest.splits.holdout.labels_reviewer 缺失；manifest.splits.holdout.labels_reviewed_at 缺失或非 ISO-8601；holdout/H01: review_status='draft'，须为 'approved'；holdout/H01: reviewer 缺失；holdout/H01: reviewed_at 缺失或非 ISO-8601
- scoring: **SCORING_PARTIAL** — 只有确定性 rubric 诊断，缺覆盖全部案例的独立评分来源
- independence: **INDEPENDENT_SCORING_NOT_VERIFIED** — 缺独立性证据文件
- isolation: **VERIFIED** — 全部案例隔离 VERIFIED
- sample scope: pilot (9/9)
- improvement claim: **NO CLAIM**

## 阻塞项

- 标签未批准（LABELS_NOT_APPROVED）
- 独立评分未完成（SCORING_PARTIAL）：只有确定性 rubric 诊断，缺覆盖全部案例的独立评分来源
- 独立评分未验证（INDEPENDENT_SCORING_NOT_VERIFIED）

## 逐案例运行

| case | status | isolation | reason |
|------|--------|-----------|--------|
| H01 | OK | VERIFIED |  |
| H02 | OK | VERIFIED |  |
| H03 | OK | VERIFIED |  |
| H04 | OK | VERIFIED |  |
| H05 | OK | VERIFIED |  |
| H06 | OK | VERIFIED |  |
| H07 | OK | VERIFIED |  |
| H08 | OK | VERIFIED |  |
| H09 | OK | VERIFIED |  |
