# 人读摘要: implementation-handoff-actions

## 一句话问题

实现者即使有图谱，仍不清楚读哪段源码、如何证明改动进真实调用、如何验可读。

## 关键决策

| ID | 决策 | 为何这样选 |
|----|------|------------|
| D1 | advisory 形状核 | 真实性属语义审查 |
| D2 | CodeGraph 可 N/A | 指令允许；文档类可整表 N/A |
| D3 | 不改 implement 技能 | Non-Goals；skills 基线 |

## 不做

- 不改 `.opencode/skills/implement`
- 不替 Phase 4 下审查结论

## 验收一句话

契约票带三块；`implement-trace` 绿；selftest 三坏样本抓住；commands 40/40。

## 任务依赖概览

```text
T00 模板 → T01 校验器 → T02 规则接线 → T03 产物证据 → T04 收口归档
```
