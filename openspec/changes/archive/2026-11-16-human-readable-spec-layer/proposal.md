# Proposal: human-readable-spec-layer

**Change**: `human-readable-spec-layer`  
**范围权威**: Phase 0 对齐（prd-input + 需求拆解）  
**前置**: 无

## 0. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 问题 | 规约/任务对人难扫读 |
| 交付 | human-brief + 模板扫读节 + verify 形状 fatal |
| 不做 | HTML、追溯归档、文笔 fatal、新斜杠技能 |
| 人读 brief | `human-brief.md`（必产；与 design 同轮） |

## 1. Problem Statement

流水线产物偏 Agent 可执行与门禁可复算，人类审阅时读不懂。需要**格式上**可基本读懂，而不是评判文笔好坏。

## 2. Proposed Solution

- 新增 change 根 `human-brief.md`（五节固定形状）
- `proposal` / `design` / `tasks` 模板增加扫读摘要节
- G2 增列 fatal：`verify.py human-brief` 形状核对；文笔 advisory
- Phase 1 架构师主写；规则落 WORKFLOW/AGENTS/glossary/config；不新增技能

## 3. Alternative Approaches Considered

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| A 形状 fatal + 文笔 advisory | 格式可读 | 不误伤文笔 | 多一份产物 | 高 | **采纳** | 文笔误伤增多时再评估 |
| B 全程 advisory | 少打断 | 易烂尾 | 痛点复发 | 高 | 否决：用户要格式上能读懂 | — |
| C HTML 渲染 | 观感 | 好看 | 同步债 | 中 | 否决：Non-Goals | 明确要求对外演示页时 |

## 4. Impact Analysis

| 影响面 | 说明 |
|--------|------|
| 模块 / 服务 | 规则集模板、校验器、专家边界、配置清单 |
| 上游 / 下游 | Phase 1 产出 → Phase 2 G2；归档可见 |
| 数据 / 契约 | 产物注册表增 human-brief；G2 paths |
| 运维 / 部署 | 运行时副本同步（规则变更） |
| 风险 | brief 变第二墙文 → 短节 + 空占位 FAIL |

## 5. Source Items

- `X1`：会话建议包（write-openspec-docs 纪律 + doc-quality 形状 + brief，不 vendor HTML）
- `X2`：Phase 0 六决策（D1–D6）

## 6. Explicit Non-Goals

- HTML / spec-to-readable-html
- 追溯历史归档
- 替换 spec/tasks 权威
- 文笔好坏 fatal
- 新增斜杠技能；改写 writing-for-agents 为人读技能

## 7. 需求对抗清单（Phase 0 出口 · 随提案携带）

| # | 维度 | 问题 | 处置 |
|---|------|------|------|
| 1 | 隐含假设 | brief 会不会变成第二墙文 | 改需求：五节上限 + 空占位 FAIL |
| 2 | 门禁 | 文笔是否 fatal | 接受假设：不 fatal，仅形状 |
| 3 | 范围 | 是否追溯归档 | Non-Goals |
| 4 | 双受众 | 与 writing-for-agents 冲突 | 改需求：双层并存，权威仍在 spec |
| 5 | NFR | 是否涨技能数 | Non-Goals：不新增斜杠技能 |
