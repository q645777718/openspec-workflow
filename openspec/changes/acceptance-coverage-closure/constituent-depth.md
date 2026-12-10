# 构成深度表: acceptance-coverage-closure

> **权威**：本文件（design 仅摘要并链接）。  
> **主笔**：`engineering-software-architect`。  
> **整表 N/A**：不适用——本 change 引入可执行完成闭包。

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A  
- **理由**：—  
- **触发条件**：—

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | shallow | 扩展既有完成入口语义，无新对外业务 API | upgrade: 若新增对外公开 API 契约则升 deep | | |
| L2 | 领域/业务逻辑 | N/A | 无业务领域实体变更；仅完成判定控制面 | | | |
| L3 | 持久化 | shallow | `.flow` 台账 JSON；无新业务存储模型 | upgrade: 若引入新存储 schema 则升 deep | | |
| L4 | 身份/立场 | N/A | 不改审批身份验证；夹具非原生弹窗 | | | |
| L5 | 可观测/运维 | shallow | 短报 + evidence JSON；无新运维面 | upgrade: 若接入生产指标则升 deep | | |
| L6 | 评价/样本 | deep | S1–S7 单测与正式入口验收是主验收面 | | `tests/test_acceptance_coverage_closure.py`；`scripts/acceptance_closure_accept.py`；`evidence/` | V-R1-1..V-R5-1；DoD |
| L7 | 架构加深（可选链接） | N/A | 无 DEEPENING；候选见 design | | | |
