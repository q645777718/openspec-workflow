# Architecture Fitness: workflow-final-hardening-and-acceptance

**Change**: `workflow-final-hardening-and-acceptance`
**用途**: 可复跑架构适应度证据（约束 / QAS fitness / Seam 影响面 / ADR 一致性）。
**分级**: 默认 advisory；`verify.py architecture-fitness --strict` 升 FAIL。

## 1. 架构约束

| ID | 约束 | 来源 | 可执行核对 | 频率 |
|----|------|------|------------|------|
| C1 | 强制能力不得由普通配置关闭 | design D1 | `python3 -m unittest tests.test_final_hardening.CapabilityPolicyTests` | 每次改动 |
| C2 | 成本必须同时受 token 与金额预算约束 | design D3 | `python3 -m unittest tests.test_final_hardening.CostGovernanceTests` | 每次改动 |
| C3 | 复用必须基于符号证据 | design D4 | `python3 -m unittest tests.test_final_hardening.ReuseVerificationTests` | 每次改动 |
| C4 | 强制隔离不可被显式弱化 | design D5 | `python3 -m unittest tests.test_final_hardening.ContextIsolationTests` | 每次改动 |
| C5 | 空证据不得通过 verify | design D6 | `python3 -m unittest tests.test_final_hardening.AuditEvidenceTests` | 每次改动 |

## 2. QAS fitness（命令 + 频率）

| QAS | 命令 | 频率 / 断言 | 证据指针 |
|-----|------|-------------|----------|
| QAS-1 可审计 | `python3 -m unittest tests.test_final_hardening.AuditEvidenceTests` | 每次改动；断言：空/缺 ⇒ 非 0 | `evidence/test-results.md` |
| QAS-2 并发/幂等 | `python3 -m unittest tests.test_final_hardening.CostGovernanceTests.test_concurrent_reserve_cannot_exceed_budget` | 每次改动；断言：总额不超预算 | `evidence/cost-governance-results.json` |
| QAS-3 安全 | `python3 -m unittest tests.test_unified_decision` | 每次改动；断言：重放拒绝 | `evidence/host-interaction-results.json` |

## 3. Seam 影响面

| Seam | 触发？ | 命令（CodeGraph 或兜底） | 输出摘要 | N/A 理由（若 N/A） |
|------|--------|--------------------------|----------|-------------------|
| S1 verify CLI 语义 | 是 | 兜底：`python3 scripts/verify.py commands`（CodeGraph DEGRADED） | 子命令 48 / 命令表 48，接线可复算 | — |
| S2 flow_gate 能力策略 | 是 | 兜底：`python3 scripts/verify.py guard --strict` | 核对 4 个活动 change，门禁接线存在 | — |
| S3 决策/审批 | 是 | 兜底：`python3 scripts/decision_ctl.py selfcheck --change-dir openspec/changes/workflow-final-hardening-and-acceptance` | 决策库自校验通过 | — |
| S4 账本/审计存储 | 是 | 兜底：`python3 -m unittest tests.test_final_hardening.CostGovernanceTests` | 账本幂等与哈希链断言 | — |

## 4. ADR 一致性

| ADR | 一致性 | 说明 |
|-----|--------|------|
| ADR-0004（术语分层） | 一致 | 不新增机制术语 |
| ADR-0005（动态派发） | 一致 | 未改派发语义 |
| ADR-0007（决策编排） | 一致 | 仅强化绑定与门禁 |

- 结论：本 change 不引入新的架构决策，沿用现有 ADR；无冲突。
