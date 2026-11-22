# Coverage Matrix: <change-name>

> 不适用时写：> N/A: <理由>；否则填表。

**Change**: `<change-name>`
**Owner**: `<testing-integration 或指定人>`
**落点提示**: 若需进入 G3 核验绑定，将填好的矩阵放在活动 change 的 `evidence/coverage-matrix.md`。

> 需求 ↔ 等价类/边界 ↔ 测试 ↔ 证据。状态建议：`planned` | `wired` | `passing` | `gap`。
> **纪律**：`passing` 行的证据不得含「（示例）」占位；测试 ID **必须**能在同 change 的 `evidence/test-results.md` 明细中找到且结果为 pass/通过。

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| `<REQ-1>` | `<等价类名>` | `<边界或负样本描述>` | `<T-001>` | L1 | `<command>` → `<关键输出摘要>` | planned |
