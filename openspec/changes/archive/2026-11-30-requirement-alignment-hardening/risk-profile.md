# Risk Profile: requirement-alignment-hardening

**声明档位**: `high`

## 1. 变更概览

| 项 | 值 |
|---|---|
| 受影响能力数 | 2（requirements、decision） |
| 受影响模块数 | 5（flow_gate/verify/decision/context + 宿主适配） |
| 改变对外接口 | 是（CLI/门禁行为） |
| 改变数据 | 是（ledger/基线/状态） |
| 权限/安全 | 是（伪造确认/审批） |
| 并发/分布式 | 是（访谈恢复/多 Agent） |

## 2. 风险信号表

| signal-id | 类别 | 是否命中 | 证据 | 影响 |
|---|---|---|---|---|
| authz | 权限/身份 | 是 | decision trust/hash | 伪造确认 |
| security | 安全 | 是 | L3 hash-bound | 绕过审批 |
| irreversible | 不可逆 | 否 | 无删除/发布 | — |
| public-api-compat | 契约兼容 | 是 | 新 CLI/门禁 | 旧 change 兼容 |
| concurrency-distributed | 并发 | 是 | 访谈恢复/多 Agent | 状态错配 |
| cross-module | 跨模块 | 是 | 需求→设计→实现→测试 | 接线失效 |
| user-facing | 交互 | 是 | 宿主原生提问 | 阻塞/误确认 |
| observability | 可运维 | 是 | 证据/审计 | 不可复跑 |
| test-infra | 测试 | 是 | 12 场景/A-B | 无负样本 |
| data-migration | 数据迁移 | 否 | 无 DB | — |
| pii | 隐私 | 否 | 需求文本元数据 | 低 |
| payment | 支付 | 否 | 不涉及 | — |
| infra-runtime | 基础设施 | 是 | 宿主适配器 | 环境差异 |
| docs-only | 纯文档 | 否 | 含代码/门禁 | — |
| typo-only | 纯拼写 | 否 | 同上 | — |
| isolated-util | 孤立工具 | 否 | 跨模块 | — |

## 3. 档位判定

- 计算档位: `high`
- 声明档位: `high`
- 一致: `true`
- 升级理由: authz/security/user-facing/cross-module 硬信号
