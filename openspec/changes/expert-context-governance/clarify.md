# Clarify: expert-context-governance

**Change**: `expert-context-governance`
**Owner**: `product-manager`
**状态**: `dor-ready`

## 0. 需求画像

| 字段 | 值 |
|------|-----|
| 需求类型 | enhancement |
| 变更面 | auth, integration, async |
| 风险等级 | high |
| 未知度 | low |
| 必答维度 | 1,4,6,7,9,10 |
| 可 N/A 维度及理由 | 3 交互与 UX: 无 UI；2 领域数据模型: 无数据迁移 |
| 本轮问题预算 | 10 |
| 停止条件 | 高风险决策全部关闭或升级 blocked |

## 0′. 方向锚

| 项 | 内容 | 来源（用户/假设） |
|----|------|-------------------|
| 谁 + 场景 | 主 Agent 在多专家流水线中派发/评审/重试 | 用户 |
| 成功标准（可度量） | 决策跨专家到达、私有历史不泄漏、评审 FRESH、同专家可恢复 | 用户 |
| 非目标 | 跨机器 Session、人类评审替代、IoT | 用户 |
| 硬约束 | 复用 context-manifest/rules_pack/workpad/task-graph/Cline Runtime | 用户 |

## 0″. 意图理解卡（Intent Preflight）

| 项 | 内容 | 来源/状态 | 证据 / 去向 |
|----|------|-----------|-------------|
| INT-1 用户目标 / 业务结果 | 专家级上下文继承、传递与隔离治理 | 用户确认 | REQ-1..REQ-10 |
| 用户 / 角色 | 架构师/实现专家/评审专家/测试一体化 | 用户确认 | execution-contract |
| 核心流程与范围 | Phase 0–5 的上下文装配、交接、评审、恢复 | 用户确认 | design.md |
| 明确约束 | 复用现有 context-manifest/rules_pack/workpad/task-graph/Cline Runtime | 用户确认 | proposal.md |
| 非目标（不擅自扩展） | 跨机器 Session、IoT、人类评审替代 | 用户确认 | proposal.md |
| 已确认事实 | context.py 无策略/Session；worker 有 snapshot/restore；handoff 缺结构化字段 | 仓库事实 | docs/ext/context-governance.md §1 |
| Agent 推断（待验证） | Token 预算按字节近似可满足 60k/80k 预算 | Agent 推断 | test_context_governance budget |
| 待确认假设 | 评审默认 FRESH；Session 本机保存即可 | 假设 | assumptions.md A1/A2 |
| 未决决策 | 无（已核对：open-questions.md 无未决） | N/A | open-questions.md |
| 风险：接口 / 数据 / 安全 / 权限 / 性能 / 并发·分布式 / 故障恢复 | 接口 是（可选协议字段）；数据 否；安全 是；权限 是；性能 是（预算）；并发 否；故障恢复 是 | risk-profile | risk-profile.md |
| 验收条件 | 四策略/完整性/污染/越权/FRESH/恢复/真实多 Agent | 用户确认 | specs/、acceptance-samples.md |
| 测试维度 | normal、exception、boundary、extreme；distributed N/A | 用户确认 | test-strategy.md |
| 风险档位与证据 | high；authz/security 硬信号 | risk-profile | risk-profile.md |

**提问记录（只列会改变结果的）**

| Q-id | 问题（一次一个） | 会改变什么 | 不同答案的后果 | 状态 |
|------|------------------|-----------|----------------|------|
| Q1 | 跨专家默认是否传完整会话？ | security/acceptance | 传会话⇒泄漏风险；只传结构化⇒符合需求 | 已答：只传结构化 |

## 1. 需求对象卡

| 字段 | 内容 |
|------|------|
| 角色 | 架构师、实现专家、评审专家、测试一体化、主 Agent |
| 任务/旅程 | 派发 → 交接 → 下游实现 → 评审 → 重试/恢复 |
| 数据与实体 | task-graph、handoff、session、provenance |
| 接口/集成 | worker protocol context 字段 |
| 质量属性 | 隔离、完整性、可追溯、预算 |
| 约束 | 复用既有实现；不改上游技能正文 |
| 未知 | 无（已核对 open-questions.md） |

## 1′. 需求条目

| REQ-ID | 需求陈述 | 来源（用户/推断/假设） | 优先级 | 验收信号 | 状态 |
|--------|----------|------------------------|--------|----------|------|
| REQ-1 | 支持四种上下文继承策略 | 用户 | P0 | 策略选择/执行测试 | open |
| REQ-2 | 跨专家只传结构化产物/决策/依据/约束/依赖/验收 | 用户 | P0 | 下游 prompt 含 D1/约束/验收且无 session | open |
| REQ-3 | handoff 完整性，缺失即拒绝 | 用户 | P0 | 缺字段负样本被拒 | open |
| REQ-4 | Phase 2/4/独立评审 FRESH | 用户 | P0 | 评审无 handoff/session/私有标记 | open |
| REQ-5 | 同专家恢复校验五项 | 用户 | P0 | 匹配成功、错配拒绝 | open |
| REQ-6 | 动态装配（角色/阶段/依赖/权限/预算） | 用户 | P0 | 权限/预算测试 | open |
| REQ-7 | provenance 来源/版本/哈希/策略/父子/会话/Token | 用户 | P0 | provenance 必填字段 | open |
| REQ-8 | 完整性/污染/越权检测非提示词 | 用户 | P0 | 污染/越权拒绝 | open |
| REQ-9 | 真实多 Agent 正反向 | 用户 | P0 | E2E PASS | open |
| REQ-10 | 五项闭环 | 用户 | P0 | 机制说明 §6 | open |

## 2. 覆盖网格

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | 四策略与交接行为 | 必答 | Clear | spec R1–R2；AS-CTX-1/2 |
| 2 | 领域与数据模型 | session/handoff/provenance 实体 | 条件 | Clear | design Seam；无迁移 |
| 3 | 交互与 UX 流程 | 无 UI | N/A | Clear | N/A: 无 UI |
| 4 | 非功能质量属性 | 隔离/预算/可追溯 | 条件 | Clear | architecture-fitness §2 |
| 5 | 集成与外部依赖 | worker protocol | 条件 | Clear | protocol 测试 |
| 6 | 边界与失败处理 | 缺字段/污染/错配/越权 | 必答 | Clear | acceptance-attack-list |
| 7 | 约束与权衡 | 复用/不改技能正文 | 必答 | Clear | proposal 范围 |
| 8 | 术语与一致性 | 四策略术语 | 条件 | Clear | docs/ext/context-governance.md |
| 9 | 完成信号 | 测试/E2E/五项闭环 | 必答 | Clear | coverage-matrix |
| 10 | 占位符/模糊表述 | 无待填 | 必答 | Clear | 已扫描本文件 |

## 2′. 歧义扫描

| # | 歧义类 | 候选缺口 | 为何两者都合理 | 变成例子（WHEN…THEN…） | 处置 |
|---|--------|----------|----------------|------------------------|------|
| 1 | 术语 | “上下文”指消息还是会话 | 两者都常被叫上下文 | WHEN 跨专家 THEN 只传结构化 handoff | 接受：docs 定义 |
| 2 | 边界 | 同专家重试是否算跨专家 | 任务相同但 attempt 不同 | WHEN 同 task/owner THEN 允许 SESSION_RESUME | REQ-5 |
| 3 | 所有权 | session 存 workpad 还是运行目录 | 都可追溯 | WHEN 保存 session THEN 运行目录私有，不进 workpad | D5 |
| 4 | 失败语义 | handoff 缺失是 NE 还是拒绝 | 环境缺失与内容缺失不同 | WHEN handoff 缺 decisions THEN 拒绝 | REQ-3 |

## 2″. 示例映射

| 规则 ID | 规则（一句话） | 例子（WHEN…THEN…） | 待决问题 | 落到 |
|---------|----------------|-------------------|----------|------|
| REQ-2 | 跨专家只传结构化交接 | WHEN T01 完成 THEN T02 看到 D1/约束/验收，看不到 T01 会话 | 无 | AS-CTX-2 |
| REQ-4 | 评审全新上下文 | WHEN 进入评审 THEN 无 handoff/session | 无 | AS-CTX-7 |
| REQ-5 | 同专家恢复校验 | WHEN 同 task/owner 且五项匹配 THEN 恢复 | 无 | AS-CTX-3 |
| REQ-8 | 非提示词隔离 | WHEN 注入污染标记 THEN 拒绝 | 无 | AS-CTX-8 |
| REQ-9 | 真实多 Agent | WHEN 真实模型跑 T02/T03 THEN 决策到达且无泄漏 | 无 | AS-CTX-5 |

## 3. 问题卡

| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 | 默认假设 | 优先级 |
|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|----------|--------|
| Q1 | 跨专家是否传完整会话？ | 隔离策略 | spec/design | 5 | 2 | 10 | 传会话⇒泄漏 | 只传结构化⇒安全 | 只传结构化 | 用户明确 | 无（Q1 已答） | P0 |

## 4. 假设

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 评审默认 FRESH | 需求 4 | 评审可能继承历史 | 策略测试 | architect | validated | 本 change |
| A2 | Session 本机保存即可 | 需求 5 未要求跨机 | 恢复范围受限 | docs 已知边界 | architect | validated | 本 change |
| A3 | 字节近似预算足够 | 现有 token 估算 | 预算失真 | 预算测试 | backend | validated | 本 change |
| A4 | task-graph 新字段可选 | 兼容性 | 旧 change 受影响 | schema/回归测试 | backend | validated | 本 change |

## 5. 决策账本

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |
|----|------|------|------|----------|------|
| D1 | 默认策略 | ARTIFACT_ONLY；Phase2/4/评审 FRESH | 用户 | spec/design | decided |
| D2 | handoff 字段 | 七字段必填 | 用户 | spec/schema | decided |
| D3 | Session 位置 | 运行目录私有 | 用户 | design/session | decided |
| D4 | 隔离实施 | 控制器+worker 双重 | 用户 | spec/design | decided |
| D5 | 策略格式 | JSON | 仓库约束 | design | decided |
| D6 | 范围外 | 跨机器/IoT | 用户 | spec | decided |

## 6. DoR

- [x] 网格无未处置 Missing
- [x] 高影响问题已关闭
- [x] 假设有影响与验证
- [x] 验收可测
- [x] 非目标明确
- [x] 决策账本可追溯
- [x] 需求画像已定
- [x] REQ 条目已编号

## 7. 问题召回双统计

| 指标 | 计数 | 清单（可写「无」） |
|------|------|-------------------|
| 漏问 | 0（已核对） | 无 |
| 加戏 | 0（已核对） | 无 |
