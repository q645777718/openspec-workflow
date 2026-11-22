# Open Questions: architecture-fitness-gates

> 与 `clarify.md` §3 问题卡对齐。高影响问题均已按推荐关闭。

| ID | 状态 | 问题摘要 | 结论 |
|----|------|----------|------|
| Q1 | closed | CodeGraph 不可用时 Seam 如何合格？ | 兜底+实际输出；双无 ⇒ ADVISORY / strict FAIL（**用户接受推荐**） |
| Q2 | closed | 新检查默认分级？ | advisory + `--strict`；不新增 fatal gate-id（**用户接受推荐**） |
| Q3 | closed | ADR 核对范围？ | 被引用 ADR 可解析 + Consequences + Revisit Triggers（**用户接受推荐**） |
| Q4 | closed | 难回退决策缺 ADR？ | advisory；`--strict` FAIL（**用户接受推荐**） |

## 仍开放（非阻塞）

| ID | 状态 | 问题 | Owner | 备注 |
|----|------|------|-------|------|
| OQ-REC | closed | Phase 0「全部接受推荐」总确认 | 用户 | 用户确认「按推荐一直到归档」——判断确认已收 |
| OQ-REV | open | 是否授权同步运行时副本 | 用户 | 默认不授权；未同步须死文档声明 |
