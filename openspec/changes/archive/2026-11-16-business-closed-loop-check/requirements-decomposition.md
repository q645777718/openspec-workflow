# 需求拆解文档: business-closed-loop-check

**需求源模式**: B（会话归档：`prd-input.md`）  
**知识库索引**: `CONTEXT.md` + `openspec/specs/` + `AGENTS.md` + `WORKFLOW.md`

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 |
|----|--------|------|--------|
| BP1 | 闭环 hop 证据 | AS/证据表 WIRED/BROKEN/N/A | P0 |
| BP2 | 取证技能 | `business-closed-loop-check` + CodeGraph | P0 |
| BP3 | 机械形状 | `verify.py closed-loop` | P0 |

## 2. 跨能力业务交互（强制）

| ID | WHEN（源事件/条件） | THEN（目标动作） | 源能力 | 目标能力 | 失败策略 | 证据/备注 |
|----|---------------------|------------------|--------|----------|----------|----------|
| IX1 | 跨 seam 闭环门闩票启动 | testing-integration 加载闭环技能并逐跳 explore | 闭环门闩 | business-closed-loop-check | blocked（未 init）或回流 BROKEN | |
| IX2 | hop 证据写入后 | verify.py closed-loop 核对形状 | closed-loop 证据 | verify closed-loop | FAIL+FIX | |

- [ ] 无跨能力联动—— 理由：

## 3. 接口清单

| 接口 | 生产者 | 消费者 | 备注 |
|------|--------|--------|------|
| evidence/closed-loop.md | testing-integration | G3 / verify | |
| codegraph explore | CodeGraph | 闭环技能 | |

## 4. 业务约束

- 不 vendor 外部流追踪整包；不新增编排 Phase
- fatal 只卡形状与未处理 BROKEN；图谱语义不作脚本真值

## 5. 风险点

| 风险 | 影响 | 缓解 |
|------|------|------|
| 假 WIRED | 假绿 | Maker≠Checker；禁止「模块都在」 |
| CodeGraph 不可用 | 阻塞 | blocked / 降级出口 |

## 6. Non-Goals

- 全仓自动发现业务流
- 业务语义正确性的机械 fatal
