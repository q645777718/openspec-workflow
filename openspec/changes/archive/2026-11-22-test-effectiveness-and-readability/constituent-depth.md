# 构成深度表: test-effectiveness-and-readability

> **权威**：本文件（design 仅摘要并链接）。

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A
- **理由**：不适用——引入可执行测试证据与质量度量检查，须逐层裁决
- **触发条件**：—

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | deep | CLI 子命令、`--strict`、ADVISORY 行与退出码为人/CI 契约 | | evidence/probe.md；selftest 命令输出 | TE-R6；DoD 接线与 selftest 条 |
| L2 | 领域/业务逻辑 | deep | passing↔明细、禁占位、固定五行、P0 planned 规则为本能力语义 | | test-results/quality-metrics 夹具 + 规则对齐 | TE-R1–R4；DoD R1–R4 |
| L3 | 持久化 | N/A | 无业务持久化 / DDL | | | |
| L4 | 身份/立场 | N/A | 无多身份/LLM 立场切换 | | | |
| L5 | 可观测/运维 | deep | ADVISORY 行、命令表入口、死文档降级声明为运维出口 | | WORKFLOW/AGENTS 声明 + T03 | TE-R6；DoD 运行时副本条 |
| L6 | 评价/样本 | deep | G-/B- 样本与 selftest 是量具自证 | | acceptance-samples + evidence/coverage-matrix | TE-R3/R6；DoD selftest 条 |
| L7 | 架构加深（可选链接） | N/A | 正交：无 DEEPENING 义务 | | | |
