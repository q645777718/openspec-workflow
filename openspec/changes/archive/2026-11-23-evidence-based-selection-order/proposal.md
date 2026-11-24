# Proposal: evidence-based-selection-order

## 扫读摘要

| 项 | 内容 |
|----|------|
| 一句话 | 选型默认本地优先；外查须回答改变哪个选择 |
| 不做 | 不新开选型文档体系；不强制每次外查；不替代 ADR |
| 成功信号 | selection-order 绿；commands 41/41；selftest 三坏样本抓住 |

## 1.0 背景

Phase 1 选型易跳过本地、直接外查中间件，导致不可逆引入。本 change 把四步闸钉进选型矩阵与校验器。

## 1.1 源材料闭包（左集合）

| ID | 源条目 | 处置 | 落点 |
|----|--------|------|------|
| B1 | selection-matrix §0 四步闸 | 本次纳入 | templates/selection-matrix.md |
| B2 | design §3 证据来源/本地硬约束列 | 本次纳入 | templates/design.md |
| B3 | architecture-fitness §3 指针 | 本次纳入 | templates/architecture-fitness.md |
| B4 | verify selection-order advisory | 本次纳入 | scripts/verify.py |
| B5 | check_selection 本地基线 | 本次纳入 | scripts/verify.py |
| B6 | WORKFLOW ①″ + 命令表 + Phase2 项 | 本次纳入 | WORKFLOW.md |
| B7 | AGENTS 决策句 + advisory 11 | 本次纳入 | AGENTS.md |
| B8 | glossary 三术语 | 本次纳入 | docs/glossary.md |
| B9 | selftest 三坏样本 | 本次纳入 | scripts/verify.py |
| B10 | Non-Goals | 显式范围外 | Non-Goals |

## Non-Goals

- 不引入新选型文档体系
- 不要求每次外查
- 不替代 ADR

## 成功标准

- 本 change selection-matrix 用 §0 落「先查本地 → 再决定是否外查」
- `selection-order` 绿；commands 41/41；selftest 三坏样本抓住
