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

原未闭合项（2026-11-30 已闭合，见下方闭合节）：
- ~~基线哈希未用外部密钥签名，能改 store 的 Agent 可重算哈希（RA14 PARTIAL）。~~
- ~~未做新的“需求→代码”E2E（RA15 PARTIAL）。~~

## 2026-11-30 闭合（RA08）

- **历史缺口**：原“17 条 findings”只在本文保留条目摘要，未逐条落 store；归档基线 v3 已冻结，不能回填（回填会改变哈希并使真实确认失效）。
- **机制修复**：`requirements.py` 新增 `reviews` / `add_review` / `import_findings`；`semantic-v2` 基线哈希覆盖 `adversarial` + `reviews`，并在基线 payload 记录 `finding_ids` / `findings_digest`。`flow_gate` 与 `verify.py requirement-ledger` 要求至少一次独立 review 且每条 finding 有 role。
- **本次证据**：RA15 链路在基线前由独立角色 `testing-acceptance-adversary` 产出 4 条 findings（F1–F3 非阻塞、F4 为 blocking）；F4 在未关闭时使基线被拒（阴性样本），关闭并写明 `closed_by` 后才建基线。基线 `52917eb04c3c7a91` 记录 `finding_ids=[F1,F2,F3,F4]`、`findings_digest`，见 `evidence/ra15-requirements.json`。
- **负样本**：基线后修改任一 finding → `baseline hash drifted`；修改后重算明文哈希 → `baseline signature does not match (tampered)`。均由测试与 E2E 复跑（`tests/test_ra_hardening_closure.py`）。
