# Proposal: sdd-agent-delivery-chain

**Change**: `sdd-agent-delivery-chain`
**范围权威**: Phase 0 共同理解（用户确认选项 1）+ `CONTEXT.md` 交付链术语
**前置**: `sdd-spec-acceleration` 已归档；端到端宽度仅有规程句、无独立 capability（QC advisory 遗留）

## 1. Problem Statement

蜂群式交付链截图展示完整职责：需求拆解 → 架构契约 → FE/BE → **测试一体化** → 联调诊断 → 发布校验。  
本地六阶段已有深度门禁，但专家职责与强制产物不齐：PM 缺拆解文档；架构缺条件强制 OpenAPI/DDL；测试角色偏「写 AS / 审代码」而非生成·执行·报告；联调与发布仅有 WORKFLOW 短句。需要在**不换底座**前提下补齐宽度，并让关键槽位可机械验收。

## 2. Proposed Solution

在权威源规则集落地：

1. **扩写** `product-manager` / `engineering-software-architect` / FE / BE 职责边界与路由表
2. **新建**三专家：`testing-integration`、`integration-diagnosis`、`release-verification`（边界段符合既有不变量）
3. **规程/模板**：需求拆解文档模板；design 契约/DDL 条件节；契约联调回修/发布票样板；workpad 诊断摘要与迭代计数槽
4. **独立 capability** `agent-delivery-chain`（含 Validation Matrix）——升格原 e2e 宽度 advisory
5. **verify 机械门禁**：检查拆解产物声明、契约条件声明、联调迭代槽等（ERROR/WHY/FIX）
6. **单向同步** Cursor / ZCode 派生副本并更新 revision

## 3. Alternative Approaches Considered

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 | 改选触发 |
|------|----------|------|------|--------|------|----------|
| A 映射六阶段 + 扩/增专家 | 保留门禁深度 | 低冲突、可增量 | 规程变重 | 高 | **采纳** | 专家过多导致匹配稀释 |
| B 按截图新增独立 Phase | 与截图一一对应 | 表象清晰 | 改 config/门禁图 | 低 | **否决**（用户选 R） | 用户要求重画阶段机 |
| C LangGraph/ACP 外挂编排 | 可视化 HITL | 状态机显式 | 第二状态源 | 低 | **否决** | 规则集允许双状态源 |

## 4. Impact Analysis

| 影响面 | 说明 |
|--------|------|
| 专家 | AGENTS 清单 13→16；`.opencode/agents` + `agents/` 镜像；experts 检查须覆盖新文件 |
| 规程 | AGENTS / WORKFLOW / glossary / CONTEXT（已有术语） |
| 模板 | proposal/design/AS/contract/workpad 相关；新建需求拆解模板 |
| 脚本 | `scripts/verify.py` 增交付链相关检查 |
| 派生副本 | Cursor openspec-workflow + SDD skill；ZCode 对应副本 |
| 风险 | 小型 change 负担；缓解=条件强制与 N/A+理由 |

## 5. Source Items

- 用户截图：需求拆解 / 架构 / 后端 / 前端 / 测试一体化 / 联调诊断 / 发布校验
- Phase 0 决策 R、Q1–Q9（见 `.openspec.yaml` phase0_decisions）
- 归档 `sdd-spec-acceleration` advisory：e2e 无独立 R

## 6. Explicit Non-Goals

- 不引入 LangGraph / ACP / Codex 运行时或 SDK 沙箱
- 不内置飞书/Notion SDK（C 模 = 规程 + 配置钩子）
- 不重写目标业务仓测试框架
- 不把 Phase 4 `engineering-code-reviewer` 改成测试执行角色
- 不废弃 `testing-acceptance-author`（仍只产 AS）
- 不把 L1 主路径单测所有权从实现者 TDD 夺走

## 7. 需求对抗清单（Phase 0 出口）

| # | 维度 | 问题 | 处置 |
|---|------|------|------|
| 1 | 隐含假设 | 是否新建编排 Phase / 蜂群 runtime？ | Non-Goals；采纳映射六阶段 |
| 2 | 边界 | 测试一体化是否取代 TDD？ | Q9=A：L1 仍归实现者 |
| 3 | 可测验收 | 如何证明职责已补齐？ | VM + verify 机械门禁 + 三处同步 |
| 4 | 歧义 | PRD 从哪来？ | Q4=A+B+C 多模，对齐记录声明模式 |
| 5 | NFR | UI 脚本是否处处强制？ | Q5=A 条件强制 |
| 6 | 风险 | 专家数增加稀释匹配 | 只增 3 个缺口；清单仍为唯一权威 |
