# Open Questions: intent-adaptive-intake

> 与 `clarify.md` §3 问题卡对齐。本 change 高影响问题均已关闭。

| ID | 状态 | 问题摘要 | 结论 |
|----|------|----------|------|
| Q1 | closed | intake/trace 默认 fatal 还是 advisory？ | advisory + `--strict` |
| Q2 | closed | G2/G3 是否共用 requirement-trace？ | 分文件 |
| Q3 | closed | 变更面 API vs integration？ | API |
| Q4 | closed | 未授权运行时副本？ | 初裁：降级 advisory；**后经用户授权**已同步至 `54d77f713788` |
| Q5 | closed | A-T00 是否独立成票？ | 独立 T00 |
| OQ-REV | closed | 运行时副本同步授权 | 已授权并同步；`revision` PASS；历史 changelog hex ≠ 当前 marker |

## 仍开放（非阻塞）

| ID | 问题 | Owner | 备注 |
|----|------|-------|------|
| — | （无） | — | attempt=2 收口时 OQ-REV 已关闭 |
