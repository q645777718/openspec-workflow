# API Compatibility: expert-context-governance

## worker protocol

- 新增可选 `context` 字段：`strategy`、`sessionId`、`messages`、`captureSession`。
- 旧请求（无 context）行为不变：新 Agent、无 session、无 context 校验。
- `SESSION_RESUME` 之外携带 `messages` ⇒ 协议拒绝。
- 响应新增可选 `sessionSnapshot`（仅 captureSession=true）。

## task-graph

- 新增可选 `context_governance`、`context_strategy`、`parent_task`、`context_inputs`、
  `handoff.context`。旧 change 无这些字段仍通过既有校验。

## 结论

向后兼容；无破坏性协议变更。回滚：移除 context 字段即可恢复旧行为。
