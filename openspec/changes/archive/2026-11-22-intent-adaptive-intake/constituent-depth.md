# 构成深度表: intent-adaptive-intake

> **权威**：本文件（design 仅摘要并链接）。  
> **主笔**：`engineering-software-architect`；对抗者可攻漏层/错标 shallow（并入验收攻击清单）。  
> **与 DEEPENING 正交**：模块接口加深不在本表 fatal；可选「架构加深」行仅作链接。

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A  
- **理由**：不适用——引入可执行检查（intake/trace）与新产物语义（需求画像、追溯双落点），须逐层裁决  
- **触发条件**：—

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | deep | CLI 子命令、`--strict`、ADVISORY 行与退出码行为为人/CI 契约 | | evidence/probe.md；selftest 命令输出 | IA-R3；DoD 接线与 selftest 条 |
| L2 | 领域/业务逻辑 | deep | 画像枚举、类型驱动必答维、REQ 追溯相位规则为本能力语义 | | intake/trace 夹具 + 规则/配置对齐 | IA-R1 / IA-R2；DoD R1–R2 |
| L3 | 持久化 | N/A | 无业务持久化 / DDL | | | |
| L4 | 身份/立场 | N/A | 无多身份/LLM 立场切换 | | | |
| L5 | 可观测/运维 | deep | ADVISORY 行、命令表入口、死文档降级声明为运维出口 | | WORKFLOW/AGENTS 声明证据 + T05 | IA-R3；DoD 运行时副本降级条 |
| L6 | 评价/样本 | deep | G-/B- 样本与 selftest 是量具自证 | | acceptance-samples + evidence/coverage-matrix | IA-R4 / IA-R5；DoD selftest 条 |
| L7 | 架构加深（可选链接） | N/A | 正交：无 DEEPENING / design-it-twice 义务 | | | |
