---
capability: order-export
change: order-export-dogfood
status: synced
---

# Capability: order-export

## Purpose

为「筛选后导出 CSV」提供可运行的参考行为：同租户同筛选、固定列、PII 权限裁剪、容量与超时门禁、公式注入转义、状态版本单调与审计。

## Requirements

### R1 筛选与租户隔离

系统 SHALL 按 filter 的 tenant 与列表同一 filter 选择订单；不得返回其他租户的订单。认证/鉴权边界不在参考实现范围（由调用方保证 filter tenant 已授权）。

#### Scenario: 跨租户数据

- **WHEN** 数据含 tenant B，而 filter tenant=A
- **THEN** 结果 0 行，且不泄露 tenant B 订单号

### R2 固定列 schema

系统 SHALL 只输出声明列；请求未知列 SHALL 以 400 拒绝。

#### Scenario: 未知列

- **WHEN** 请求列包含未声明字段
- **THEN** 返回 400，不生成 CSV

### R3 UTF-8 BOM 与公式转义

系统 SHALL 输出 UTF-8 BOM CSV；以 `= + - @` 开头的单元格 SHALL 加前缀转义。

#### Scenario: 公式注入

- **WHEN** 单元格值为 `=SUM(A1:A2)`
- **THEN** 输出以 `'` 前缀转义，不原样写出可执行公式

### R4 PII 权限

系统 SHALL 在无 PII 权限时拒绝请求 PII 列，或以 403 拒绝；有权限时输出明文。

#### Scenario: 无权限

- **WHEN** 无 PII 权限且请求 phone/address
- **THEN** 403，不生成含明文的 CSV

### R5 容量与超时门禁

系统 SHALL 在行数超过 100_000 时以 413 拒绝；超过 30s deadline 时以 408 拒绝；不得静默截断。

#### Scenario: 超限

- **WHEN** 结果 100001 行
- **THEN** 413，文件不完整或不存在

#### Scenario: 超时

- **WHEN** 生成超过 deadline
- **THEN** 408，不返回成功 CSV

### R6 状态版本单调

系统 SHALL 按版本单调应用状态事件；旧版本事件不得覆盖新状态。

#### Scenario: 旧事件

- **WHEN** 当前 version=2 paid，收到 version=1 pending
- **THEN** 状态仍为 paid

### R7 并发门禁

系统 SHALL 对每租户并发导出限制 ≤5；第 6 路 SHALL 被拒绝。

#### Scenario: 第 6 路

- **WHEN** 同一租户已有 5 路在飞
- **THEN** 第 6 路 acquire 返回 false

### R8 审计脱敏

系统 SHALL 对成功/拒绝写审计条目，包含 tenant/actor/row_count/filter_hash/status；不得写 PII 正文。

#### Scenario: 审计无 PII

- **WHEN** 写审计条目
- **THEN** 字符串中不出现手机号等 PII 正文

### R9 100k 性能基准（参考实现）

系统 SHALL 提供可复跑基准：至少 20 个样本，报告样本数、P50/P95/max 延迟与运行环境；性能用例 SHALL 断言 P95 ≤ 30s。该指标只代表参考实现，不代表服务端/BFF P95。

#### Scenario: 样本不足

- **WHEN** 基准只报告单次耗时或少於 20 个样本
- **THEN** 不满足 R9

#### Scenario: 超出预算

- **WHEN** P95 > 30s
- **THEN** 性能用例失败

## Acceptance Criteria

- **AC1**：20 个 unittest 全绿（含 100k 参考实现 P95 基准）。
- **AC2**：定向变异（去掉状态版本守卫）使指定用例变红。
- **AC3**：四个新判据在本 change 上实际 PASS。
- **AC4**：全量校验 FAIL=0，证据含命令与输出。
- **AC5**：100k 参考实现基准含 20 样本、P50/P95/max 与环境；红样本不覆盖绿证据。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|-----------|--------|----------|----------|-----------------|------|
| OE-R1-1 | 筛选与租户隔离 | 测试输出 | 跨租户 0 行 | Phase 3 / 测试一体化 | fatal |
| OE-R2-1 | 固定列 schema | 测试输出 | 未知列 400 | Phase 3 / 测试一体化 | fatal |
| OE-R3-1 | BOM 与公式转义 | 测试输出 | BOM 头 + 前缀转义 | Phase 3 / 测试一体化 | fatal |
| OE-R4-1 | PII 权限 | 测试输出 | 无权限 403 | Phase 3 / 测试一体化 | fatal |
| OE-R5-1 | 容量门禁 | 测试输出 | 100001 行 413 | Phase 3 / 测试一体化 | fatal |
| OE-R6-1 | 超时与状态单调 | 测试输出 + 变异 | 408；旧事件不回退 | Phase 3 / 测试一体化 | fatal |
| OE-R7-1 | 并发门禁 | 测试输出 | 第 6 路拒绝 | Phase 3 / 测试一体化 | fatal |
| OE-R8-1 | 审计脱敏 | 测试输出 | 审计无 PII 正文 | Phase 3 / 测试一体化 | fatal |
| OE-R9-1 | 100k 基准 | 测试输出 + 基准 JSON | 20 样本 P95≤30s | Phase 3 / 测试一体化 | fatal |

## Definition of Done

- [x] 9 条 Requirement 都有验证行
- [x] 20 个 unittest 全绿（含 100k 基准）
- [x] 100k 基准含 20 样本与 P50/P95/max
- [x] 定向变异让指定用例变红
- [x] 四个新判据 PASS
- [x] 全量校验 FAIL=0，证据含命令
- [x] 共享规约同步已纳入 Phase 5（归档时执行）

## R↔V

| Requirement | Validation |
|-------------|------------|
| R1 筛选与租户隔离 | OE-R1-1 |
| R2 固定列 schema | OE-R2-1 |
| R3 BOM 与公式转义 | OE-R3-1 |
| R4 PII 权限 | OE-R4-1 |
| R5 容量与超时门禁 | OE-R5-1, OE-R6-1 |
| R6 状态版本单调 | OE-R6-1 |
| R7 并发门禁 | OE-R7-1 |
| R8 审计脱敏 | OE-R8-1 |
| R9 100k 性能基准 | OE-R9-1 |
