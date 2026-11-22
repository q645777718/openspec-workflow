# 需求拆解: test-effectiveness-and-readability

**需求源模式**: B（本轮会话归档）
**状态**: G0 共同理解成立（用户：按推荐一直到归档）

## 业务点

1. 覆盖矩阵证明测试已执行（test-results）
2. 质量度量可举证且语言无关（quality-metrics）
3. 校验器 advisory + --strict；接线与 selftest

## 跨能力业务交互

| ID | WHEN | THEN | Policy |
|----|------|------|--------|
| IX1 | WHEN coverage 行标为 passing | THEN test-results 明细必须含同测试 ID 且结果 pass | Existence≠Integration：仅写 planned 不够 |
| IX2 | WHEN Phase 4 审查 Architecture/Standards | THEN 报告须引用 quality-metrics 或 N/A+理由 | 禁止静默省略 |
| IX3 | WHEN 新检查接入 | THEN 命令表与 AGENTS advisory 同步声明 | 判据可达性 |

## 接口清单

- verify.py：`test-evidence`、`quality-metrics`；强化 `coverage`、`refactor-log`
- 模板：test-strategy §5、evidence/test-results、evidence/quality-metrics、review-report 质量度量节

## 业务约束

- stdlib；不升 fatal gate-id；不硬编码语言栈；WIP=1

## 风险

- 假证据（占位/自指）— 由检查拒绝 + selftest 负样本覆盖
- 运行时副本未授权 — 降级 advisory + 死文档声明

## 7. 业务落地映射（强制 · 与构成深度表正交）

| 业务结果 | 用户可观察信号 | 机制支撑 | 验收/证据 |
|----------|----------------|----------|-----------|
| 证明测试已执行 | coverage passing 有对应明细 pass | test-results + test-evidence | verify test-evidence --strict |
| 证明质量度量可举证 | 审查报告引用五行或 N/A | quality-metrics | verify quality-metrics --strict |
| 假绿被拒 | 占位/全 planned 在升严下失败 | coverage + test-evidence | selftest 负样本 |

主路径 N/A：否（上表即主路径）。
