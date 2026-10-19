# Review Report: <change-name>

**Change**: `<change-name>`
**Fixed point**: `<commit/branch/tag>`
**审核范围**: `<diff command>`
**结论**: `pass` / `return-to-phase-3`
**返工模式**（`return` 时必填）：`微调回流` / `推倒重来` / `—`
**attempt**: `<整数>`
**被审产物集**: `<清单>`

## Standards

<编码规范违规 + 12 种坏味道；区分硬违规与判断项。>

### 本轴未覆盖

- <不由本轴判定的类别 + 通道>

## Spec

<规约要求缺失/部分实现、scope creep、实现错误；引用规约行。>

### 本轴未覆盖

- <不由本轴判定的类别 + 通道>

## Architecture & Risk

> 首轮 advisory：先给结论与证据，不把判断写成硬性违规。

### Finding

| # | 类别 | 位置 | 发现 | 依据（ADR/design/QAS） | 建议 |
|---|------|------|------|------------------------|------|
| A1 | ADR 一致性 / 边界 / 数据所有权 / 失败模式 / 安全 / 可运维性 / 复杂度 | … | … | … | … |

### 逐项 N/A

| 项 | 结论 | 理由 |
|----|------|------|
| ADR 一致性 | N/A | <理由> |
| 边界与耦合 | N/A | <理由> |
| … | … | … |

### 隔离状态

- 独立 sub-agent：是 / 否（显式降级）
- 只读工具：是 / 否
- 未隔离时不得宣称独立验证

### 本轴未覆盖

- <不由本轴判定的类别 + 通道>

## Operations Readiness

> 触部署 / 数据 / 契约的 change 必填；否则写“N/A + 理由”。

| 项 | 结论 | 证据 / 理由 |
|----|------|-------------|
| Rollout | … | … |
| Rollback | … | … |
| Observability | … | … |
| Capacity | … | … |
| Failure modes | … | … |
| Runbook | … | … |

## limitations

- <本结论覆盖不到的情形>
- <未解决的未知>

## 结论声明

本结论只对上述覆盖范围成立；`pass` 不等于“代码没有问题”。
