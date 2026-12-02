# 需求拆解文档: expert-context-governance

**需求源模式**: B（会话归档：用户 2026-11-30 任务；10 条要求 + 交接包 01–04）
**知识库索引**: CONTEXT.md + openspec/specs/ + docs/adr/ + docs/ext/context-governance.md

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 |
|----|--------|------|--------|
| BP1 | 跨专家交接 | 只传结构化产物/决策/依据/约束/依赖/验收 | P0 |
| BP2 | 独立评审 | Phase2/4 与独立任务评审使用全新上下文 | P0 |
| BP3 | 同专家恢复 | 重试/断点恢复继承自身 Session，校验五项 | P0 |
| BP4 | 可追溯与防泄漏 | provenance/污染/越权检测 | P0 |

## 2. 跨能力业务交互（强制）

| ID | WHEN（源事件/条件） | THEN（目标动作） | 源能力 | 目标能力 | 失败策略 | 证据/备注 |
|----|---------------------|------------------|--------|----------|----------|----------|
| IX1 | 实现专家完成任务并交接 | 下游只收到结构化 handoff | Cline Runtime | 上下文治理 | 缺字段⇒拒绝派发 | REQ-2/REQ-3 |
| IX2 | 进入 Phase 2/4 或独立评审 | 评审获得全新上下文 | 阶段状态机 | 上下文治理 | 携带 session⇒拒绝 | REQ-4 |
| IX3 | 同专家重试/断点恢复 | 校验五项后恢复自身 Session | 调度/恢复 | Session 管理 | 错配⇒拒绝且不调用 worker | REQ-5 |
| IX4 | 任意装配 | 记录 provenance 并检测污染/越权 | 上下文治理 | 审计/证据 | 污染/越权⇒拒绝 | REQ-7/REQ-8 |

## 3. 接口清单

| 接口 | 生产者 | 消费者 | 备注 |
|------|--------|--------|------|
| worker protocol context 字段 | 控制器 | worker | 可选；FRESH/ARTIFACT_ONLY 不带 messages |
| task-graph handoff.context | 上游任务 | 下游任务 | 七字段必填 |
| Session 记录 | 控制器 | 同 task/owner 重试 | 私有目录，不进证据 |
| provenance | 上下文治理 | 候选/审计 | 来源哈希/策略/父子/Token |

## 4. 业务约束

- workpad 是唯一业务状态源；session/provenance 是执行元数据。
- 不得修改上游技能正文。
- 评审不得继承实现者历史/中间推理/其他评审草稿。

## 5. 风险点

| 风险 | 影响 | 缓解 |
|------|------|------|
| 私有上下文泄漏 | 评审失真/安全 | 控制器+worker 强制隔离 |
| 交接丢失决策 | 下游返工 | 七字段完整性与拒绝 |
| Session 错配 | 恢复错误 | 五项校验 |
| 预算耗尽丢决策 | 验收失真 | 必填超预算拒绝 |

## 6. Non-Goals（可选）

- 跨机器 Session 迁移。
- IoT 真实业务。
- 人类评审会话替代。

## 7. 业务落地映射（强制）

### 映射表

| ID | 业务结果 | 方案机制（如何支撑） | VM/样本映射 |
|----|----------|----------------------|------------|
| BL1 | 下游获得必要决策 | handoff.context + ARTIFACT_ONLY | V1-R2-1/AS-CTX-2 |
| BL2 | 评审独立 | FRESH_CONTEXT 拒绝 handoff/session | V1-R4-1/AS-CTX-7 |
| BL3 | 同专家可恢复 | SessionStore 五项校验 | V1-R5-1/AS-CTX-3 |
| BL4 | 不泄漏/可追溯 | 污染/越权检测 + provenance | V1-R8-1/V1-R7-1 |

## 8. 必填澄清维度（Phase 0）

| 维度 | 结论 / 处置 | 证据落点 |
|------|-------------|----------|
| 业务解释歧义 | 已扫描 4 类 | clarify §2′ |
| 意图理解 | 已填意图卡 | clarify §0″ / requirement-trace §0 |
| 风险与未知 | high；无未决 | risk-profile/open-questions |
| 验收与测试维度 | 已列 | test-strategy/acceptance-samples |
