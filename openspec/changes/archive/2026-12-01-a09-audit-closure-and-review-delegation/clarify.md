# Clarify: a09-audit-closure-and-review-delegation

**Change**: `a09-audit-closure-and-review-delegation`
**Owner**: `product-manager`
**状态**: `dor-ready`

## 0. 需求画像

| 字段 | 值 |
|------|-----|
| 需求类型 | enhancement |
| 变更面 | auth, data, integration, perf |
| 风险等级 | high |
| 未知度 | medium |
| 必答维度 | 功能范围与行为, 非功能质量属性, 边界与失败处理, 完成信号 |
| 可 N/A 维度及理由 | 交互与 UX 流程: CLI 无 UI |
| 本轮问题预算 | 5 |
| 停止条件 | A09 闭环路径明确 |

## 0′. 方向锚

| 项 | 内容 | 来源 |
|----|------|------|
| 谁 + 场景 | 验收者在归档 change 上复核 A09 | 用户 |
| 成功标准 | A09 有可复算签名决策、证据对账、归档校验与独立复核 | 用户 |
| 非目标 | 不修改旧归档 evidence；不伪造全新会话 | 用户 |
| 硬约束 | 外部身份验证 + 无记忆子代理授权 | 用户 |

## 0″. 意图理解卡

| 项 | 内容 | 来源/状态 | 证据/去向 |
|----|------|-----------|-----------|
| INT-1 用户目标 | 让 A09 审计/评审可成立 | 用户确认 | REQ-1..5 |
| 用户/角色 | 验收者/审核者 | 用户确认 | A09 复核 |
| 核心流程与范围 | 签名迁移 → 对账 → 授权 → 归档校验 → 独立复审 | 用户确认 | design |
| 明确约束 | 外部身份验证、无记忆子代理、旧归档不改 | 用户确认 | decision matrix |
| 非目标 | IoT、全新宿主会话伪造 | 用户确认 | proposal |
| 已确认事实 | 旧 store 未签名、verify all 不覆盖归档 | 仓库事实 | 命令输出 |
| Agent 推断 | 迁移后带 key verify 可过 | Agent 推断 | T01 测试 |
| 待确认假设 | A-1: 外部 OS 用户可作为本次简单身份 | 假设 | assumptions.md |
| 未决决策 | Q1: A09 是否接受无记忆子代理 | 用户已答 | dec-e1b38 |
| 风险 | 安全/权限/数据/故障恢复均为是；证据签名与身份边界 | 仓库事实 | risk-profile.md |
| 验收条件 | `decision_ctl verify` 带 key true；`verify.py archive` PASS；A09 报告 PASS | 用户确认 | AS/A09 |
| 测试维度 | normal/exception/boundary/failure | 仓库事实 | test-strategy.md |
| 风险档位 | high；签名为硬信号 | 仓库事实 | risk-profile.md |

**提问记录**

| Q-id | 问题 | 会改变什么 | 不同答案后果 | 状态 |
|------|------|------------|--------------|------|
| Q1 | 是否允许无记忆子代理执行 A09 | acceptance | 拒绝则保持 NE | 已答 |

## 1. 需求对象卡

| 字段 | 内容 |
|------|------|
| 角色 | 验收者 |
| 任务/旅程 | 归档 change 的 A09 审计 |
| 数据与实体 | decision store、evidence、baseline |
| 接口/集成 | decision_ctl、verify.py |
| 质量属性 | 可复算、可审计、fail-closed |
| 约束 | 不改旧归档、不伪造身份 |
| 未知 | 外部身份强度 |

## 1′. 需求条目

| REQ-ID | 需求陈述 | 来源 | 优先级 | 验收信号 | 状态 |
|--------|----------|------|--------|----------|------|
| REQ-1 | 旧 decision store 可用外部 key 重签并可验证 | 用户 | P0 | verify true | mapped |
| REQ-2 | 响应持久化 challenge 并可复核 | 用户 | P0 | 负向测试 | mapped |
| REQ-3 | 归档 change 有显式 verify 入口 | 用户 | P0 | archive PASS | mapped |
| REQ-4 | 无记忆子代理需 L3 用户授权与报告字段 | 用户 | P0 | decision + report | mapped |
| REQ-5 | 旧 NE 快照按 overlay 标历史，不改旧文件 | 用户 | P0 | 哈希匹配 | mapped |

## 2. 覆盖网格

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | A09 闭环范围 | 必答 | Clear | proposal |
| 2 | 领域与数据模型 | decision/evidence 实体 | 条件 | Clear | design |
| 3 | 交互与 UX 流程 | CLI 无 UI | N/A | Clear | N/A: CLI |
| 4 | 非功能质量属性 | 安全/可复算 | 必答 | Clear | test-strategy |
| 5 | 集成与外部依赖 | decision_ctl/verify | 条件 | Clear | design |
| 6 | 边界与失败处理 | 未签名/错 challenge/哈希不符 | 必答 | Clear | AS |
| 7 | 约束与权衡 | 不改旧归档 | 必答 | Clear | proposal |
| 8 | 术语与一致性 | 使用 glossary 术语 | 条件 | Clear | glossary |
| 9 | 完成信号 | A09 报告 PASS | 必答 | Clear | AS-A09 |
| 10 | 占位符/模糊表述 | 无占位 | 必答 | Clear | 检查 |

## 2′. 歧义扫描

| # | 歧义类 | 候选缺口 | 为何两者都合理 | 例子 | 处置 |
|---|--------|----------|----------------|------|------|
| 1 | 身份 | OS 用户 vs 全新会话 | 简单性与独立性 | WHEN 弹窗授权 THEN 子代理 | dec-e1b38 |
| 2 | 状态 | 旧 NE 快照 vs 签名基线 | 历史 vs 当前 | WHEN overlay THEN 旧文件历史 | overlay |
| 3 | 失败 | 未签名 store | 补签 vs 重建 | WHEN key THEN verify | T01 |
| 4 | 覆盖 | 归档不在 all | 新入口 vs 改 all | WHEN archive THEN PASS | verify archive |

## 2″. 示例映射

| 规则 ID | 规则 | 例子 | 待决问题 | 落到 |
|---------|------|------|----------|------|
| REQ-1 | 重签后可验证 | WHEN key THEN verify true | 无 | AS-1 |
| REQ-3 | 归档可复跑 | WHEN archive THEN PASS | 无 | AS-3 |

## 3. 问题卡

| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 | 默认假设（若用户不答） | 优先级 |
|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|------------------------|--------|
| Q1 | 是否允许无记忆子代理 | 审核方式 | proposal | 4 | 2 | 8 | 可继续审核 | 保持 NE | 批准 dec-e1b38 | 用户明确 | 无默认假设 | P0 |
| Q2 | 是否改写旧归档 | 证据策略 | evidence | 4 | 1 | 4 | 破坏 G5 | 旧文件不改 | 不改，overlay | 用户明确 | 无默认假设 | P0 |

## 6. DoR

- [x] 需求画像已定
- [x] REQ 条目已编号
- [x] 风险与假设已登记
- [x] 验收条件可判定
- [x] 范围与非目标明确
- [x] 依赖与外部输入明确
- [x] 术语与词汇表一致
- [x] 未知项已转问题/假设

## 5. 决策账本

| 决策 | 选择 | 依据 |
|------|------|------|
| 状态权威 | signed baseline + overlay | 方案 A |
| 身份 | OS 用户 command verifier | 用户要求简单 |
| 审核 | 无记忆子代理 | dec-e1b38 |
