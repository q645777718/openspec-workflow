---
capability: order-export
change: acceptance-gap-closure
status: spec'd
---

# Delta Spec: order-export（本 change 增量）

> 本文件只新增 R9（性能基准）；既有 R1–R8 见 `openspec/specs/order-export/spec.md`。同步时合并。

## Requirements

### R9 100k 性能基准（参考实现）

导出参考实现 SHALL 提供可复跑基准：至少 20 个样本，报告样本数、P50/P95/max 延迟与该次运行环境；测试 SHALL 断言 P95 ≤ 30s。报告 MUST 声明该指标只代表参考实现，不代表服务端/BFF P95。

#### Scenario: 缺少分布

- **WHEN** 基准只报告单次耗时
- **THEN** 不满足 R9

#### Scenario: 超出预算

- **WHEN** P95 > 30s
- **THEN** 性能用例失败

## Acceptance Criteria

- **AC1**：基准 JSON 含 samples/P50/P95/max/env。
- **AC2**：`test_perf_100k_p95_under_30s` 绿。
- **AC3**：报告声明范围限制。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|-----------|--------|----------|----------|-----------------|------|
| OE-R9-1 | 100k 基准与 P95 | 命令执行 | P95≤30s 且分布入证据 | Phase 3 / 测试一体化 | fatal |

## Definition of Done

- [ ] R9 有实现落点；Validation Matrix ≥1 行
- [ ] 基准脚本与结果入仓
- [ ] 报告声明仅代表参考实现
- [ ] 未扩大 Non-Goals

## R↔V

| Requirement | Validation |
|-------------|------------|
| R9 100k 性能基准 | OE-R9-1 |
