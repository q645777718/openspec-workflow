# Architecture: expert-context-governance

## 组件

| 组件 | 职责 |
|---|---|
| Context Governor | 策略选择、来源过滤、handoff 完整性、污染/权限检查、预算、provenance |
| Session Store | 同 (task, owner) 的私有 session 记录；恢复前校验身份/版本/输入/门禁；自哈希防篡改 |
| Task Graph | 任务依赖、写集、handoff.context 结构化交接、状态机 |
| Cline Worker | 只装载虚拟工具；SESSION_RESUME 时 restore；其余策略拒绝 messages；返回 session snapshot |
| Controller | 派发前调用 Governor；保存 session；把 provenance 写入候选/审计 |

## Seam

1. Controller ↔ Governor：输入 task/graph/session；输出 text/provenance；失败关闭。
2. Governor ↔ Change artifacts：只读声明的 sources；角色权限决定可读面。
3. Controller ↔ Worker：协议 context 字段；FRESH/ARTIFACT_ONLY 不带 messages。
4. Session Store ↔ Controller：私有目录；只给同 task/owner 的合法恢复。
5. Task Graph ↔ Governor：handoff.context 是跨专家唯一结构化通道。

## 数据所有权

- workpad：业务状态唯一权威。
- run 目录：session、audit、checkpoint、cost、provenance（执行元数据）。
- 候选/证据：不含 session messages。
