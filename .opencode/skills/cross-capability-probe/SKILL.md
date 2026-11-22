---
name: cross-capability-probe
description: >-
  Phase 0 跨能力业务交互探针：从业务点抽出能力/系统集合，追问是否存在
  A 发生 ⇒ B 必须做什么（WHEN→THEN / Policy），写入需求拆解交互表。
  适用于 /cross-capability-probe、SDD Phase 0 需求拆解、跨能力联动成文。
  不替换 grill-with-docs；不做完整 Event Storm 墙。
disable-model-invocation: true
---

# 跨能力业务交互探针（流水线薄技能）

本技能是 OpenSpec 流水线**本仓自建**层，参考 Event Storm 的 **Policy** 记法（Command → Policy → Event → 外部系统）与「触发 → 规则 → 结果」追问深度。**不** vendor 外部 Event Storm / OKF 整包技能。

## 斜杠入口

用户可显式运行 **`/cross-capability-probe`**（与 `/grill-with-docs` 同级 User-invoked）。  
流水线 Phase 0 需求拆解期间也可由主 Agent **Read 本文件**后执行（不必等模型自动调用）。

## 何时用

由 `product-manager` 在 Phase 0 需求拆解期间加载，或用户直接 `/cross-capability-probe`，命中任一：

1. 业务点表涉及 **≥2** 个能力/系统
2. 用户话术含「然后 / 就 / 通知 / 触发 / 同步 / 告警 / 回调」等联动语义
3. 接口清单已出现多个生产者/消费者，但尚无 WHEN→THEN 成文

单能力且无外部系统联动时，可跳过追问，但须在拆解文档勾选「无跨能力联动」并写理由。

## 怎么做

1. 从业务点（及用户口述）抽出 **能力/系统集合**（领域名，非路径）。
2. **一次一问**（服从本流水线 grilling 口径）：对尚未裁定的能力对，问「是否存在 A 发生 ⇒ B 必须做什么？」并给推荐答案（默认偏向：有联动须成文）。
3. 有联动 → 写入需求拆解「跨能力业务交互」表一行：`IX*` / WHEN / THEN / 源能力 / 目标能力 / 失败策略。
4. 无联动 → 勾选「无跨能力联动」+ 理由，或把「刻意不联动」写入 Non-Goals。
5. 模糊术语立即交 `domain-modeling` 写入 `CONTEXT.md`；本技能**不**批量攒术语。
6. 需求对抗清单至少保留一条探针：「是否存在两能力并列却无 WHEN→THEN？」

## 产出与边界

| 可写 | 不可写 |
|------|--------|
| 需求拆解「跨能力业务交互」表 / 无联动声明 | spec、design、execution-contract、实现代码 |
| 必要时 CONTEXT 术语（经 domain-modeling） | 完整 Event Storm 墙、OKF bundle、文件路径 |

**禁止**用「接口清单有两行」冒充业务交互已钉死。接口表管存在性；本表管触发关系。

## 非目标

- 不替换 `grill-with-docs` / `grilling` / `domain-modeling`
- 不做全量 Event Storm 工作坊或战略 context map（需要时用户显式另开会话）
- 不把「交互语义是否正确」做成机械 fatal；本技能只保证 **成文声明**；语义靠用户确认与需求对抗
