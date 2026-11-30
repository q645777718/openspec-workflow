# Architecture: workflow-final-hardening-and-acceptance

**Change**: `workflow-final-hardening-and-acceptance`
**Owner**: `engineering-software-architect`
**范围权威**: `proposal.md` / `design.md` / `docs/adr/`

> 架构说明。与 design.md 互补：偏 C4、失败、安全、可观测与演进；路径与源码不得进入规约集。

## 1. Context / Container（C4）

```text
[工程师] → [/sdd 主 Agent] → [flow_gate 阶段门禁]
                              ├→ [需求访谈/决策代理]
                              ├→ [workflow_run Cline runtime]
                              └→ [workflow_ctl verify]
[宿主 ZCode/Cursor] → [决策适配器] → [DecisionGate]
```

## 2. 关键路径时序

```text
/sdd → flow_gate.start(能力策略) → Phase0 意图卡/访谈 → G0
G0 → Phase1 设计/复用 → G2 → Phase3 dispatch→worker→candidate → G3
G3 → Phase4 独立审查 → G4 → Phase5 归档 → G5 → verify(final)
```

失败路径：gate FAIL ⇒ 停在当前阶段；worker 超时 ⇒ 明确计费语义；恢复 ⇒ 幂等键。

## 3. 数据所有权与一致性边界

| 数据 | 写权威 | 一致性 |
|------|--------|--------|
| workpad 台账 | 主 Agent（门禁行）/ 专家（自身区段） | 单一权威 |
| cost-ledger | workflow_run（带锁） | 强一致（文件锁） |
| audit.jsonl | workflow_run | 哈希链 |
| evidence.json | workflow_run | 内容哈希 |
| .decisions | decision broker | 事件链 |

## 4. 失败模式与降级

| 失败 | 降级 |
|------|------|
| CodeGraph 不可用 | DEGRADED + 兜底命令或 blocked |
| 宿主不支持 | 显式降级 / NOT_EVALUATED |
| 价格缺失 | estimate 或拒绝 |

## 5. 安全与可观测

- 审批响应绑定 decision/run/input/gate hash + 单次 nonce。
- 审计哈希链 + 证据索引哈希。
- 剩余风险：同机同权限无法完全防御（如实登记）。

## 6. 演进触发

出现跨机审批/真实账单 API 时重新评估。
