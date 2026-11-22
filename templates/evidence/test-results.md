# Test Results: <change-name>

**Change**: `<change-name>`
**Owner**: `<testing-integration 或指定人>`

> 证明测试**已执行**。`coverage-matrix` 中 `passing` 行的测试 ID **必须**出现在下方明细，且 **类型 = test**、结果为 pass/通过。
> `static-check`（如 `rg`/`grep` 模板检索）**不得**标为 coverage `passing`。
> 汇总「通过 / 失败 / 跳过」**必须**为整数，或 `N/A: <理由>`（禁止散文描述）。
> 不适用时写：`> N/A: <理由>`。

## 汇总

| 字段 | 值 |
|------|-----|
| 命令 | `<可复跑测试命令>` |
| 时间 | `<ISO 8601>` |
| commit | `<短哈希或 nogit>` |
| 通过 | `<整数>` |
| 失败 | `<整数>` |
| 跳过 | `<整数>` |
| 覆盖率 | `<行/分支 % 或 N/A: 理由>` |
| 变异分 | `<分数或 N/A: 理由>` |
| 属性用例数 | `<n 或 N/A: 理由>` |
| 证据路径 | `<相对仓库路径>` |

## 明细

| 测试 ID | 结果 | 类型 | 证据 |
|---------|------|------|------|
| `<T-001>` | pass | test | `<命令 → 输出摘要或日志路径>` |
| `<CHK-001>` | pass | static-check | `<rg/静态核对；不得计入 coverage passing>` |
