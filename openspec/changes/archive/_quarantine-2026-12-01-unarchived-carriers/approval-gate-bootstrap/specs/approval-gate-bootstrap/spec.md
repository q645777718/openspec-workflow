# approval-gate-bootstrap

## Requirement

### R1 首次启动 bootstrap

首次进入 `/sdd` 时，系统必须执行审批通道 bootstrap，并写入项目级审批档案；未完成不得宣称审批通道可用。

### R2 支持宿主的弹窗确认

当宿主被验证支持结构化提问时，Agent 必须调用宿主提问工具，让人类确认审批通道与 reviewer，并完成一次弹窗 smoke；未完成 smoke 不得标记 READY。

### R3 非支持宿主与无人类通道

当宿主不支持弹窗、未知或为 CI 时，不得声称已弹窗；必须走 fallback 或 blocked，且不得自动批准。

### R4 身份验证失败关闭

默认身份模式只记录 reviewer，`identity_verified` 为 false；HMAC 或外部命令验证通过才为 true；验证失败、过期、重放或 reviewer 等于 runner 时必须阻止。

### R5 后续门禁复用与失效重建

后续 gate 必须读取审批档案；档案缺失、宿主变化或状态非 READY 时必须重新 bootstrap 或停止。

## Validation Matrix

| 验证项 ID | 场景/输入 | 期望 | 方法 | 证据落点 | 分级 |
|---|---|---|---|---|---|
| V1-R1-1 | 首次 bootstrap request | 写 PENDING profile，含宿主/模式/策略 | 单元测试 | 门禁/bootstrap 单元测试 | fatal |
| V2-R2-1 | ZCode 弹窗确认 + smoke | READY，popup_verified=true | 单元测试 | 门禁/bootstrap 单元测试 | fatal |
| V2-R2-2 | ZCode 未 smoke | BLOCKED | 单元测试 | 门禁/bootstrap 单元测试 | fatal |
| V3-R3-1 | Cursor/未知 fallback | READY 但 popup_verified=false | 单元测试 | 门禁/bootstrap 单元测试 | fatal |
| V3-R3-2 | CI blocked | request/confirm 均 BLOCKED | 单元测试 | 门禁/bootstrap 单元测试 | fatal |
| V4-R4-1 | HMAC 有效/过期/重放 | 有效 verified=true；其余 BLOCKED | 单元测试 | 身份验证单元测试 | fatal |
| V4-R4-2 | reviewer=runner | BLOCKED | 单元测试 | 门禁/bootstrap 单元测试 | fatal |
| V5-R5-1 | profile 复用/宿主变化 | 同宿主 EXISTS；变化需 force | 单元测试 | 门禁/bootstrap 单元测试 | fatal |

## Definition of Done

- [ ] `bootstrap request/confirm/status` 实现，且 PENDING 不得被当作 READY。
- [ ] 宿主矩阵（ZCode/Cursor/Claude/Codex/CI/未知）与 fallback/blocked 测试通过。
- [ ] HMAC/command 身份验证、过期、重放、reviewer=runner 测试通过。
- [ ] 规则/执行/词汇表与模板记录 bootstrap 契约。
- [ ] **运行时副本已同步，且其派生标记的 `revision` 已更新**。
- [ ] 全量测试与量具自证通过。
- [ ] 本仓库首次 bootstrap 已由人类确认（reviewer 非 runner），profile 为 READY。
- [ ] 规约集内无文件路径与代码片段。
- [ ] 每个验证项有 G-/B- 成对样本；边界类 10 类覆盖差集为空。
- [ ] 全部 fatal 验证项通过；advisory 项已验证并记录结论。
- [ ] 范围闭包：proposal 的源条目均已覆盖，或已在 Out of Scope 登记。
- [ ] 可证伪证据存在（负向样本必须抓得住）。
- [ ] 未记录 API Key/密钥。

## Test Strategy

### 双向样本

| 验证项 | 必过样本（G-） | 必失败样本（B-） | 层级 |
|---|---|---|---|
| V1-R1-1 | 首次 request 写 PENDING | 缺 profile 的 gate 请求被拒 | L1 |
| V2-R2-1 | popup + smoke → READY | 未 smoke / reviewer=runner → BLOCKED | L1 |
| V3-R3-1 | Cursor fallback → READY 且 popup_verified=false | CI → BLOCKED | L1 |
| V4-R4-1 | 有效 HMAC → verified=true | 错签/过期/重放/换 out → BLOCKED | L1 |
| V5-R5-1 | READY profile → gate 可执行 | 删除/篡改 profile → BLOCKED | L2 |
| V2-R2-2 | smoke 完成 → READY | 未 smoke → BLOCKED | L1 |
| V3-R3-2 | fallback 可 READY | CI → BLOCKED | L1 |
| V4-R4-2 | reviewer 与 runner 不同 | reviewer=runner → BLOCKED | L1 |

## 边界类覆盖（10 类）

| # | 边界类 | 处置 |
|---|--------|------|
| 1 | 空/缺失 | profile 缺失 → BLOCKED |
| 2 | 重复 | nonce 重放 → BLOCKED |
| 3 | 顺序 | PENDING 先于 READY → 不得派发；AS-BOOT-1 test_gate_requires_ready_profile |
| 4 | 边界值 | token 过期边界 → BLOCKED |
| 5 | 超时 | 外部验证器超时 → BLOCKED；AS-ID-1 |
| 6 | 并发 | 串行门禁，无并发（N/A + 理由） |
| 7 | 权限 | reviewer=runner / 越权 → BLOCKED |
| 8 | 状态迁移 | host 变化 / profile 篡改 → BLOCKED |
| 9 | 回滚 | 删除 profile 可重建（可逆）；AS-BOOT-3 |
| 10 | 兼容 | 旧 gate 请求无 project_root → 需重新 bootstrap；AS-REUSE-1 |
