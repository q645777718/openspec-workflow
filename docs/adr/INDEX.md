# ADR Index

> 本索引是导航，不是第二定义点；每条 ADR 正文仍是权威。
> 新增 ADR 时必须同步本表；改变既有决策必须新增 ADR 并在 `Supersedes` / `Superseded by` 中互相引用。

| ID | 标题 | 状态 | 日期 | Supersedes | Revisit trigger |
|----|------|------|------|------------|-----------------|
| 0001 | 单一权威状态与 reconcile | accepted | 2026-09-14 | — | 状态源需要拆分时 |
| 0002 | blocked 作为一等状态 | accepted | 2026-09-14 | — | 阻塞语义需要合并到失败态时 |
| 0003 | 流程文档单一所有权 | accepted | 2026-09-14 | — | 文档所有权需要拆分时 |
| 0004 | 流水线词汇表与领域词汇分离 | accepted | 2026-09-14 | — | 机制术语需要并入领域词汇时 |
| 0005 | 规则层 Command 派发，非图运行时 | accepted | 2026-11-05 | — | 放宽并行 / 允许第二编排运行时 / 漏派事故升级机判 |
| 0006 | 校验器增加 `--json` 摘要 | accepted | 2026-11-22 | — | 需要 schema 版本 / 计数-only / 字段命名冲突时 |

## 使用说明

- **普通 ADR**：1–3 句即可；不要求扩展字段。
- **架构关键 ADR**：使用 `0000-template.md` 的扩展字段；必须有可判定的 `Revisit Triggers`。
- **状态枚举**：`proposed | accepted | deprecated | superseded`；历史 ADR 只补元数据，不重写决策正文。
