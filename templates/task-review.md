# Task Review: <task-id>

**Task**: `<T01>`
**Reviewer**: `<slug>`（必须 ≠ 实现者；除非另有显式修复票）
**实现者**: `<slug>`
**实际 diff**: `<命令，例如 git diff <base>..<head> -- <write-set>>`
**diff sha256**: `<40/64 hex>` / `NOT EVALUATED: <理由>`
**被审产物集**: `<文件清单>`
**测试证据**: `<evidence/T01-test-results.md>`

> 事实来源：必须读取**实际 diff** 与**对应测试输出**；不得只读实现者摘要。
> 审查资源不可用 ⇒ 写 `NOT EVALUATED + 理由`，不得写成 `pass`。

## 1. 规格符合性（Spec）

| 检查 | 结论 | 证据 |
|------|------|------|
| 需求 ↔ 设计 ↔ 任务 ↔ 实现一致 | `<pass / return / not_evaluated>` | `<spec 行 / diff 行>` |
| 未覆盖要求 | `<逐条列出或 无>` | `<...>` |
| 范围蔓延（Scope creep） | `<逐条列出或 无>` | `<...>` |

### findings

| id | 严重度 | 位置 | 状态 | 说明 |
|----|--------|------|------|------|
| F-S1 | `<P0/P1/P2/P3>` | `<file:line>` | `<open/fixed/waived>` | `<...>` |

## 2. 代码质量（Quality）

| 检查 | 结论 | 证据 |
|------|------|------|
| 可读性 / 命名 / 结构 | `<pass / return / not_evaluated>` | `<diff 行>` |
| 边界处理 / 错误路径 | `<...>` | `<...>` |
| 测试有效性（非占位断言） | `<...>` | `<测试文件行>` |
| 安全 / 维护风险 | `<...>` | `<...>` |

### findings

| id | 严重度 | 位置 | 状态 | 说明 |
|----|--------|------|------|------|
| F-Q1 | `<P0/P1/P2/P3>` | `<file:line>` | `<open/fixed/waived>` | `<...>` |

## 3. 结论

**Spec 轴**: `<pass / return / not_evaluated>`
**Quality 轴**: `<pass / return / not_evaluated>`
**总体**: `<pass / return / not_evaluated>`
**修复验证**: `<针对修复 diff 的范围化复审结果；无修复写 N/A + 理由>`

## 4. 本轴未覆盖

- `<不由本轴判定的问题类别 + 应走通道>`
