# Proposal: marketing-system-dogfood

## 0′. 扫读摘要

| 字段 | 内容 |
|------|------|
| 一句话 | 用假装营销活动跑通构成深度与流水线狗粮 |
| 做 | 规约+样本+深度表+校验证据+归档 |
| 不做 | 真发、计费、业务服务代码、营销词入根 CONTEXT |

## Problem Statement

构成深度门禁已归档，需要一次**本仓端到端狗粮**证明：有 design 的 change 必须交构成深度表，且 deep/shallow/N/A 能被 `verify.py constituent-depth` 挡住假绿。

## Proposed Solution

假装单能力「营销活动草图」：创建/停用、抽象渠道绑定、效果摘要；产物全为 Markdown + 校验器证据；Phase 3 不落业务服务。

## Capabilities

| Capability | 说明 |
|------------|------|
| `marketing-campaign-sketch` | 狗粮行为规约（**不**同步进共享规约目录） |

## Impact

- 规则仓仅增活动 change 目录（归档后只读）
- 无运行时业务依赖

## Alternatives

| 方案 | 结论 |
|------|------|
| 真实营销系统 | 否决：污染规则仓 |
| 仅 smoke 脚本 | 已做；本 change 补全流水线产物形状 |

## Out of Scope

真发 / ESP / 计费 / 多租户 / 本仓业务代码 / 根 CONTEXT 营销词 / 共享规约同步该 capability

## 源材料闭包

| ID | 条目 | 处置 |
|----|------|------|
| S1 | 用户选 B：本仓营销狗粮 | 本 change |
| S2 | Q1–Q5 Phase 0 决策 | 见 requirements-decomposition |
