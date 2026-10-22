# 需求拆解文档: sdd-agent-delivery-chain

**需求源模式**: B（本轮聊天/截图对齐归档）+ A（仓库知识库：CONTEXT / specs / AGENTS / WORKFLOW）  
**外部系统 C**: 本轮未使用  
**知识库索引**: `CONTEXT.md`、`openspec/specs/`、`docs/glossary.md`、`AGENTS.md`、`WORKFLOW.md`、归档 `sdd-spec-acceleration`

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 |
|----|--------|------|--------|
| BP1 | 需求拆解出口 | Phase0 强制独立拆解产物 + 多模声明 | P0 |
| BP2 | 架构条件契约 | 跨端→接口契约；持久化→DDL；N/A+理由 | P0 |
| BP3 | FE/BE 对等 | 双提交主责，基于契约产出 | P0 |
| BP4 | 测试一体化 | L2/L3 生成执行报告缺陷；可增补单测；禁写 verified | P0 |
| BP5 | 联调诊断 | 与 reality-checker 分流；回流+迭代上限 | P0 |
| BP6 | 发布校验 | 声明触发；报告+冒烟 | P0 |
| BP7 | 机械门禁 | verify 检查拆解/契约声明/联调槽 | P0 |
| BP8 | 副本同步 | Cursor/ZCode + revision | P0 |

## 2. 接口清单（规则集面）

| 接口 | 生产者 | 消费者 | 备注 |
|------|--------|--------|------|
| 需求拆解文档形状 | product-manager | architect / QC | 模板 |
| design 契约/DDL 条件节 | architect | FE/BE / AS / QC | 条件强制 |
| 测试报告 + 缺陷清单 | testing-integration | 联调诊断 / Review | Phase3 |
| 联调问题清单 + 修复建议 | integration-diagnosis | FE/BE | 回流 |
| 发布检查报告 + 冒烟 | release-verification | 归档/运维 | 声明触发 |
| verify 交付链检查 | scripts | G3 / CI | 机械 |

## 3. 业务约束

- 映射现有六阶段；专家清单策略 A（只增 3）
- L1 单测归实现者 TDD
- Maker≠Checker：测试一体化不得自填 verified
- 无 LangGraph/ACP/Codex；无内置飞书/Notion SDK

## 4. 风险点

| 风险 | 影响 | 缓解 |
|------|------|------|
| 专家增多稀释匹配 | 路由不准 | 只增缺口 3；人设边界短硬 |
| 小型 change 负担 | 进度慢 | 条件强制 + N/A |
| UI runner 缺失 | blocked 增多 | 条件强制；工具不可用显式 blocked |
| verify 误报 | 噪音 | selftest 好/坏样本 |

## 5. Non-Goals

见 `proposal.md` §6。
