# Review Report: <change-name>

**Change**: `<change-name>`
**Fixed point**: `<commit/branch/tag>`
**审核范围**: `<diff command>`
**结论**: `pass` / `return-to-phase-3`
**返工模式**：`微调回流` / `推倒重来` / `—`
（`return` 时必填）
**attempt**: `<整数>`
**被审产物集**: `<清单>`
**review_mode**: `fresh-session` / `delegated-no-memory-subagent` / `degraded`
**delegation_decision**: `dec-...`（`delegated-no-memory-subagent` 时必填）
**context_inheritance**: `none`（`delegated-no-memory-subagent` 时必填）
**shared_inputs**: `<文件>:<sha256>`, ...（`delegated-no-memory-subagent` 时必填）
**identity_verified**: `true` / `false`

## Standards

<编码规范违规 + 12 种坏味道；区分硬违规与判断项。>

### 本轴未覆盖

- <不由本轴判定的类别 + 通道>

## Spec

<规约要求缺失/部分实现、scope creep、实现错误；引用规约行。>

### 追踪链核对

> 权威 = `evidence/requirement-trace.md`；机械核 = `python3 scripts/verify.py trace`（advisory）。缺失/冲突逐条写在此处，不得以「实现看起来对」替代。

| 链路 | 结论 | 证据 / 缺口 |
|------|------|-------------|
| INT → REQ | pass / fail | … |
| REQ → design / ADR / selection | pass / fail | … |
| REQ → task → AS / 测试 | pass / fail | … |
| 测试证据 → REQ | pass / fail | … |

### 本轴未覆盖

- <不由本轴判定的类别 + 通道>

## Architecture & Risk

> 首轮 advisory：先给结论与证据，不把判断写成硬性违规。  
> **必须**引用同 change 的 `architecture-fitness` 证据（约束 / QAS fitness / Seam 影响面 / ADR 一致性）；若无该文件或本轴不适用，写 **N/A + 理由**（不得省略）。

### architecture-fitness 引用

| 项 | 结论 | 证据指针 / N/A 理由 |
|----|------|---------------------|
| 适应度表存在或合法 N/A | … | `architecture-fitness` / N/A: … |
| 高优 QAS fitness | … | §2 … |
| Seam 影响面 | … | §3 … |
| ADR 一致性 | … | §4 … |

### Finding

| # | 类别 | 位置 | 发现 | 依据（ADR/design/QAS/architecture-fitness） | 建议 |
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

## 代码质量度量

> **必须**引用同 change 的 `evidence/quality-metrics`（或根级 `quality-metrics`）命令与结果；无文件或整表 N/A 时写 **N/A + 理由**。

| 度量 | 结论 | 证据指针 / N/A 理由 |
|------|------|---------------------|
| lint | … | … |
| 复杂度 | … | … |
| 重复率 | … | … |
| 公共 API 文档 | … | … |
| 依赖/安全 | … | … |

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
