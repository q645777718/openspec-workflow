# Proposal: cross-capability-interaction-probe

## Why

自然语言常把「A 有问题就通知 B」拆成两个并列能力，中间缺 Policy。Phase 0 现有拆解有业务点与接口清单，但**不强制** WHEN→THEN，导致 G0 可在无业务交互成文时放行。

## What Changes

- 需求拆解模板强制「跨能力业务交互」节 + 无联动声明
- Phase 0 步骤 ⑤′ + G0 出口条件；AGENTS 决策句（fatal 形状）
- 自建 skill `cross-capability-probe`；技能口径 30→31（本仓自建 1→2）
- `verify.py delivery-chain`：模板字段 + 活动拆解形状
- 词汇表术语；`agent-delivery-chain` / `doc-config-governance` 规约同步

## Capabilities

| Capability | Change |
|------------|--------|
| agent-delivery-chain | R1/R8 扩展跨能力交互出口与机械核对 |
| doc-config-governance | 技能计数允许清单 31 / 2 本仓自建 |

## Out of Scope

- 完整 Event Storm 工作坊默认化
- 交互语义正确性的机械 fatal
- 新编排 Phase / 外部蜂群 runtime

## 需求对抗（摘要）

1. 两能力并列无 WHEN→THEN → **改需求**：强制表或无联动声明  
2. 用接口行冒充交互 → **禁止**（模板与探针纪律）  
3. 语义对错能否脚本化 → **接受假设**：不可复算 ⇒ 非 fatal  
4. 是否 vendor event-storm → **Non-Goals**  
5. NFR：不增加编排阶段 → **接受**
