# Design: requirement-alignment-hardening

## 0′. 扫读摘要
把需求访谈做成状态机 + 台账 + 门禁：状态可恢复、问题先分类、对抗独立、基线 hash 绑定、变更可失效。

## 1. Architecture Overview
- InterviewStore：复用 decision store/session resume 的原子写与校验语义。
- QuestionLedger/AssumptionLedger/RequirementBaseline：结构化 JSON + 版本/哈希。
- AdversarialReview：独立角色产出 findings（阻塞/澄清/可探索/建议/延后）。
- G0 Gate：入口检查基线、阻塞项、确认、对抗、哈希。
- ChangeImpact：需求版本变化 → 受影响确认/设计/任务/测试失效。

## 候选方案与取舍

| 候选 | 决策因素 | 可逆性 | 否决/改选 |
|---|---|---|---|
| A 复用 decision/session（采用） | 现有 hash/trust/恢复 | 高 | 若需跨机共享再改 B |
| B 新建访谈服务 | 隔离强 | 低 | 与单机控制面冲突 |
| C 仅提示词 | 成本低 | 高 | 无法拒绝伪造 |

## 机制如何支撑（业务落地支撑）

| 业务结果 | 机制 | 验收 |
|---|---|---|
| 访谈可恢复 | state + decision/session | V1-R6-1 |
| 来源不混淆 | ledger 来源枚举 | V1-R7-1 |
| 无共识不设计 | G0 入口强制 | V1-R11-1 |
| 变更失效 | 版本链 + impact | V1-R12-1 |

## 质量属性 / QAS

| QAS | 刺激 | 响应 | 度量 | 机制 | fitness check |
|---|---|---|---|---|---|
| 不可绕过 | 伪造确认/跳阶段 | 拒绝 | 负样本 100% | G0 + DecisionGate | `python3 -m unittest tests.test_ra_gate` |
| 可恢复 | 中断 | 恢复已确认问题 | 不重复提问 | state + hash | `test_ra_state_resume` |
| 可追溯 | 来源审计 | 来源类型+证据 | 每条 REQ 可追溯 | ledger | `verify.py trace` |
| 预算受控 | 长访谈 | 风险驱动深度 | 简单需求少问 | policy | `python3 -m unittest tests.test_ra_scenarios` 场景11 |

## 4. Seams
- 入口 seam：flow_gate Phase 0/1。
- 决策 seam：DecisionGate（L2/L3、hash-bound）。
- 上下文 seam：context_governance（需求基线作为 change 级知识）。
- 宿主 seam：adapters（ZCode 实测，其余 NE）。

## 6. Failure Modes
| 失败 | 影响 | 处置 |
|---|---|---|
| 伪造确认 | 错误基线 | 无 response/trust ⇒ 拒绝 |
| 阻塞项未关 | 带缺陷进设计 | G0 blocked |
| 变更未失效 | 旧设计复用 | impact 标记失效 |
| 宿主不可用 | 无法确认 | blocked + 三段式 |

## 10. W0
W0 = 用临时 change 走通“访谈 → 台账 → 对抗 → 基线 → G0 → Phase 1 拒绝/放行”的最小链路；负样本 = 伪造确认/删除对抗必失败。

## 11. Revisit
- 跨机恢复需求出现时扩展 session。
- 宿主能力升级时更新 probe/H 等级。
