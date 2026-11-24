# 构成深度表: requirement-ambiguity-mapping

> **权威**：本文件（design 仅摘要并链接）。

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A
- **理由**：不适用——引入歧义扫描表解析与来源枚举检查，须逐层裁决
- **触发条件**：—

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | deep | ambiguity-scan / clarify 子命令、`--strict`、ADVISORY 行与退出码为人/CI 契约 | | evidence/ambiguity/*；selftest 命令输出 | AM-R5；DoD 接线与 selftest 条 |
| L2 | 领域/业务逻辑 | deep | 适用条件、类去重、WHEN/THEN、来源四枚举、Agent 推断处置为本能力语义 | | clarify 夹具 + check_ambiguity_scan/check_clarify | AM-R1–R4；DoD R1–R4 |
| L3 | 持久化 | N/A | 无业务持久化 / DDL | | | |
| L4 | 身份/立场 | N/A | 无多身份/LLM 立场切换 | | | |
| L5 | 可观测/运维 | deep | ADVISORY 行、命令表入口、运行时副本同步为运维出口 | | WORKFLOW/AGENTS 声明 + T02/T04 | AM-R5；DoD 运行时副本条 |
| L6 | 评价/样本 | deep | G-/B- 样本与 selftest 三坏样本是量具自证 | | acceptance-samples + evidence/coverage-matrix | AM-R1/R3/R4；DoD selftest 条 |
| L7 | 架构加深（可选链接） | N/A | 正交：无 DEEPENING 义务 | | | |
