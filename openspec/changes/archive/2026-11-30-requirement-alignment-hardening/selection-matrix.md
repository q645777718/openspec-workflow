# Selection Matrix: requirement-alignment-hardening

**Change**: `requirement-alignment-hardening`
**Owner**: `engineering-software-architect`
**决策对象**: 访谈状态/台账/基线的落点与存储

## 0. 选型顺序（四步闸）

| 步 | 动作 | 退出条件 | 本次证据 | 缺口与去向 |
|---|---|---|---|---|
| ① | 明确决定因素 | 硬约束可判定 | RA01–RA15；不可绕过/可恢复/复用 | 无 |
| ② | 查本地实现 | 沿用 vs 最小扩展判定 | decision/session/context 已有 | 无 |
| ③ | 外查 | 未触发：本仓已有同类实现 | 未触发：理由=现有 control-plane 模式 | 无 |
| ④ | 最小实验 | 假设验证 | W0 测试 30 项通过 | 无 |

## 1. 评价标准

| 标准 | 来源（QAS/约束） | 权重 | 硬/软 | 说明 |
|---|---|---|---|---|
| 不可绕过 | 需求 RA11/RA14 | 5 | 硬 | 门禁+决策绑定 |
| 复用现有 | 仓库约束 | 5 | 硬 | 不新建状态源 |
| 可恢复/追溯 | 需求 RA06/RA07 | 4 | 软 | 状态/哈希/来源 |
| 迁移成本 | 工程约束 | 3 | 软 | 旧 change 兼容 |

## 2. 候选

| 候选 | 做法 | 优点 | 失败模式 | 运维成本 | 迁移成本 | 可逆性 |
|---|---|---|---|---|---|---|
| A | 沿用现状：提示词+零散文档 | 无代码 | 无法拒绝伪造/跳阶段 | 低 | 低 | 可逆 |
| B | 最小扩展：复用 decision/session + JSON ledger | 可测/可门禁 | 需维护 ledger | 低 | 低 | 可逆 |
| C | 新访谈服务 | 强隔离 | 过重、与单机控制面冲突 | 高 | 高 | 难逆 |

## 3. 加权评分

| 标准 | 权重 | A | B | C |
|---|---|---|---|---|
| 不可绕过 | 5 | 1 | 5 | 4 |
| 复用现有 | 5 | 2 | 5 | 2 |
| 可恢复/追溯 | 4 | 2 | 4 | 4 |
| 迁移成本 | 3 | 5 | 4 | 1 |
| **加权分** | — | 38 | 78 | 49 |

## 4. 敏感性

不敏感：提高迁移成本权重，B 仍胜出；只有要求跨机共享时才考虑 C。

## 5. Kill criteria

- 不可绕过不满足即淘汰；不得新建第二状态源。

## 6. Spike（目标/方法/结果/结论）

- **目标**：验证 ledgers + 门禁 + 决策哈希绑定
- **方法**：`unittest tests.test_requirements tests.test_requirement_gate tests.test_ra_scenarios`
- **结果**：30 项 OK
- **结论**：推进 B

## 7. ADR（链接/决策/Consequences/Revisit Triggers）

- **链接**：docs/adr/0001-single-authoritative-state-and-reconcile.md
- **决策**：B（JSON ledger + 复用 decision/session）
- **Consequences**：新增 `wf/requirements.py` 与 CLI
- **Revisit Triggers**：跨机共享访谈状态时重开
