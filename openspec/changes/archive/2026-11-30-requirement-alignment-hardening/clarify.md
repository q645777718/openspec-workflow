# Clarify: requirement-alignment-hardening

## 0. 需求画像

| 字段 | 值 |
|------|-----|
| 需求类型 | enhancement |
| 变更面 | integration, async, auth, data, UI |
| 风险等级 | high |
| 未知度 | medium |
| 必答维度 | 1,2,3,4,5,6,7,8,9,10 |
| 可 N/A 维度及理由 | 无 |
| 本轮问题预算 | 10 |
| 停止条件 | 阻塞性决策关闭或转 blocked |

## 0′. 方向锚

| 项 | 内容 | 来源 |
|----|------|------|
| 谁 + 场景 | 主 Agent/需求专家在 Phase 0 对存量项目做需求访谈与确认 | 用户 |
| 成功标准 | 无共识不进设计；伪造确认/跳阶段被拒；访谈可恢复 | 用户 |
| 非目标 | 重定义六阶段、伪造宿主、大样本统计 | 用户 |
| 硬约束 | 复用 flow_gate/decision/context；workpad 单状态源 | 用户 |

## 0″. 意图理解卡（Intent Preflight）

| 项 | 内容 | 来源/状态 | 证据/去向 |
|----|------|-----------|-----------|
| INT-1 用户目标 | 把需求对齐从“提示词”变成可恢复、可门禁的工程能力 | 用户确认 | REQ-RA-1..15 |
| 用户/角色 | 主 Agent、product-manager、裁判、人类审批者 | 仓库事实 | execution-contract |
| 核心流程 | 意图 → 访谈 → 对抗 → 共同理解 → G0 → 设计 | 用户确认 | proposal |
| 明确约束 | 复用现有 decision/flow_gate/context；不改上游技能正文 | 仓库事实 | proposal |
| 非目标 | 伪造宿主/E2E；固定问题数冒充质量 | 用户确认 | proposal |
| 已确认事实 | CB01–CB15 已完成；RA 主要靠提示词；仅 ZCode 有真实交互 | 仓库事实 | 归档 CB evidence |
| Agent 推断 | 访谈状态可复用 decision store/session resume | Agent 推断 | assumptions A1 |
| 待确认假设 | 多宿主环境不可得；A/B 预算可用当前模型 | 假设 | assumptions A2/A3 |
| 未决决策 | N/A（Q1–Q3 见 open-questions） | 未知 | open-questions |
| 风险 | 接口/数据/安全/权限/并发/用户交互 均 是 | risk-profile | risk-profile.md |
| 验收条件 | RA01–RA15 + 12 场景 + A/B + A01–A12 回归 | 用户确认 | requirement-trace |
| 测试维度 | normal/exception/boundary/extreme/distributed | Agent 推断 | test-strategy |
| 风险档位 | high | 证据 | risk-profile |

## 1′. 需求条目

| REQ-ID | 需求陈述 | 来源 | 优先级 | 验收信号 | 状态 |
|---|---|---|---|---|---|
| REQ-RA-1 | SDD 入口进入需求访谈，未确认不得进设计 | 用户 | P0 | 入口测试 | open |
| REQ-RA-2 | 访谈前使用项目知识/CodeGraph | 用户 | P0 | 查询证据 | open |
| REQ-RA-3 | 区分目标/方案/约束/事实/推断 | 用户 | P0 | 意图卡正反样本 | open |
| REQ-RA-4 | 发现隐含需求与跨业务联动 | 用户 | P0 | 跨能力表 | open |
| REQ-RA-5 | A/B/C/D 问题分类 | 用户 | P0 | ledger 分类 | open |
| REQ-RA-6 | 多轮访谈状态机（暂停/恢复/去重） | 用户 | P0 | 状态恢复测试 | open |
| REQ-RA-7 | 需求来源与假设台账 | 用户 | P0 | 来源枚举 | open |
| REQ-RA-8 | 独立需求对抗并回流阻塞项 | 用户 | P0 | 独立执行记录 | open |
| REQ-RA-9 | 核心决策走宿主原生交互 | 用户 | P0 | H 等级证据 | open |
| REQ-RA-10 | 共同理解摘要 + 真实确认 | 用户 | P0 | L3 hash-bound | open |
| REQ-RA-11 | G0 DoR 强化且不可绕过 | 用户 | P0 | 四入口负样本 | open |
| REQ-RA-12 | 需求变更失效链 | 用户 | P0 | 影响分析 | open |
| REQ-RA-13 | 需求知识按角色继承 | 用户 | P0 | context 测试 | open |
| REQ-RA-14 | 防伪造确认/跳阶段/Worker 绕过 | 用户 | P0 | 攻击样本 | open |
| REQ-RA-15 | 真实需求→代码闭环 | 用户 | P0 | E2E | open |

## 2. 覆盖网格

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | 访谈/状态机/台账/对抗/G0 | 必答 | Missing | 问题 Q1–Q3 |
| 2 | 领域与数据模型 | ledger/基线/版本 | 必答 | Missing | 假设 A1 |
| 3 | 交互与 UX 流程 | 宿主交互/暂停恢复 | 必答 | Partial | REQ-RA-9/10 |
| 4 | 非功能质量属性 | 不可绕过/恢复/预算 | 必答 | Partial | 复用 decision/context |
| 5 | 集成与外部依赖 | decision/context/宿主适配 | 必答 | Partial | 现有适配器 |
| 6 | 边界与失败处理 | 伪造/跳阶段/恢复绕过 | 必答 | Missing | 假设 A4 |
| 7 | 约束与权衡 | 不改上游技能/不重定义阶段 | 必答 | Clear | proposal |
| 8 | 术语与一致性 | ledger/DoR 术语入表 | 必答 | Partial | glossary 待补 |
| 9 | 完成信号 | RA01–15/12 场景/A-B | 必答 | Missing | 问题 Q2 |
| 10 | 占位符/模糊表述 | 无待填 | 必答 | Missing | 假设 A5 |

## 2′. 歧义扫描

| A-id | 模糊表述 | 两种解读 | 选定 | 依据 |
|---|---|---|---|---|
| AMB-1 | “真实宿主交互” | 所有 12 宿主 / 只对已安装宿主 | 只对已安装宿主，其余 NE | 指令 §十四 |
| AMB-2 | “一次性完成” | 一个 change / 多个 change | 本 change 只做 RA/A-B/回归 | 用户范围选择 |

## 2″. 示例映射

| 输入 | 期望 |
|---|---|
| “给告警加智能诊断” | 先查已有告警能力并访谈，不直接设计 |
| 手写 `user_confirmed: true` | G0 拒绝，无 response/trust 证据 |
| 跳过 G0 跑 Phase 3 | codebase-aware/G0 门禁拒绝 |

## 3. 问题卡

| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 | 默认假设 | 优先级 |
|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|----------|--------|
| Q1 | 多宿主实测范围？ | 验收环境 | test | 4 | 3 | 12 | 仅 ZCode，其余 NOT_EVALUATED | 另装宿主再测 | 仅 ZCode | 用户明确 | A2 | P0 |
| Q2 | A/B 样本规模？ | 评测口径 | test | 4 | 2 | 8 | 小样本只报观察值 | 扩大样本 | 小样本 | 用户明确 | A3 | P1 |
| Q3 | 访谈状态持久化位置？ | 数据模型 | design | 3 | 2 | 6 | 复用 decision/session | 新存储 | 复用 | Agent 推断 | A1 | P0 |

## 4. 假设

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 复用 decision store/session resume 存访谈状态 | 现有实现 | 需新存储 | 设计评审 | architect | open | 本 change |
| A2 | 仅 ZCode 可真实交互 | 环境 | 其余 NE | Q1 | testing | open | 本 change |
| A3 | A/B 小样本只报观察值 | 指令 | 不得统计结论 | Q2 | PM | open | 本 change |
| A4 | 伪造确认可被 decision gate 拒绝 | 现有 trust/hash | 需新校验 | 攻击测试 | architect | open | 本 change |
| A5 | 12 场景可复用现有 CLI | 现有脚本 | 需新 harness | 场景执行 | testing | open | 本 change |

## 5. 决策账本

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |
|----|------|------|------|----------|------|
| D1 | 访谈状态 | 复用 decision/session | Agent 推断 | design | open |
| D2 | 多宿主 | 仅 ZCode 实测 | 用户 | test | decided |
| D3 | A/B | 小样本观察 | 用户 | test | decided |
| D4 | G0 | 入口强制 | 用户 | contract | decided |

## 6. DoR

- [x] 网格无未处置 Missing（每项已指向问题/假设）
- [x] 高影响问题已关闭（Q1–Q3 已答）
- [x] 假设有影响与验证
- [x] 验收可测（RA/场景/A-B）
- [x] 非目标明确
- [x] 决策账本可追溯
- [x] 需求画像已定
- [x] REQ 条目已编号

## 7. 问题召回双统计

| 指标 | 计数 | 清单 |
|------|------|------|
| 漏问 | 0（已核对） | 无 |
| 加戏 | 0（已核对） | 无 |
