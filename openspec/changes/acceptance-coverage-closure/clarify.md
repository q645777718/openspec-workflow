# Clarify: acceptance-coverage-closure

**Change**: `acceptance-coverage-closure`
**Owner**: `product-manager`
**状态**: `dor-ready`

## 0. 需求画像

| 字段 | 值 |
|------|-----|
| 需求类型 | enhancement |
| 变更面 | integration |
| 风险等级 | medium |
| 未知度 | low |
| 必答维度 | 功能范围与行为, 边界与失败处理, 完成信号, 集成与外部依赖 |
| 可 N/A 维度及理由 | 交互与 UX 流程: 无 UI；领域与数据模型: 无业务实体 |
| 本轮问题预算 | 4 |
| 停止条件 | S1–S7 可复跑且正式入口接线 |

## 0′. 方向锚

| 项 | 内容 | 来源 |
|----|------|------|
| 谁 + 场景 | 主 Agent 经 `/sdd` 宣布完成前 | 用户确认 |
| 成功标准 | S1–S7 全过；缺项不得全过 | 用户确认 |
| 非目标 | 新专家/E2E 默认/宿主账单；修第一项 ledger | 用户确认 |
| 硬约束 | 不降门禁、不自填 verified、不伪造审批 | 用户确认 |

## 0″. 意图理解卡（Intent Preflight）

| 项 | 内容 | 来源/状态 | 证据 / 去向 |
|----|------|-----------|-------------|
| INT-1 用户目标 / 业务结果 | 完成前按已确认标准逐项核证据并只派缺项 | 用户确认 | 本 change |
| 用户 / 角色 | 工作流使用者 / 主 Agent | 用户确认 | — |
| 核心流程与范围 | 五项行为 + S1–S7 | 用户确认 | proposal |
| 明确约束 | 复用 VM/追踪/票/证据/完成入口 | 用户确认 | design |
| 非目标（不擅自扩展） | 见提案 Non-Goals | 用户确认 | proposal |
| 已确认事实 | 基线 HEAD=`d4a6e65`；审批 READY fallback | 仓库事实 | git / approval-profile |
| Agent 推断（待验证） | 历史 Matrix-only change 宜 opt-in 以免误伤 | Agent 推断 | design D1 |
| 待确认假设 | 无（已核对：本轮指令已闭合范围） | 假设 | assumptions.md |
| 未决决策 | 无（已核对：用户指令含 S1–S7 与五项行为） | N/A | open-questions.md |
| 风险：接口 / 数据 / 安全 / 权限 / 性能 / 并发·分布式 / 故障恢复 | 假绿残留 / 历史 change 误伤（已用 opt-in） | risk-profile | risk-profile.md |
| 验收条件 | S1–S7 | 用户确认 | specs VM |
| 测试维度 | normal / exception / boundary | 用户确认 | test-strategy.md |
| 风险档位与证据 | standard | risk-profile | risk-profile.md |

## 1′. 需求条目

| REQ-ID | 需求陈述 | 来源 | 优先级 | 验收信号 | 状态 |
|--------|----------|------|--------|----------|------|
| REQ-1 | 从已确认标准确定验收范围 | 用户确认 | P0 | V-R1-1 | mapped |
| REQ-2 | 每项结论有足以证明的证据 | 用户确认 | P0 | V-R2-* | mapped |
| REQ-3 | 接到真正完成入口 | 用户确认 | P0 | V-R3-1 | mapped |
| REQ-4 | 只返工缺口项 | 用户确认 | P0 | V-R4-* | mapped |
| REQ-5 | 干净 checkout 可复跑 | 用户确认 | P0 | V-R5-1 | mapped |

## 覆盖网格

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | 五项行为 + S1–S7 | 必答 | Clear | proposal §1–5 |
| 2 | 领域与数据模型 | 无业务实体 | N/A | Clear | N/A: 工作流语义 |
| 3 | 交互与 UX 流程 | 无 UI | N/A | Clear | N/A: 无交互面 |
| 4 | 非功能质量属性 | 可复跑 / 无假绿 | 条件 | Clear | QAS in design |
| 5 | 集成与外部依赖 | flow_gate / verify 接线 | 必答 | Clear | accept-coverage |
| 6 | 边界与失败处理 | 入口错配 / 冲突码 / 连续链 | 必答 | Clear | S2–S4 |
| 7 | 约束与权衡 | 不降门禁；opt-in 保护历史 | 必答 | Clear | proposal §3 |
| 8 | 术语与一致性 | pass/fail/not_evaluated/na | 条件 | Clear | glossary |
| 9 | 完成信号 | S1–S7 + accept 退出 0 | 必答 | Clear | DoD |
| 10 | 占位符/模糊表述 | 交付物无待填占位 | 必答 | Clear | 本轮补齐 |

## 2′. 歧义扫描

> N/A: 未知度 low；关键歧义已由用户指令闭合（S1–S7 固定）。

## 2″. 示例映射

| 规则 ID | 规则（一句话） | 例子（WHEN…THEN…） | 待决问题 | 落到 |
|---------|----------------|-------------------|----------|------|
| REQ-1 | 缺一项证据不得全过 | WHEN 三条只给两条 THEN overall≠pass 且第三项 blocker | 无 | V-R1-1 |
| REQ-2 | 库测不得冒充 CLI | WHEN 仅 library 证据 THEN not_evaluated | 无 | V-R2-1 |
| REQ-4 | 重复检查不重复开票 | WHEN 连跑两次缺 C THEN 仍一张补验票 | 无 | V-R4-1 |

## 3. 问题卡

| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 | 默认假设（若用户不答） | 优先级 |
|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|------------------------|--------|
| Q1 | 历史 Matrix-only change 是否强制阻断 done？ | opt-in 策略 | flow_gate | 4 | 2 | 8 | 全部历史 change 立刻失败 | 新 change / 显式台账才阻断 | 选 B：opt-in | 用户明确 | opt-in | P0 |

## 4. 假设索引

见 `assumptions.md`。

## 5. 决策账本

> 校验器按六列读取：ID / 决策 / 结论 / 来源 / 影响产物 / 状态。

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 | boundary |
|----|------|------|------|----------|------|----------|
| D1 | 完成入口策略 | accept-coverage 强制；done opt-in（登记:用户确认） | 用户明确 | spec/test | decided | N/A |
| D2 | 状态词 | 复用 pass/fail/not_evaluated/na（登记:用户确认） | 用户明确 | spec/design | decided | N/A |
| D3 | 第一项 ledger 遗留 | 不修、不阻塞本项（登记:用户确认） | 用户明确 | ops/test | decided | N/A |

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
