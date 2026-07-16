# Domain Glossary

> **这是一个活文档。** 术语在 grilling 会话（`/grill-with-docs`）和领域建模（`/domain-modeling`）中添加和精炼。不包含实现细节和规约——仅有领域词汇。

## 领域术语

| 术语 | 定义 |
|------|------|
| _(你的领域在这里)_ | _(Phase 0 对齐时填充)_ |

## 技术词汇表（codebase-design 约定）

| 术语 | 定义 |
|------|------|
| Module | 有接口+实现的任何东西——函数、类、包或切片 |
| Interface | 调用者必须知道的所有信息（签名、不变量、顺序约束、错误模式、配置、性能特征） |
| Implementation | 模块内部——接口之外的代码体 |
| Depth | 接口的杠杆效应：调用者（或测试）每学习一个单位接口所能执行的单位行为 |
| Seam | 模块接口所在的位置（Michael Feathers） |
| Adapter | 满足接口的具体实现 |
| Leverage | 调用者从深度获得的好处：更多的能力/接口学习的单位 |
| Locality | 维护者从深度获得的好处：变化、bug、知识和验证集中在同一处 |

> 不要用 "component"、"service"、"API"、"boundary" 替换以上术语。

## 约定

- `docs/adr/` — 架构决策记录（仅对难回退的决策创建）
- `openspec/specs/` — 共享规约（由 OpenSpec 管理）
- `openspec/changes/` — 变更提案（由 OpenSpec 管理）
- `docs/agents/` — Agent 技能配置（由 `/setup-matt-pocock-skills` 管理）
