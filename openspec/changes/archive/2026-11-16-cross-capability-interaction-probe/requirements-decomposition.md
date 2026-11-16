# 需求拆解文档: cross-capability-interaction-probe

**需求源模式**: B（会话归档：`prd-input.md`）  
**知识库索引**: `CONTEXT.md` + `openspec/specs/` + `docs/adr/` + `AGENTS.md` + `WORKFLOW.md`

> Phase 0 出口强制产物。缺本文件（或等价成文拆解）不得进入 Phase 1。

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 |
|----|--------|------|--------|
| BP1 | 跨能力交互成文 | 需求拆解强制 WHEN→THEN 表或无联动声明 | P0 |
| BP2 | 探针技能 | 本仓自建 `cross-capability-probe` 挂 product-manager | P0 |
| BP3 | 机械形状核对 | `verify.py delivery-chain` 核对模板字段与活动拆解形状 | P0 |

## 2. 跨能力业务交互（强制）

| ID | WHEN（源事件/条件） | THEN（目标动作） | 源能力 | 目标能力 | 失败策略 | 证据/备注 |
|----|---------------------|------------------|--------|----------|----------|----------|
| IX1 | 需求拆解写出 ≥2 能力业务点且存在触发语义 | product-manager 加载探针并把 WHEN→THEN 写入交互表 | grilling/拆解 | cross-capability-probe | 未成文则不得宣称 G0 结束 | 本 change 自身示例 |
| IX2 | 活动 change 存在 requirements-decomposition.md | delivery-chain 核对交互表或无联动声明形状 | 需求拆解产物 | verify delivery-chain | FAIL + ERROR/WHY/FIX | 防空表放行 |

- [ ] 无跨能力联动（仅当业务点 ≤1 个能力，或已确认彼此无触发关系）—— 理由：

## 3. 接口清单

| 接口 | 生产者 | 消费者 | 备注 |
|------|--------|--------|------|
| 需求拆解「跨能力业务交互」节 | product-manager | Phase1 架构师 / delivery-chain | 领域语言 |
| `cross-capability-probe` skill | 流水线技能库 | product-manager | 薄技能 |
| `verify.py delivery-chain` | 校验器 | 主 Agent / CI | 形状 fatal |

## 4. 业务约束

- 不引入新编排 Phase；不 vendor 完整 Event Storm / OKF
- fatal 只卡形状与是否声明；语义正确性靠 grilling + 需求对抗
- 技能计数权威仅 AGENTS「技能清单」；允许清单同步 31 / 2 本仓自建

## 5. 风险点

| 风险 | 影响 | 缓解 |
|------|------|------|
| 用户勾选无联动逃避 | 交互仍丢失 | 对抗清单固定探针 + 多能力空表机械 FAIL |
| 运行时副本未同步 | 死文档 | DoD + 用户授权后 rsync / revision |

## 6. Non-Goals

- 不做完整 Event Storm 墙或 OKF bundle 默认产物
- 不把交互语义正确性做成 fatal 机械项
- 不新增 ACP/Codex 蜂群 runtime
