# Proposal: implementation-depth-adjudication

**Change**: `implementation-depth-adjudication`  
**范围权威**: Phase 0 对齐（prd-input + 需求拆解）  
**前置**: 无

## 0. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 问题 | 流水线盲于「该深做却未声明」→ 实现易空心过门 |
| 交付 | 构成深度表 + G2 fatal + G3 证据形状核对 + verify |
| 不做 | 新阶段、换底座、人设库门禁、追溯、AST 空心扫、新专家 |
| 人读 brief | `human-brief.md`（与 design 同轮） |

## 1. Problem Statement

精于校验「已声明是否合规」，对「该深做却未声明」基本是盲的。`DEEPENING` / 验收完备度 / W0 管别的轴，缺**能力构成层 × 深浅裁决**。

## 2. Proposed Solution

- Phase 1 强制 `constituent-depth.md`（架构师主笔；design 摘要+链接）
- 种子层 + 可增列；`deep|shallow|N/A+触发`；`shallow` 必 `upgrade:`；`deep` 必映射 VM/DoD
- 有条件整表 N/A；与 DEEPENING 正交
- 漏层攻击并入验收攻击清单
- `verify.py constituent-depth`；G2/G3 接线；规则变更 DoD 含运行时副本同步

## 3. Alternative Approaches Considered

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| A 表+G2+G3 形状 | 闭环 | 可复跑 | 实现校验器 | 高 | **采纳**（Q1） | AST 误报可接受时再加深 |
| B 只要表+G2 | 更小 | 少实现 | 无空心闸 | 高 | 否决：用户要闭环 | — |
| C 并入 DEEPENING | 少产物 | 一处 | 混轴 | 中 | 否决：Q6 正交 | — |

## 4. Impact Analysis

| 影响面 | 说明 |
|--------|------|
| 模块 / 服务 | 规则集、模板、校验器、专家边界、配置清单 |
| 上游 / 下游 | Phase 1→G2→G3；归档同步共享规约 |
| 数据 / 契约 | 产物注册 + G2 paths 增 constituent-depth |
| 运维 | 运行时副本 revision（规则变更） |
| 风险 | N/A 滥用 → 条件写死；形式主义 → deep 强制映射 |

## 5. Source Items

- `X1`：会话痛点（多 agent 浅实现）
- `X2`：Phase 0 Q1–Q12 + 需求拆解 IX1–IX4

## 6. Explicit Non-Goals

① 不新增阶段 ② 不换 Spec Kit/蜂群底座 ③ 不装人设库门禁 ④ 不追溯历史 change ⑤ 不做全仓语义/AST 空心扫 ⑥ 不把 DEEPENING 并进本表 fatal ⑦ 不新增专家

## 7. 需求对抗清单（Phase 0 出口）

| # | 维度 | 问题 | 处置 |
|---|------|------|------|
| 1 | 隐含假设 | 表会变成形式主义 | deep↔VM + shallow upgrade |
| 2 | 门禁 | N/A 滥用 | 整表 N/A 条件写死 |
| 3 | 范围 | 是否做 AST | Non-Goals |
| 4 | 双轴 | 与 DEEPENING 冲突 | IX4 刻意不联动 |
| 5 | 跨能力 | 两能力无触发 | IX1–IX3 成文 |
