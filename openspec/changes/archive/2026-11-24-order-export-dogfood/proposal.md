# Proposal: order-export-dogfood

**Change**: `order-export-dogfood`
**范围权威**: `docs/examples/order-export/` + 本提案源材料清单
**前置**: A/B/C/D 四能力已归档；本 change 是 Change E（订单导出狗粮）

## 0. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 问题 | 四能力只有量具自证，没有一个真实业务变更把它们串起来跑通 |
| 交付 | 可运行的订单导出参考实现 + 真实测试 + 四判据 + 全流程门禁证据 |
| 不做 | 不接真实订单库、不做 UI、不做 Excel/定时导出 |
| 人读 brief | `human-brief.md`（与 design 同轮） |

## 1. Problem Statement

A/B/C/D 四能力的证据都是「校验器能抓坏样本」，没有一个同一业务变更上的端到端证明。`docs/examples/order-export` 只有设计与 planned 测试，不能证明 ambiguity-scan / selection-order / fault-derivation / implement-trace 在真实实现上同时成立。本 change 把该样例升级为可运行、可变异、可复跑的活动 change。

## 2. Proposed Solution

- 在 `examples/order_export/` 交付最小参考实现：筛选、固定列、UTF-8 BOM CSV、公式注入转义、PII 权限、容量门禁、超时、状态版本单调、审计。
- 在 `examples/order_export/tests/` 交付真实 unittest（19 例）。
- 新增定向变异脚本：旧状态覆盖新状态 ⇒ 指定用例变红。
- 四个新判据在本 change 上实际运行并留证：`ambiguity-scan`、`selection-order`、`fault-derivation`、`implement-trace`。
- 全流程 Phase 0→5：G0–G5、QC、Review、归档与共享规约同步。

## 3. Alternative Approaches Considered

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| A | 同步流式导出 | 简单、无任务表、权限一次执行 | 受 30s/连接限制 | 高 | 采纳 | 压测无法 ≤30s |
| B | 后台任务 + 对象存储 | 可超大、可重试 | 任务表/存储/权限漂移 | 中 | 否决：本样例 ≤100k | 出现 >100k 或定时导出 |
| C | 前端拼 CSV | 后端改动小 | PII 进浏览器、难达容量、易越权 | 低 | 否决：合规风险 | 不适用 |

## 4. Impact Analysis

| 影响面 | 说明 |
|--------|------|
| 模块 / 服务 | 新增参考实现模块与测试；不改流水线规则 |
| 上游 / 下游 | 输入为订单行字典；输出为 CSV bytes |
| 数据 / 契约 | 固定列 schema v1；无持久化 |
| 运维 / 部署 | 无部署；仅本地 Python 标准库 |
| 风险 | 参考实现可能被误当生产代码；文档需明确边界 |

## 5. Source Items

### 源材料条目清单

- `X1`：导出范围 = 列表同一 filter DSL
- `X2`：导出字段清单固定且可版本化
- `X3`：UTF-8 BOM + 公式注入转义
- `X4`：PII 列需 `order:export:pii`，无权限整列省略
- `X5`：单次 ≤100_000 行；超额拒绝；P95≤30s
- `X6`：超时/断开明确错误码与审计 aborted
- `X7`：每租户并发导出 ≤5
- `X8`：成功/拒绝均写审计，无 PII 正文
- `X9`：Excel 样式 / 定时导出 / 跨租户聚合不做
- `X10`：真实可运行测试 + 旧状态覆盖新状态的变异
- `X11`：四个新判据实际生效

### 全量映射表

| 源条目 | REQ ID | 内容 | 三态 | 落点/依据 |
|--------|--------|------|------|-----------|
| X1 | REQ-FILTER | 同一 filter 结果集 | 本次纳入 | 本 change 交付 |
| X2 | REQ-FIELD | 固定列 schema | 本次纳入 | 本 change 交付 |
| X3 | REQ-ENCODE | BOM + 公式转义 | 本次纳入 | 本 change 交付 |
| X4 | REQ-PII | PII 权限与列省略 | 本次纳入 | 本 change 交付 |
| X5 | REQ-CAP | 100k 上限与 30s | 本次纳入 | 本 change 交付 |
| X6 | REQ-FAIL | 超时/错误码/审计 aborted | 本次纳入 | 本 change 交付 |
| X7 | REQ-CONC | 每租户并发 ≤5 | 本次纳入 | 本 change 交付 |
| X8 | REQ-AUDIT | 审计字段与脱敏 | 本次纳入 | 本 change 交付 |
| X9 | — | Excel/定时/跨租户 | 显式范围外 | Non-Goal；第 1 次 |
| X10 | REQ-FAIL | 真实测试 + 变异 | 本次纳入 | 本 change 交付 |
| X11 | REQ-FILTER | 四判据生效 | 本次纳入 | 本 change 交付 |

### 原理上限

- **输入不可枚举**：源材料为样例文档与用户口述，若未来输入不可枚举，本闭包判据前提不成立；触发条件 = 下一轮需求源改为自由文本时。
- **源材料自身不完整**：本判据只保证「不丢已发现的源条目」，完备性上限 = 源材料完备性上限；触发条件 = 源材料提供方变更时。

## 6. Explicit Non-Goals

- 不接真实订单库或 HTTP 服务。
- 不做 UI、Excel 样式、定时/周期导出、跨租户聚合。
- 不把参考实现当生产代码。

## 7. 需求对抗清单（Phase 0 出口 · 随提案携带）

| # | 维度 | 问题 | 处置（改需求 / 接受假设 / 入 Non-Goals） |
|---|------|------|------------------------------------------|
| 1 | 隐含假设 | 导出结果与列表 filter 是否同一语义？ | 接受假设，写 REQ-FILTER + 测试 |
| 2 | 边界条件 | 100000 与 100001 行的行为？ | 写 REQ-CAP，>100k 413 |
| 3 | 验收可测 | 公式注入如何证明已转义？ | 写 T-ENC-02，断言前缀 `'` |
| 4 | 歧义表述 | 见 clarify §2′ 5 类 → Q1–Q3 | 已关闭 |
| 5 | NFR（性能/安全/…） | 30s 与 PII 如何验证？ | 写 deadline 测试与 403/有权限两例 |
