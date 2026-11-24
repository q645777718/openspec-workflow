# Design: implementation-handoff-actions

## 0. 设计会话进度

| 步 | 产出 | 关注 | 状态 |
|----|------|------|------|
| S1 | 范围与 Non-Goals | 不改 implement | human-ok |
| S2 | §4 Seams + 契约 | 下游 T-id 列 | human-ok |
| S3 | 风险 | 形状≠真实 | human-ok |
| S4 | 任务切片 | T00–T04 | human-ok |
| S5 | AS 同轮 | AS-H* | human-ok |

## 1. Context

规则集增强；无业务运行时模块。

## 2. Goals / Non-Goals

见 proposal。

## 3. 候选方案与取舍

| 候选 | 决策因素 | 优点 | 代价 | 可逆性 | 结论 | 否决理由 | 改选触发 |
|------|----------|------|------|--------|------|----------|----------|
| 沿用现状（口头交接） | 零改动 | 无成本 | 不可机判 | 高 | 否决 | 不满足可复跑交接 | 若废除量具 |
| 最小扩展（模板三块 + advisory 核） | 指令 D | 可复跑 | 写作成本 | 高 | 采纳 | — | 误伤业务票过多则收窄 |

## 3′. 机制如何支撑（业务落地支撑）

主路径 N/A：无面向用户业务结果。

## 4. Seams

| Seam | 位置 | Interface 要点 | 删除测试 | 影响面证据（→ architecture-fitness） | 下游实现票（T-id） |
|------|------|----------------|----------|--------------------------------------|---------------------|
| S1 | 契约模板 ↔ 校验器 | 三块标题约定 | 删标题 ⇒ implement-trace FAIL | N/A: 无跨模块业务图；量具自证 | T00,T01 |
| S2 | 规则层 ↔ 命令表 | 子命令双入口 | 删命令表行 ⇒ commands FAIL | N/A: 文档接线 | T02 |

## 5. Decision Records

| 决策 | 候选 | 裁决 | 理由 | ADR |
|------|------|------|------|-----|
| D1 | fatal / advisory | advisory | 真实性语义 | — |

## 6. Failure Modes and Blast Radius

| 失败模式 | 触发条件 | 影响范围 | 检测信号 | 缓解 / 补偿 |
|----------|----------|----------|----------|-------------|
| 票头无法解析 | 改名 | 漏核 | selftest | 固定 Txx |
| 误用整表 N/A | 业务票偷懒 | 假绿 | 审查 | 语义审查声明 |

### 结构影响面证据（CodeGraph）

| 字段 | 值 |
|------|-----|
| 触发？ | N/A + 理由：规则集模板/校验器变更，无目标仓 Seam/跨进程 |
| 查询 | — |
| 命令 | — |
| 摘要 | — |
| 对设计的含义 | 以 verify selftest 为量具自证 |

## 7. API / Contract Changes

跨端契约适用？否（N/A 理由：无 FE/BE 运行时接口）

## 8. Data Model Changes

N/A：无持久化。

## 9. 质量属性 / QAS

| ID | 刺激 | 响应 | 度量 | 机制 | fitness check |
|----|------|------|------|------|---------------|
| QAS-1 | 契约缺改前块 | 检出 FAIL(strict) | selftest 抓住 | implement-trace | `python3 scripts/verify.py selftest` |
| QAS-2 | 实现票齐三块 | PASS | 本 change 契约 | 模板纪律 | `python3 scripts/verify.py implement-trace --change implementation-handoff-actions --strict` |

## 10. Walking Skeleton

W0 N/A — 无跨进程；量具自证。
