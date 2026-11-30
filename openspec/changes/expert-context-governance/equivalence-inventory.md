# Equivalence Inventory: expert-context-governance

| 类 | 取值 | 样本 |
|---|---|---|
| 策略 | ARTIFACT_ONLY / SESSION_RESUME / SELECTIVE_CONTEXT / FRESH_CONTEXT | AS-CTX-1 |
| 角色 | 实现者（backend/frontend）、评审者（code-reviewer）、PM、对抗者 | AS-CTX-2/7 |
| handoff 字段 | artifacts/decisions/decision_basis/constraints/dependencies/acceptance/risks | AS-CTX-2/6 |
| Session 校验 | task_id/owner/task_version/input_hash/gate_hash | AS-CTX-3/10 |
| 来源权限 | allowed / forbidden / undeclared | AS-CTX-9 |
| 预算 | 充足 / 可裁剪 / 必填超限 | AS-CTX-4 |
| 污染标记 | 无 / [[IMPLEMENTER-PRIVATE]] / [[REVIEWER-DRAFT]] / [[SELF-ASSESSMENT]] | AS-CTX-8 |
