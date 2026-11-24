# ADR-0009: 声明对账扩展既有 test-evidence，不新增子命令

## Status

已接受
**日期**: 2026-11-24
**关联**: `acceptance-gap-closure` / `scripts/verify.py` / `AGENTS.md` 判据可达性

## 背景

需要让门禁识别「测试声明为是但无证据」的矛盾。可选：新增校验器子命令，或扩展既有 advisory `test-evidence`。新增子命令会改变规则层清单（AGENTS 的 advisory 覆盖、WORKFLOW 命令表、selftest、运行时副本），而运行时副本位于用户作用域，需显式授权。

## 决策

扩展 `check_test_evidence`：解析 test-strategy 适用性表，对「是/适用 + planned/N/A」判矛盾，并校验引用的证据路径存在且非空。保持 advisory 分级（`--strict` 升 FAIL）。不新增子命令，不改 AGENTS/WORKFLOW。

## 候选与理由

- A（采纳）：扩展既有检查。零规则层改动、零运行时副本风险；判据可达性入口已存在。
- B（否决）：新增 `claim-evidence` 子命令。需改 AGENTS advisory 清单与命令表，并触发运行时副本同步授权。
- C（否决）：只改文档不加校验。无法机械阻止复发。

## Consequences

- `test-evidence` 的语义从「覆盖↔结果」扩为「覆盖↔结果 + 声明↔证据」；其规约需新增 R7/R8。
- 解析依赖 test-strategy 的表格形状；形状变化需同步解析器。
- 不改变门禁分级，不扩大 fatal 集合。

## Revisit Triggers

- 若声明格式复杂到无法用表格稳定解析，另开 change 引入专用子命令。
- 若需要 fatal 级阻断，先改 AGENTS 分级并完成运行时副本授权。

## 后果

见 Consequences。

## 复评触发

见 Revisit Triggers。
