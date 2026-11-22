# Proposal: test-effectiveness-and-readability

**Change**: `test-effectiveness-and-readability`
**前置**: A/B 已归档

| 项 | 内容 |
|----|------|
| 交付 | test-results / quality-metrics 模板 + 校验器 + 规则/配置/selftest 接线 |
| 不做 | 新 fatal gate-id；硬编码语言栈；第三方依赖；未授权改运行时副本 |

## 源材料左集合（机器可读）

| ID | 条目 | 范围处置 |
|----|------|----------|
| S1 | REQ-RESULTS test-results 形状 | 本次纳入 |
| S2 | REQ-STRATEGY test-strategy §5 扩展 | 本次纳入 |
| S3 | REQ-EVIDENCE passing↔明细 + 禁占位 + G3 P0 | 本次纳入 |
| S4 | REQ-METRICS 固定五行度量 | 本次纳入 |
| S5 | REQ-REVIEW 审查引用 | 本次纳入 |
| S6 | REQ-WIRE 接线与 selftest | 本次纳入 |

## 原理上限登记

1. **输入不可枚举**（触发 = 散文需求无编号）— 本轮已编号化。
2. **源材料自身不完整**（触发 = 具体语言栈命令未由目标仓提供）— 允许 N/A:理由。

## Non-Goals

- 不升 fatal gate-id
- 不硬编码 Java/具体栈命令
- 无第三方依赖
- 未授权不同步运行时副本
