# 验收样本集: completion-verification

**产出者**: `testing-acceptance-author`  **消费方**: Phase 3 实现专家（测试的来源）
**说明**: `AS-<判据>`（正常）/ `AS-<判据>-B`（边界/异常）。

| 判据 | 正常路径（输入 → 预期） | 边界/异常路径（输入 → 预期） |
|---|---|---|
| `V11-R1-1` | 五门齐备 + 表述约束 → 通过 | 删「自洽门」或表述约束 → `FAIL` |
| `V11-R2-1` | 表头含 `verified` + 写权含「执行者不可写」→ 通过 | 写权写成「执行者可写」→ `FAIL` |
| `V11-R2-2` | `pass` + `verified=true` → 通过 | `pass` + `verified=false`（或删列）→ `FAIL` |
| `V11-R3-1` | 改名 + 有申报行 → 不判 drift | 改名 + 无申报行 + 差集非空 → 判 drift |
| `V11-R4-1` | 机械 fatal / 主观 advisory + `limitations` 段 → 通过 | 强度设 fatal 或删 `limitations` → `FAIL` |
| `V11-X-1` | 4 术语含 `_Avoid_` → 通过 | 缺 `_Avoid_` → `FAIL` |

## 未覆盖项（如实登记）
- **「证据强度 / oracle 独立性」** —— 无机械判据（advisory），本文件不为其提供必过/必失败样本。
- **oracle 本身错 / 规约本身错 / 未登记的未知** —— 原理上限（提案 §8），本文件不覆盖。
