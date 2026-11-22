# 构成深度表: tdd-readability-hardening

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A  
- **理由**：—  
- **触发条件**：—  

> 本 change 引入新可执行校验与技能产物语义，**不适用**整表 N/A。

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | N/A | 无跨端业务 API；仅 CLI/台账形状 | | | |
| L2 | 领域/业务逻辑 | deep | RGR 覆盖与收口纪律是本 change 行为核心 | | AGENTS/WORKFLOW 覆盖句 + companion + workpad 收口表 | TLR-R1 / TLR-R2 / DoD |
| L3 | 持久化 | N/A | 无持久化模型 | | | |
| L4 | 身份/立场 | N/A | 无 LLM 角色立场变更 | | | |
| L5 | 可观测/运维 | deep | verify 子命令与命令表可达 | | `verify.py refactor-log` + 命令表行 | TLR-R3 / CR 双入口 |
| L6 | 评价/样本 | deep | G/B 样本与种红 | | acceptance-samples + evidence | TLR 样本节 |
| L7 | 架构加深（可选链接） | N/A | 正交：无 DEEPENING 强制 | | | |
