# 构成深度表: trusted-evidence-and-reuse-precision

> **权威**：本文件（design 仅摘要并链接）。  
> **主笔**：`engineering-software-architect`；对抗者可攻漏层/错标 shallow。  
> **与 DEEPENING 正交**：模块接口加深不在本表 fatal。  
> **整表 N/A**：不适用（本 change 引入可执行行为与新产物语义）。

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A  
- **理由**：不适用（见上）  
- **触发条件**：—

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | deep | `verify_applied`/门禁拒绝语义与证据结构是下游契约 | | `evidence/test-results.md` | VM-R1-1..9 |
| L2 | 领域/业务逻辑 | deep | 复用判定与能力授权是核心业务规则 | | `tests/test_trusted_evidence_and_legacy.py` | VM-R3-1..4、VM-R2-1..6 |
| L3 | 持久化 | deep | 签名证据存储与登记文件的完整性决定信任 | | `evidence/security-analysis.md` | VM-R1-8、VM-R2-4 |
| L4 | 身份/立场 | deep | legacy 授权绑定 change/工作区/能力子集 | | `openspec/legacy-registry.json`；`legacy_ctl verify` | VM-R2-2..5 |
| L5 | 可观测/运维 | shallow | 拒绝原因文本已足够诊断；未建指标/告警 | upgrade: 当拒绝量或误拒需要运营观测时增加结构化指标 | | |
| L6 | 评价/样本 | deep | 正反样本是关闭缺陷的唯一证据 | | `acceptance-samples.md`；`evidence/test-results.md` | VM-R1..T4 全部 |
| L7 | 架构加深（可选链接） | N/A | 正交：见 design DEEPENING/候选节 | | | |
