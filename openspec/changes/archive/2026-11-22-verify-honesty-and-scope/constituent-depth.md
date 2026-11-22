# 构成深度表: verify-honesty-and-scope

> **权威**：本文件（design 仅摘要并链接）。  
> **主笔**：`engineering-software-architect`；对抗者可攻漏层/错标 shallow（并入验收攻击清单）。  
> **与 DEEPENING 正交**：模块接口加深不在本表 fatal；可选「架构加深」行仅作链接。

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A  
- **理由**：不适用（引入可执行校验行为与产物语义，须逐层裁决）  
- **触发条件**：—

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | deep | CLI 汇总形状、退出码、`--change`、双结论为人/CI 契约 | | selftest + `all` 输出形状入 evidence | VH-R1 / VH-R6 / VH-R7；DoD 三分计与双结论条 |
| L2 | 领域/业务逻辑 | deep | G3 核验绑定、共用清单、缺证据 FAIL、进度无关哈希为本能力规则语义 | | workpad/G3 夹具 + 规则/配置对齐证据 | VH-R2–VH-R5；DoD 绑定与隔离条 |
| L3 | 持久化 | N/A | 无业务持久化模型 / DDL | | | |
| L4 | 身份/立场 | N/A | 无 LLM 角色/多身份立场切换 | | | |
| L5 | 可观测/运维 | deep | 汇总三分计与双结论是运维可观测出口；死文档风险须可声明 | | 汇总输出样本 + T06 同步/advisory 记录 | VH-R1 / VH-R7；DoD 运行时副本条 |
| L6 | 评价/样本 | deep | selftest 好/坏样本是量具自证 | | selftest 命令+输出入 evidence | VH-R2；DoD selftest 条 |
| L7 | 架构加深（可选链接） | N/A | 正交：无 DEEPENING / design-it-twice 加深义务 | | | |
