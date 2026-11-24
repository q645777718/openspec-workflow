# Architecture: evidence-based-selection-order-redo

## 概要

规则集增量：选型矩阵 §0 + 校验器 `selection-order` + 规则层接线。无运行时部署拓扑变更。

## 组件

| 组件 | 职责 |
|------|------|
| selection-matrix 模板 | 四步闸形状 |
| verify selection-order | advisory 机判 |
| AGENTS/WORKFLOW/glossary | 决策与操作落点 |
