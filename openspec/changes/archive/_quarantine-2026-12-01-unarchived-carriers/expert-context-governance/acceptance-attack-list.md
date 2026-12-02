# Acceptance Attack List: expert-context-governance

| 攻击 | 严重度 | 结论 | 证据 | owner |
|---|---|---|---|---|
| 评审读取实现者 session | P0 | closed | FRESH 拒绝 session；E2E private_not_in_fresh_review | testing-acceptance-adversary |
| 下游读取实现者私有标记 | P0 | closed | E2E private_not_in_T02；ARTIFACT_ONLY 不传 session | testing-acceptance-adversary |
| handoff 丢失决策/依据 | P1 | closed | 缺字段拒绝；E2E decision_crossed_experts | testing-acceptance-adversary |
| session 错配/重放 | P0 | closed | 5 项校验；E2E input_drift_rejected | testing-acceptance-adversary |
| 越权来源（reviewer 选 codegraph） | P1 | closed | 权限白名单拒绝 | testing-acceptance-adversary |
| 污染标记注入 | P1 | closed | 污染扫描拒绝 | testing-acceptance-adversary |
| 预算耗尽静默丢决策 | P1 | closed | 必填 handoff 超预算拒绝 | testing-acceptance-adversary |
| 未授权写路径 | P0 | closed | worker write manifest；既有测试 | testing-acceptance-adversary |
