# Design: a09-audit-closure-and-review-delegation

**Change**: `a09-audit-closure-and-review-delegation`

## 0′. 扫读摘要

| 字段 | 内容 |
|------|------|
| 架构一句话 | decision_ctl 迁移/验证 → verify.py archive → 无记忆审核授权 |
| 关键 seam | decision store / verify / review report |
| 难回退决策 | 旧 decision store 重签 |
| 人读 brief | `human-brief.md` |
| 构成深度 | `constituent-depth.md` |
| 业务落地 | `requirements-decomposition.md` |

## 1. Architecture Overview

入口为主 Agent 与验收者；核心为 decision store 迁移、归档复算、审核授权；出口为 A09 报告与门禁行。

## 2. 质量属性 / QAS

| QAS | 刺激 | 响应 | 度量 | 机制 | fitness check |
|-----|------|------|------|------|--------------|
| QAS-1 可审计 | 未签名 store | 重签并验证 | verify true | resign | `decision_ctl verify` |
| QAS-2 可复跑 | 归档 change | 显式复算 G0–G5 | archive PASS | verify.py archive | `verify.py archive` |

## 3. 候选方案与取舍

| 候选 | 决策因素 | 可逆性 | 结论 |
|------|----------|--------|------|
| A 重建决策 | 需重新审批 | 低 | 否决 |
| B 迁移重签 | 保留历史 | 中 | 采纳 |
| C 仅改文档 | 无签名 | 高 | 否决：不可审计 |

## 4. Seams

decision store ↔ decision_ctl ↔ verify.py ↔ report templates。

## 5. 决策 / ADR

D1：旧归档只读，使用 supersession overlay；D2：无记忆子代理需 L3。

## 6. 机制如何支撑（业务落地支撑）

业务结果 BR-1..3 分别由 decision resign/challenge、verify.py archive、L3 delegation 支撑；验收映射见 requirements-decomposition.md。

## 7. DEEPENING / design-it-twice

本 change 只增加两个明确 CLI seam（decision store 迁移、归档校验），不引入新抽象层；模块加深候选 N/A。 
