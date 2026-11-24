---
status: accepted
date: 2026-11-23
---

# ADR-0001: 选型顺序四步闸（本地优先）

## Status

accepted

## Context

选型易跳过本地直接外查，且外查不说明改变哪个选择。

## Decision

在既有选型矩阵增加 §0 四步闸；用 advisory 校验器 `selection-order` 机判形状；不新开第二套选型文档。

## Consequences

- 活动 change 须填 §0 或合法 N/A（含沿用判定句）
- 外查触发须含「改变」
- 形状核 ≠ 选型质量语义（仍需审查）

## Revisit Triggers

- selftest 正样本持续失败
- 业务仓大规模误伤导致改判 fatal 或收窄机判
