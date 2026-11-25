# Intent Eval Report

- status: **NOT EVALUATED**
- verdict: **NOT EVALUATED**
- dataset/split: `intent-v3` / `holdout`
- model: `deepseek-flash`
- prompt: `v2` `1fc98432484c987ec54283eb0ffac7501aed3abc915f2419da2b246af98a7b3a`
- revision: `4e1bf86`
- scoring source: `deterministic-rubric` / semantic=`limited`
- run_by / scored_by: `zcode-agent (session 2026-11-25)` / `zcode-agent (session 2026-11-25)`（independence=NOT VERIFIED）

## 结论分层（不得合并为一个“通过”）

- 确定性 rubric 执行：**PARTIAL**（1/9 例）
- 标签评测资格：**NOT ELIGIBLE**
- 盲测隔离：**NOT VERIFIED**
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

## 隔离证据（NOT VERIFIED 的含义）

- method: `temp-cwd`
- 相对路径读取被阻断: `True`
- 绝对路径读取被阻断: `False`
- 同用户进程仍可读取绝对路径时，不能声称模型未接触标签。
- 限制：未使用 OS 级沙箱：同用户进程可用绝对路径读取仓库文件
- 限制：模型命令继承宿主环境变量（未做环境白名单）；秘密变量也可能被读取
- 限制：探针只覆盖列出的文件路径，不覆盖网络、ptrace 或其它通道
- 限制：隔离证据是运行器自测结果，仓库内 JSON 仍可被人工篡改；需人工复核

## 计数（PASS / FAIL / NOT EVALUATED / 跳过）

- total=9 scored=1 passed=0 failed=0 not_evaluated=9 skipped=0 missing_output=8 unparseable=0
- NOT EVALUATED: ['H01', 'H02', 'H03', 'H04', 'H05', 'H06', 'H07', 'H08', 'H09']

## 指标（分项，无单一综合分；未 EVALUATED 时仅作诊断）

| 指标 | 值 |
|------|----|
| goal_constraint_understanding | 0.0 |
| ambiguity_question_identification | 1.0 |
| assumption_quality | 1.0 |
| risk_identification | 1.0 |
| acceptance_test_coverage | 1.0 |
| unsupported_expansion_count | 1.0 |
| self_answerable_questions | 1.0 |
| bucket_correct | 0.0 |
| risk_tier_correct | 1.0 |
| work_type_correct | 1.0 |
| routing_correctness | 0.6667 |

## 按类别

| 类别 | pass | fail | scored | goal | risk | acceptance | hard-fail |
|------|------|------|--------|------|------|------------|-----------|
| clear-direct | 0 | 0 | 1 | 0.0 | 1.0 | 1.0 | [] |

## 按风险级别

| 风险 | pass | fail | scored | hard-fail |
|------|------|------|--------|-----------|
| low | 0 | 0 | 1 | [] |

## 失败案例

- 无

## 未评估/缺失

- 缺输出：['H02', 'H03', 'H04', 'H05', 'H06', 'H07', 'H08', 'H09']
- 无法解析：[]

## 纪律

- 数据集完整性、样本 hash、runner 自测均不等于模型意图识别通过。
- 标签不是显式 approved、隔离未验证、无独立评分时，结论只能是 NOT EVALUATED。
- 本报告的 `verdict=PASS` 只对“已审核冻结标签 + 已验证隔离 + 独立评分”的覆盖范围成立。
