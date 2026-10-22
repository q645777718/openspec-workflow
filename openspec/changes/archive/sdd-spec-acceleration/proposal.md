# Proposal: sdd-spec-acceleration

**Change**: `sdd-spec-acceleration`
**范围权威**: Phase 0 对齐（用户选定范围=全量 3；流程=P；排除 LangGraph / N17–N21）
**前置**: 无

## 1. Problem Statement

「人工主导详细设计 + Agent 执行」前期人工梳理过慢。业界做法（结构化分步、隔离评审、测试反向逼 Spec、质量门禁环）相对本规则集有可借鉴增量，但不可引入第二编排状态源。

## 2. Proposed Solution

在 **openspec-workflow 权威源** 的模板与规程中落地全量参考点：

- **N1–N16**：需求对抗、渐进承诺/stale、HITL delta、带风险放行、硬隔离、逻辑流、Scratch→Promote、结构化缺陷、对抗点名 AS、类型化 HITL、角色锁、生成器≠批评者、设计探针、tracker awaiting-human、resume 断点（及 N7 填空纪律）
- **T1–T7**：Failure↔AS、seam×边界类表、AS-id 追溯、AS 标层、种红绑 AS-id、对抗落 AS、票挂 AS refs
- **S1–S4**：S1–S5 分步、三维语义对抗、AS 同轮、自愈门禁环

同步：规则集 → Cursor openspec-workflow 派生目录与 SDD skill；ZCode workspace 与 openspec-sdd skill。

**增量（同 change 后续微调）**：吸收蜂群文「端到端宽度」——契约左移、联调回修上限、可选发布校验票；**不**引入 ACP/Codex/双蜂群。

## 3. Alternative Approaches Considered

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 | 改选触发 |
|------|----------|------|------|--------|------|----------|
| A 规程+模板增强 | 保持单一权威状态 | 低风险、可增量 | 无自动编排 | 高 | **采纳** | 若证明规程无人遵守 |
| B LangGraph 外挂 | 显式 HITL 状态机 | 可视化 | 第二状态源、与 workpad 冲突 | 低 | **否决**（D-NO-LANGGRAPH） | 规则集明确允许双状态源 |
| C 仅文档不改模板 | 省事 | 快 | Agent 不执行 | 高 | **否决** | — |

## 4. Impact Analysis

| 影响面 | 说明 |
|--------|------|
| 模板 | design / AS / contract / proposal / 新建 qc-report |
| 规程 | AGENTS.md / WORKFLOW.md / glossary |
| 派生副本 | Cursor / ZCode 单向同步 + revision 标记 |
| 风险 | 规程变重；缓解=模板可选节 + N/A 理由 |

## 5. Source Items

- 用户整理文档四维度 + LangGraph 五阶段草案对照
- 对话确认：范围 3、流程 P、可参考总览 N/T/S

## 6. Explicit Non-Goals

- 不引入 LangGraph / MetaGPT 运行时 / Paperclip 平台
- 不另建平行 `test-cases.md`
- 不采用盲测、覆盖率%门禁、Java CRUD 五步万能化
- 不纳入 N17–N21
- 不改七项 fatal 机械核对的核心集合（仅叠加语义/规程）

## 7. 需求对抗清单（Phase 0 出口）

| # | 维度 | 问题 | 处置 |
|---|------|------|------|
| 1 | 隐含假设 | 是否默认引入 LangGraph 编排？ | 入 Non-Goals；D-NO-LANGGRAPH |
| 2 | 边界 | 全量一次落 vs 分批？ | 用户选全量 3 |
| 3 | 验收可测 | 如何证明副本已同步？ | R9 三处检索 + 派生标记 |
| 4 | 歧义 | 「参考」是否等于改规则集？ | 明确：改权威源模板/规程并同步 |
| 5 | NFR | 模板变重是否阻断小型 change？ | 允许 N/A+理由跳过可选节 |
