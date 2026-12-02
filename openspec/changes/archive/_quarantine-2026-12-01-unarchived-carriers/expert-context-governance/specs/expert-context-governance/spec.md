# expert-context-governance

## Requirement

### R1 四种上下文继承策略

系统必须支持 ARTIFACT_ONLY、SESSION_RESUME、SELECTIVE_CONTEXT、FRESH_CONTEXT 四种策略，并按任务声明、阶段与角色选择。

### R2 跨专家默认只传结构化产物

跨专家默认只传递结构化研发产物、关键决策、决策依据、技术约束、任务依赖与验收契约；不得自动传递完整历史会话。

### R3 上游交接完整性

上游交接必须具备 artifacts、decisions、decision_basis、constraints、dependencies、acceptance、risks；缺失即拒绝派发，不得静默丢失。

### R4 评审全新上下文

Phase 2、Phase 4 与独立任务级评审必须使用全新上下文，不得继承实现者历史消息、中间推理、开发自评或其他评审专家草稿。

### R5 同专家 Session 恢复

同一专家的任务重试或断点恢复可以继承自身 Session，但必须校验任务身份、版本、输入哈希与门禁状态；不匹配即拒绝。

### R6 动态上下文装配

Context Assembler 必须根据专家角色、研发阶段、任务依赖、上下文权限与 Token 预算动态组装；预算不足时保留必填决策，必要时拒绝。

### R7 上下文溯源

系统必须记录上下文来源、产物版本、内容哈希、继承策略、父子任务关系、Session ID 与 Token 消耗。

### R8 完整性、污染与越权检测

系统必须实施上下文完整性校验、污染检测与越权读取检测，且不得仅依赖提示词实现隔离。

### R9 真实多 Agent 验证

必须提供真实多 Agent 正反向验证：必要决策跨专家传递、无关历史不泄漏、独立评审无法获得实现者私有上下文、同一专家能够合法恢复自身任务。

### R10 五项闭环验收

验收标准必须按产物、校验、门禁位置、双向样本、归属角色五项闭环登记。

## Validation Matrix

| 验证项 ID | 场景/输入 | 期望 | 方法 | 证据落点 | 分级 |
|---|---|---|---|---|---|
| V1-R1-1 | 阶段/角色/任务声明 | 选择对应策略 | 单元测试 | 上下文策略测试 | fatal |
| V1-R1-2 | 四种策略执行 | 各自行为符合定义 | 集成测试 | 上下文治理测试 | fatal |
| V1-R2-1 | 下游实现任务 | 决策/依据/约束/依赖/验收全部到达 | 集成测试 | 跨专家交接测试 | fatal |
| V1-R2-2 | ARTIFACT_ONLY | 不携带 session messages | 集成测试 | 无会话测试 | fatal |
| V1-R3-1 | handoff 缺 decisions/basis | 拒绝派发 | 单元测试 | 完整性测试 | fatal |
| V1-R4-1 | 评审 FRESH | 无 handoff/session/私有标记 | 单元+真实 E2E | 评审隔离测试 | fatal |
| V1-R4-2 | 污染标记注入 | 拒绝 | 单元测试 | 污染检测测试 | fatal |
| V1-R5-1 | 同任务/角色/版本/输入/门禁匹配 | 恢复 Session | 集成+真实 E2E | 恢复测试 | fatal |
| V1-R5-2 | 输入哈希错配 | 拒绝且不调用 worker | 真实 E2E | 错配拒绝测试 | fatal |
| V1-R6-1 | 角色越权来源 | 拒绝 | 单元测试 | 权限测试 | fatal |
| V1-R6-2 | 超预算且必填 handoff | 拒绝；可选层可裁剪 | 单元测试 | 预算测试 | fatal |
| V1-R7-1 | 任意策略 | provenance 必填字段与哈希存在 | 集成测试 | 溯源测试 | fatal |
| V1-R8-1 | worker 未列读/越权写 | 读为工具错误；写整单拒绝 | 协议测试 | worker 策略测试 | fatal |
| V1-R9-1 | 真实多 Agent | 决策传递、无泄漏、fresh 隔离、合法恢复 | 真实 E2E | 上下文 E2E 证据 | fatal |
| V1-R10-1 | 五项闭环 | 五项均有落点 | 文档核对 | 机制说明 | fatal |

## Definition of Done

- [x] 四策略实现且策略选择有测试。
- [x] handoff 七字段完整性与缺失拒绝有测试。
- [x] Phase 2/4/独立评审 FRESH_CONTEXT 强制，且无 handoff/session。
- [x] SESSION_RESUME 五项校验与错配拒绝有测试。
- [x] 动态装配覆盖角色/阶段/依赖/权限/预算。
- [x] provenance 记录来源/版本/哈希/策略/父子/会话/Token。
- [x] 污染与越权检测在控制器/worker 强制执行，非提示词。
- [x] 真实多 Agent 正反向 E2E 通过并有证据。
- [x] 五项闭环写入机制说明。
- [x] 无密钥/敏感会话进入候选、证据或日志。
- [x] 每个验证项有 G-/B- 成对样本；边界类覆盖差集为空。
- [x] 全部 fatal 验证项通过；advisory 项记录结论。

## Test Strategy

### 双向样本

| 验证项 | 必过样本（G-） | 必失败样本（B-） | 层级 |
|---|---|---|---|
| V1-R2-1 | 下游收到 D1/约束/验收 | 下游收到私有标记 | L2 |
| V1-R3-1 | 完整 handoff 通过 | 缺 decisions 被拒 | L1 |
| V1-R4-1 | FRESH 评审只含 specs/design | FRESH 携带 session 被拒 | L2 |
| V1-R5-1 | 匹配 session 恢复 | 错配 input hash 被拒 | L2 |
| V1-R6-1 | reviewer 读 specs | reviewer 读 codegraph 被拒 | L1 |
| V1-R8-1 | 清单内读/写成功 | 清单外读/越权写被拒 | L1 |
| V1-R9-1 | 真实 E2E 全通过 | 私有标记出现在 T02/T03 | L3 |
