---
status: accepted
date: 2026-11-05
---

# 规则层 Command 式派发，不引入图编排运行时

**背景**：支援角色与跨阶段回流需要比「人脑记按需表」更可审计的动态选角。外部参考（LangGraph）提供 `Command`（状态+下一跳）与 `Send`（并行 fan-out）。本流水线已有铁律：单一权威状态在 workpad、串行派发、WIP=1、不做第二编排运行时（交付链 Non-Goals）。

**决策**：在规则层引入 **Command 式动态派发**——声明式派发表 + 主 Agent 独占「下一跳 Command」+ 校验器形状核对。明确 **不**引入 LangGraph/ACP/Codex 等图编排运行时；**不**采纳 Send 式并行 fan-out；**不**把阶段主责改成运行时选举。

**后果**

- 正面：支援/回流下一跳可审计、可机械抓表外派发；与 workpad 单一状态源、串行铁律兼容。
- 正面：与既有「不做第二编排运行时」Non-Goals 一致，避免双状态源。
- 负面：无并行吞吐；漏派语义 V1 不机判，仍依赖 advisory 记录。
- 负面：派发表与 Routing Rules 边界必须纪律维护，否则双源漂移。

**被否方案**

- *引入 LangGraph 运行时*：第二状态源；与 ADR-0001 及交付链 Non-Goals 冲突。
- *Send 并行 fan-out*：需改串行/WIP=1 状态机语义，须另开 change + ADR。
- *LLM 无表自由路由*：不可复算，无法做 fatal 形状核对。

**Revisit Triggers**

1. 用户或规则变更显式要求放宽「禁止并行派发」并另立台账并发纪律时 → 新开 change 评估 Send/并行 ADR。  
2. 规则集允许「编排运行时作为第二状态源」时 → 重新评估图引擎。  
3. 漏派导致连续 ≥2 次交付事故且 advisory 记录不足时 → 评估升级「硬事件必有 Command」机判（原 Phase 0 Q9-B）。
