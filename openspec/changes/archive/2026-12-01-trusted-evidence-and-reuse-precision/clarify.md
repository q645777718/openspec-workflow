# Clarify: trusted-evidence-and-reuse-precision

## 0″. 意图理解卡（Intent Preflight）

| 项 | 内容 | 来源/状态 | 证据 / 去向 |
|----|------|-----------|-------------|
| INT-1 用户目标 / 业务结果 | 关闭独立验收确认的三项缺陷：NEW 查询证据可伪造、普通 change 可自声明 legacy 关闭强制能力、同名方法声明被误判为复用 | 用户确认 | 本文 §1′ REQ-T1..T3 |
| 用户 / 角色 | 流水线维护者、独立验收 Agent、普通 change 作者 | 仓库事实 | 仓库角色定义 |
| 核心流程与范围 | 复用分析/候选应用校验、能力策略解析、Phase 0–5 门禁入口 | 仓库事实 | requirement-trace.md |
| 明确约束 | 只改解决三项缺陷所需的代码/测试/活动证据；不改归档原件与 A01–A12；不伪造 Commit/Mock/审批；保留合法历史兼容 | 用户确认 | 本文件、assumptions.md |
| 非目标（不擅自扩展） | 不新增专家/架构；不重写上游技能正文；不删除 legacy 支持；不把同机同权限剩余风险宣称为已消除 | 用户确认 | proposal.md §4 |
| 已确认事实 | 三项缺陷均可在当前源码复现；`verify_applied` 已接在候选应用与 codebase-aware 门禁；归档 change 已冻结 | 仓库事实 | evidence/defect-closure-report.md |
| Agent 推断（待验证） | 可信存储应放在被分析项目内、以 HMAC 绑定；legacy 授权应放仓库级签名登记 | Agent 推断 | 已由 design/ADR 落地并测试 |
| 待确认假设 | 当前仓库不存在真实 legacy change（检索为空） | 假设 | openspec/legacy-registry.json（空登记） |
| 未决决策 | 无（三项修复方案已在 design 中裁决） | N/A | open-questions.md |
| 风险：接口 / 数据 / 安全 / 权限 / 性能 / 并发·分布式 / 故障恢复 | 安全：是；兼容：是；数据迁移：是（能力语义）；性能：否；并发：否（单进程 + 文件锁）；故障恢复：是 | risk-profile | risk-profile.md |
| 验收条件 | 三个反向样本被拒、三个合法正向样本通过、定向 + 回归测试通过 | 用户确认 | acceptance-samples.md |
| 测试维度 | normal / exception / boundary / extreme / distributed（distributed=N/A） | 假设 | test-strategy.md |
| 风险档位与证据 | `high`（硬信号 authz/security/public-api-compat/data-migration 命中） | risk-profile | risk-profile.md |

## 1′. 需求条目

| REQ-ID | 需求陈述 | 来源 | 优先级 | 验收信号 | 状态 |
|---|---|---|---|---|---|
| REQ-T1 | NEW 决策只能引用由执行层写入、带不可预测 query_id、签名且与项目/工作区/指纹/change/task 绑定的可信查询记录；分析 JSON 中的字段与 `trust/source/executed` 不构成信任 | 用户 | P0 | 11 类反向样本被拒；4 类正向样本通过 | open |
| REQ-T2 | 历史兼容能力例外只能由仓库级、HMAC 签名、按 change/工作区/能力子集登记的权威登记授权；自声明 `.openspec.yaml` 不得关闭任何强制能力 | 用户 | P0 | 8 类反向样本被拒；4 类正向样本通过 | open |
| REQ-T3 | 复用校验必须区分声明/类型/构造/调用/类型引用/注入/继承/组合；声明、局部变量、字符串、注释、未使用 import、测试说明不得作为复用证据；不可判定时保守拒绝或要求人工复核 | 用户 | P0 | 10 类反向样本被拒；6 类正向样本通过 | open |
| REQ-T4 | 三项修复必须在真实主流程入口生效（flow_gate、verify、workflow_ctl、Phase/Worker/Resume），并保持既有预算/审批/审计/隔离行为不回退 | 用户 | P0 | 入口测试 + 全量回归 | open |

## 2. 覆盖网格

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | 三项缺陷的正反行为 | 必答 | Clear | acceptance-samples.md |
| 2 | 领域与数据模型 | 签名记录/登记条目字段与绑定 | 必答 | Clear | design.md §7/§8 |
| 3 | 交互与 UX 流程 | 无 UI；仅 Agent/CI 行为 | N/A | Clear | N/A: 无交互变更 |
| 4 | 非功能质量属性 | 安全、契约、故障注入 | 必答 | Clear | test-strategy.md §4 |
| 5 | 集成与外部依赖 | 三入口接线 | 必答 | Clear | architecture-fitness.md §3 |
| 6 | 边界与失败处理 | 缺失/损坏/过期/旧指纹/歧义 | 必答 | Clear | test-strategy.md §4′ |
| 7 | 约束与权衡 | 最小修复 vs 独立服务 | 必答 | Clear | selection-matrix.md |
| 8 | 术语与一致性 | 使用既有 glossary 术语 | 必答 | Clear | architecture.md §4 |
| 9 | 完成信号 | 正反样本 + 回归 + 证据 | 必答 | Clear | evidence/test-results.md |
| 10 | 占位符/模糊表述 | 无待填占位 | 必答 | Clear | 本 change 文档扫描 |

## 3. 问题卡

无待澄清问题。理由：三项缺陷的范围、拒绝行为与正向行为已由用户指令逐条冻结；仓库事实（无真实 legacy change、单进程 CLI）可自行核对；无高风险未知项。

## 4. 业务点与流程

- 设计阶段：执行两种独立真实搜索并写签名记录。
- 实现阶段：候选文本按引用证据校验；候选应用前回读记录。
- 门禁阶段：能力解析只认签名登记。

## 5. 假设

见 `assumptions.md`（8 列完整表）。

## 6. 决策账本

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |
|----|------|------|------|----------|------|
| D1 | 信任来源 | 执行层签名记录，而非分析 JSON 字段 | 用户指令 §缺陷一 + 归档 F2 | spec、design、test | decided |
| D2 | legacy 授权 | 仓库级签名登记，而非 change 自声明 | 用户指令 §缺陷二 + 归档 F4 | spec、design、test | decided |
| D3 | 引用判定 | 可解释引用证据，而非全文命中 | 用户指令 §缺陷三 + 归档 F3 | spec、design、test | decided |
| D4 | 入口接线 | 三个真实入口共用同一校验 | 用户指令 §四 | design、contract、test | decided |

## 7. DoR

- [x] 需求画像已定：REQ-T1..T4 与风险档位 high 已记录。
- [x] REQ 条目已编号：REQ-T1..T4 均有验收信号。
- [x] 关键决策已记录：D1–D4 状态 decided。
- [x] 假设有 Owner 与验证方式。
- [x] 开放问题已关闭或登记 N/A。
- [x] 覆盖网格十维齐备。
- [x] 风险档位与证据已记录。
- [x] 术语与一致性无冲突。
