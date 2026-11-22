# Research notes — command-style-dynamic-dispatch

## LangGraph（对照，非依赖）

- `Command`：同一步更新状态 + `goto` 下一节点  
- `Send`：运行时 N 份 worker fan-out + reducer  
- 节点集合编译期注册；动态的是调用次数与下一跳  

本 change 只借 **Command** 语义进规则层；明确不引入运行时。

## 本仓现状

| 资产 | 观察 |
|------|------|
| 旧「按需」触发表 | 曾在 AGENTS；工作区 diff 已改为 Command 段并指向 `dispatch_table` |
| `openspec/config.yaml` | 工作区已有 `dispatch_table` 行草稿 |
| `WORKFLOW.md` | 工作区已写操作节 + 声称 `verify.py dispatch` |
| `docs/glossary.md` | 工作区已有相关机制术语草稿 |
| `scripts/verify.py` | **无** `dispatch` 子命令实现；命令表与实现漂移 |

## 结论

Phase 3 必须把「文档声称」与「校验器实现」对齐；草稿可复用，不得平行再写一套。
