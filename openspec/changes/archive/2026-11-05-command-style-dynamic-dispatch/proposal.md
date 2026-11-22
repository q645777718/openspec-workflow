# Proposal: command-style-dynamic-dispatch

**Change**: `command-style-dynamic-dispatch`  
**范围权威**: Phase 0 共同理解（HITL `APPROVED`）+ [`requirements-decomposition.md`](requirements-decomposition.md) + `CONTEXT.md`  
**前置**: 交付链能力已归档；「按需」支援触发表仍散落在规则文档正文（工作区已有未提交的并入草稿，须经本 change 契约票正式落地并补齐校验器）

## 1. Problem Statement

编排主路径（阶段 → 主责专家）可接受固定路由，但：

1. 阶段内支援角色依赖人脑记忆「按需」表，易漏派 / 漏记；
2. 跨阶段回流（G2/G4 `return`、联调失败、bug 诊断）的下一跳不够按状态显式、可审计地选角。

用户希望借鉴 LangGraph `Command`（状态更新 + 下一跳）的**语义**，而不是引入图运行时或并行 fan-out。

## 2. Proposed Solution

在规则层落地 **Command 式动态派发**：

1. **声明式派发表**：事件/状态 → 专家 + 触发判据 + priority；机器可读行在配置清单 `dispatch_table`
2. **裁决权**：仅主 Agent 发出「下一跳 Command」并写入台账；子专家不得改路由
3. **V1 覆盖**：迁移现有按需支援行 + 跨阶段回流 3 类；阶段主责路由表不变
4. **多命中**：priority 数值最小者生效；其余登记待派/并行轨道，禁止静默丢弃；仍 WIP=1
5. **形状核对**：`verify` 子命令检查 Command 必填字段且 `row-id` ∈ 表；不做漏派语义机判
6. **三分落点**：规则文档定语义、配置清单定行、执行文档定操作；旧「按需」正文并入后删除
7. **规则变更**：词汇表补机制术语；专家边界（编排者）对齐；DoD 含运行时副本同步（授权后）

## 3. Alternative Approaches Considered

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 | 改选触发 |
|------|----------|------|------|--------|------|----------|
| A Command + 声明式派发表（串行） | 可审计、对齐铁律 | 与 WIP=1 兼容 | 无并行吞吐 | 高 | **采纳**（Phase 0） | 用户显式要求改状态机并行语义 |
| B Send 式并行 fan-out | 吞吐 | 多 worker | 改串行铁律 + 台账并发 | 低 | **否决** | 单独 change + ADR 放宽并行 |
| C LLM 自由路由（无表） | 灵活 | 实现快 | 不可复算 | 中 | **否决** | 表驱动无法覆盖冷事件且可接受审计降级 |
| D 引入 LangGraph 运行时 | 可视化状态机 | 现成库 | 第二状态源；与交付链 Non-Goals 冲突 | 低 | **否决** | 规则集允许双状态源 |

## 4. Impact Analysis

| 影响面 | 说明 |
|--------|------|
| 规则文档 | 新增 Command 语义段；删除旧按需触发表正文（改链接） |
| 执行文档 | 匹配→写 Command→串行派发步骤；命令表增加 `dispatch` |
| 配置清单 | `dispatch_table` 机器可读行 |
| 词汇表 | Command 式动态派发 / 派发表 / 下一跳 Command |
| 专家边界 | 编排者：只建议不改下一跳 |
| 校验器 | 新增 `dispatch` 形状核对（ERROR/WHY/FIX） |
| 台账模板 | Command 记录槽（可选） |
| 派生副本 | Cursor / ZCode 单向同步 + revision |
| 风险 | 工作区已有未提交规则草稿与文档声称 `verify dispatch` 但校验器尚未实现 → Phase 3 须补齐或回滚不一致处 |

## 5. Source Items

| ID | 源条目 | 处置 |
|----|--------|------|
| S1 | 用户：参考 LangGraph 动态节点，动态分配子专家 | 收为 Command 语义，非运行时 |
| S2 | 用户选「1」Command 串行 | In Scope |
| S3 | Phase 0 Q1–Q12 决策（见 `.openspec.yaml` phase0_decisions） | In Scope |
| S4 | `CONTEXT` 交付链 Non-Goals：不做 LangGraph 运行时 | 保持；本 change 显式对齐 |

## 6. Explicit Non-Goals

1. 不引入 LangGraph / ACP / Codex 运行时  
2. 不放宽串行派发 / WIP=1；不做 Send 并行  
3. 不改 Phase 0–5 阶段主责路由表  
4. 不发明专家清单外 slug  
5. 不把 wayfinder / triage / 架构体检吞进派发表  
6. V1 verify 不做「漏派」语义机判  
7. 不强制外部业务仓实跑验收  

## 7. 需求对抗清单（Phase 0 出口）

见 [`requirements-decomposition.md`](requirements-decomposition.md) §7（≥5，用户经共同理解确认）。
