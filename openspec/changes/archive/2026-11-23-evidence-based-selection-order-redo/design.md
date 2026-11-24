# Design: evidence-based-selection-order-redo

## 扫读摘要

| 项 | 内容 |
|----|------|
| 问题 | 选型跳过本地直接外查 |
| 方案 | §0 四步闸 + selection-order advisory |
| 不做 | 第二套选型文档；强制每次外查；替代 ADR |

## 0. 设计会话进度

| 步 | 产出 | 关注 | 状态 |
|----|------|------|------|
| S1 | 范围与 Non-Goals | 不新开文档体系 | human-ok |
| S2 | §0 + design 列 | 本地优先 | human-ok |
| S3 | 风险 | 形状≠真实选型质量 | human-ok |
| S4 | 任务切片 | T00–T04 | human-ok |
| S5 | AS 同轮 | AS-SO* | human-ok |

## 1. Context

规则集增强；无业务运行时模块。预落模板 §0 / design 两列已存在，本 change 收口校验器与接线。

## 2. Goals / Non-Goals

见 proposal。

## 3. 候选方案与取舍

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 | 证据来源（本地 / 外查 / 实验） | 本地满足硬约束?（是 / 否 / 部分） |
|------|----------|------|------|--------|-----------------|--------------|--------------------------------|----------------------------------|
| 沿用现状（无顺序闸） | 零改动 | 无成本 | 外查无纪律 | 高 | 否决：不满足可机判本地优先 | 若废除量具 | 本地：既有 selection fatal | 否 |
| 最小扩展（§0 + advisory） | 指令 B | 可复跑 | 写作成本 | 高 | 采纳 | 误伤过多则收窄 | 本地：模板已有 §0；实验：selftest | 是 |

## 3′. 机制如何支撑（业务落地支撑）

主路径 N/A：无面向用户业务结果；机制支撑选型纪律本身。

## 4. Seams

| Seam | 位置 | Interface 要点 | 删除测试 | 影响面证据（→ architecture-fitness） | 下游实现票（T-id） |
|------|------|----------------|----------|--------------------------------------|---------------------|
| S1 | 选型矩阵模板 ↔ 校验器 | §0 四行约定 | 删 §0 ⇒ selection-order FAIL | N/A: 无跨模块业务图；量具自证 | T00,T01 |
| S2 | 规则层 ↔ 命令表 | 子命令双入口 | 删命令表行 ⇒ commands FAIL | N/A: 文档接线 | T02 |

## 5. Decision Records

| 决策 | 候选 | 裁决 | 理由 | ADR |
|------|------|------|------|-----|
| D1 | fatal / advisory | advisory | 形状核；真实性语义 | — |

## 6. Failure Modes and Blast Radius

| 失败模式 | 触发条件 | 影响范围 | 检测信号 | 缓解 / 补偿 |
|----------|----------|----------|----------|-------------|
| NameError 半截注册 | 只注册无函数 | 全仓 verify 崩 | import | 本 change 补函数 |
| 假绿外查 | 无「改变」 | 选型不可追责 | selftest | ③ 机判 |

### 结构影响面证据（CodeGraph）

| 字段 | 值 |
|------|-----|
| 触发？ | N/A + 理由：规则集模板/校验器变更，无目标仓运行时模块边界变更 |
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
| QAS-1 | 缺 §0 | FAIL(strict) | selftest 抓住 | selection-order | `python3 scripts/verify.py selftest` |
| QAS-2 | 本 change §0 齐 | PASS | selection-order | 模板纪律 | `python3 scripts/verify.py selection-order --change evidence-based-selection-order-redo --strict` |

## 10. Walking Skeleton

W0 N/A — 无 Walking Skeleton 义务；量具自证。
