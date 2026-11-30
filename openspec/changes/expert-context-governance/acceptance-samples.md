# Acceptance Samples: expert-context-governance

| AS-ID | 类型 | 场景 | 输入 | 期望 |
|---|---|---|---|---|
| AS-CTX-1 | positive | 四策略选择 | phase/role/retry/task 声明 | 返回 ARTIFACT_ONLY / SESSION_RESUME / SELECTIVE_CONTEXT / FRESH_CONTEXT |
| AS-CTX-2 | positive | 跨专家 handoff | 上游 decisions/basis/constraints/acceptance/risks | 下游 prompt 全部包含，且无 session messages |
| AS-CTX-3 | positive | 同专家恢复 | 匹配 task/owner/version/input/gate 的 session | 恢复 messages，provenance session_id 一致 |
| AS-CTX-4 | positive | 动态预算 | 超大可选 evidence | 丢弃可选层，保留 handoff，provenance truncated=true |
| AS-CTX-5 | positive | 真实多 Agent | 真实模型 T00/T02/T03 | 决策跨专家；私有标记不泄漏；FRESH 隔离；resume 成功 |
| AS-CTX-6 | negative | 缺 decisions/basis | handoff 缺字段 | 拒绝派发 |
| AS-CTX-7 | negative | 评审继承 session | FRESH + session_record | 拒绝 |
| AS-CTX-8 | negative | 污染标记 | specs 含 [[REVIEWER-DRAFT]] | 拒绝 |
| AS-CTX-9 | negative | 越权来源 | reviewer 选择 codegraph | 拒绝 |
| AS-CTX-10 | negative | session 错配 | input hash 不同 | 拒绝且 worker 未被调用 |
