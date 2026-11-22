# ADR-NNNN：<短标题>

> 默认轻量格式：1–3 句话说明背景、决定与理由即可。只有“架构关键”决策才填写下面的扩展字段。
> 架构关键 = 难回退 + 无上下文会费解 + 真有取舍（跨模块 / 新中间件 / 数据所有权 / 一致性边界 / 部署拓扑）。

## Status

`proposed | accepted | deprecated | superseded`

- Date: <YYYY-MM-DD>
- Supersedes: <ADR-NNNN / —>
- Superseded by: <ADR-NNNN / —>

## Context

<背景、约束、相关质量属性场景与决策编号。>

## Options Considered

| 选项 | 优点 | 代价 | 可逆性 | 结论 |
|------|------|------|--------|------|
| A | … | … | 高/中/低 | 采纳 / 否决：<理由> |
| B | … | … | … | … |

## Decision Factors

<按权重列出驱动因素：团队规模、流量、一致性、运维能力、交付时间、成本、合规等。>

## Decision

<选了什么；为什么；边界条件。>

## Consequences

- 正面：…
- 负面 / 风险：…
- 运维 / 迁移影响：…

## Revisit Triggers

<可判定的复评条件：流量阈值、团队规模、P99、成本、模块需要独立伸缩等。>

## Supersedes / Superseded by

<改变既有决策必须新 ADR 显式废止；不得静默改写。>
