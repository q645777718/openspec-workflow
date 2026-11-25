# 标签字段定义（审核用）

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
