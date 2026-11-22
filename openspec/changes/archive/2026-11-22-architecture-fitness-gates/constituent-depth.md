# 构成深度表: architecture-fitness-gates

> **权威**：本文件（design 仅摘要并链接）。  
> **主笔**：`engineering-software-architect`；对抗者可攻漏层/错标 shallow（并入验收攻击清单）。  
> **与 DEEPENING 正交**：模块接口加深不在本表 fatal。

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A  
- **理由**：不适用——引入可执行适应度检查与新产物语义（四节表、Seam/ADR 规则），须逐层裁决  
- **触发条件**：—

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | deep | CLI 子命令、`--strict`、ADVISORY 行与退出码为人/CI 契约 | | evidence/probe.md；selftest 命令输出 | AF-R4；DoD 接线与 selftest 条 |
| L2 | 领域/业务逻辑 | deep | 命令+频率、Seam 双无、整表 N/A、ADR 节规则为本能力语义 | | architecture-fitness 夹具 + 规则/配置对齐 | AF-R1 / AF-R2 / AF-R3；DoD R1–R3 |
| L3 | 持久化 | N/A | 无业务持久化 / DDL | | | |
| L4 | 身份/立场 | N/A | 无多身份/LLM 立场切换 | | | |
| L5 | 可观测/运维 | deep | ADVISORY 行、命令表入口、死文档降级声明为运维出口 | | WORKFLOW/AGENTS 声明证据 + T04 | AF-R4；DoD 运行时副本降级条 |
| L6 | 评价/样本 | deep | G-/B- 样本与 selftest 是量具自证 | | acceptance-samples + evidence/coverage-matrix | AF-R5；DoD selftest 条 |
| L7 | 架构加深（可选链接） | N/A | 正交：无 DEEPENING / design-it-twice 义务 | | | |
