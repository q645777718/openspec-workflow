# 独立需求对抗（RA08）

独立上下文 Agent 对 RA 基线/设计/实现提出 17 条 findings。已处理的关键项：

| finding | 处理 |
|---|---|
| 门禁 opt-in 可绕过 | `new_change.py` 默认写 `requirement_hardening: true` |
| 只接 phase 入口 | `start/dispatch/task-done/merge/done/archived` 均调用 requirement gate |
| 决策只查 status | 要求 `decision_type=requirement_scope` + `input_hash=基线哈希` + trust |
| RA02 未接项目知识 | `req_ctl context` 写入 project/architecture/assets/CodeGraph 证据，基线包含 |
| RA03 未区分目标/方案 | `add_requirement(kind=goal|solution|constraint|fact)`，基线必须有 goal |
| RA05 分类不完整 | A/B 类约束：A 无证据拒绝、B 未答拒绝、A 未答阻塞基线 |
| RA06 无暂停恢复 | `req_ctl pause/resume` + 状态字段 |
| RA12 只手动失效 | `save()` 检测基线哈希漂移自动 invalidated |
| RA13 无需求知识继承 | context_governance 新增 `requirement_baseline` 源 + 角色权限 |
| 证据不可复跑 | 测试路径兼容 active/archive；重跑 30 项 |

仍未闭合（如实）：
- 基线哈希未用外部密钥签名，能改 store 的 Agent 可重算哈希（RA14 PARTIAL）。
- 未做新的“需求→代码”E2E（RA15 PARTIAL）。
