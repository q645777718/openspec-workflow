# Proposal: constituent-depth-exploration-loop

## 0′. 扫读摘要

| 字段 | 内容 |
|------|------|
| 一句话 | 强制业务结果↔机制↔验收 + 选型/架构探深，才能进实现 |
| 做 | 映射表、两候选、条件 DEEPENING、`business-landing`、G2 |
| 不做 | 新阶段；废构成深度表；填表探索节体感方案（已作废） |

## Problem Statement

构成深度表只解决「层勾选」；用户要的是业务与选型/架构探到能落地。缺映射仍可能进 Phase 3。

## Proposed Solution

业务落地主路径（合取）：拆解映射 + design 支撑 + 默认两候选 + 条件架构探深；`verify.py business-landing`；与构成深度正交。

## Capabilities

| Capability | 说明 |
|------------|------|
| `business-landing-depth` | 业务落地主路径规约 |
| `gate-quality` | R11 接线 |

## Out of Scope

新阶段；废构成深度；新斜杠技能；文笔 fatal；追溯历史 change

## 源材料闭包

| ID | 条目 | 处置 |
|----|------|------|
| S1 | 用户要业务+选型+架构探到能落地 | 本 change |
| S2 | 推倒重来作废填表探索节 | 已作废 |
