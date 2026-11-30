# Open Questions: codebase-aware-workflow-orchestration

> 状态：Q1/Q2/Q4/Q5 已由真实用户经宿主原生结构化提问（ZCode AskUserQuestion）答复并写入决策库；
> Q3 已选择“提供原文”，但原文尚未到达 ⇒ CB01–CB15 验收仍为阻塞项（不是“已覆盖”）。

| Q-id | 问题 | 源码/原文依据 | 影响范围 | 用户答复 | 决策证据 | 状态 |
|------|------|---------------|----------|----------|----------|------|
| Q1 | Phase 2/4 职责冲突以谁为准？ | 指令 §十七 vs AGENTS.md | 阶段接线/门禁 | 以冻结六阶段为准；指令活动映射到现有阶段 | `dec-c26c4ead2f21ec8f`（APPROVED, native-tool, hash-bound） | 已关闭 |
| Q2 | 是否授权目标仓自动 codegraph init？ | 指令 §6.2 vs AGENTS.md | CodeGraph 生命周期/副作用 | 授权一次/目标仓并落 consent；无 consent 则降级/blocked | `dec-1c236117454b175f`（APPROVED） | 已关闭 |
| Q3 | CB01–CB15 与原始指令原文在哪？ | 指令 §一 引用 | 范围闭包/CB 验收 | 已提供全文：`evidence/source/codegraph-directive.md`（14 任务 + CB01–CB15 条款） | `dec-b48902de42609266`；SHA256 fd670581… | 已关闭 |
| Q4 | 可用真实宿主有哪些？ | 指令 §十四；本机仅 ZCode | RA09/场景十证据 | 仅 ZCode；其余 NOT_EVALUATED | `dec-344c9e9544e9dbc2`（APPROVED） | 已关闭 |
| Q6 | CB09、CB11、CB12 的能力与条款是什么？ | 截图映射未出现 | CB 左集合完整性 | 全文 §十八已定义：CB09 程序化门禁、CB11 故障恢复及降级、CB12 成本及性能治理 | evidence/source/codegraph-directive.md | 已关闭 |
| Q5 | 新 G0 是否追溯存量 change？ | 不推倒重来 | 存量状态/drift | 不追溯；登记 grandfather 例外 | `dec-9f8c562cef1cdc4a`（APPROVED） | 已关闭 |

## 阻塞摘要

源材料已齐备（综合指令、Cline 交接包、CodeGraph 指令含 CB 条款）。当前不再缺输入；
剩余阻塞是**实现缺口**（CB01–CB12/CB14–CB15），不是信息缺口。

## 非阻塞事项

- 除 ZCode 外的宿主实测：按 Q4 结论标 `NOT_EVALUATED`，待有环境再补。
