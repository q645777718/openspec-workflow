# 构成深度表: clarify-dispatch-parity

> **权威**：本文件（design 仅摘要并链接）。  
> **主笔**：`engineering-software-architect`。  
> **整表 N/A**：不适用——本 change 引入可执行门禁与验收语义。

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A  
- **理由**：—  
- **触发条件**：—

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | shallow | 仅扩展既有 CLI/校验语义，无新对外 API 契约面 | upgrade: 若新增对外公开 API 契约则升 deep | | |
| L2 | 领域/业务逻辑 | N/A | 无业务领域实体变更；仅工作流门禁语义 | | | |
| L3 | 持久化 | shallow | DecisionStore / 标记文件覆写；无新持久化模型 | upgrade: 若引入新存储 schema 则升 deep | | |
| L4 | 身份/立场 | N/A | 不改审批身份验证机制；夹具标注非原生弹窗 | | | |
| L5 | 可观测/运维 | shallow | 验收报告与 evidence JSON；无新运维面 | upgrade: 若接入生产指标则升 deep | | |
| L6 | 评价/样本 | deep | 专项单测 + 正式入口成功链夹具是本 change 主验收面 | | `tests/test_clarify_dispatch_parity.py`；`scripts/clarify_parity_accept.py`；`evidence/` | V-R1-1..V-R4-1；DoD 专项退出 0 |
| L7 | 架构加深（可选链接） | N/A | 正交：见 design 候选节；无 DEEPENING 加深 | | | |
