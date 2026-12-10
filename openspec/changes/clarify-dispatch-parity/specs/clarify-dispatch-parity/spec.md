# clarify-dispatch-parity

## Requirement

### R1 集合边界一致性

票承接集合约束时，不得仅凭 decision_id 宣称一致。须分别检出：缺少集合字段、明确空集合与决定不一致、成员漂移。多维决定按票契约选择性继承已声明维度。

### R2 单票验收范围

`ticket-accept` / `task-done` 只核对该票产物与其依赖决定；`verify.py decision-consistency` 仍核对整个 change。

### R3 PASS 标记诚实

复验失败后，`.flow/ticket-accept-*.json`（及 task-done 标记）不得继续呈现有效 PASS；以命令退出码为当前结果，标记每次覆写。

### R4 正式入口成功链与判据

公共入口须能跑通：待确认 → 回答/审批恢复同一问题 → 门禁前置齐备 → Phase 3 正式派发 rc=0 → 执行方上下文含具体票/入口/验收断言 → 同票验收通过。验收脚本不得用后续 load_rules/assemble/ticket-accept 成功掩盖正式派发失败；NEEDS_DECISION 分支可预期非零。

## Validation Matrix

| 验证项 ID | 验证项 | 方式 | 必过样本 | 必失败样本 | 分级 |
|---|---|---|---|---|---|
| V-R1-1 | 集合缺字段拦截 | `flow_gate ticket-accept` / `verify.py decision-consistency --strict` | 正确 members 通过 | `boundary={}` 缺 members | fatal |
| V-R1-2 | 空集与漂移分判 | 同上 | `members:[]` 对空决定通过 | 空集对非空 / 成员差失败 | fatal |
| V-R2-1 | 单票隔离 | 同 change 双票正式入口 | B 无依赖通过 | A 错边界失败且 change `--strict` 仍报 A | fatal |
| V-R3-1 | PASS 覆写 | 同票 good→bad→fixed | 终态 PASS | 中间 FAIL 覆盖旧 PASS | fatal |
| V-R4-1 | 正式派发成功 | `flow_gate phase --phase 3 --profile slim --action implement` | rc=0 + assemble 含样例值 | 未补齐门禁时非零；不得用 load_rules 掩盖 | fatal |

## Definition of Done

- [x] 集合缺字段 / 空集 / 漂移可由正式 CLI 分判；场景 C 次数与集合收窄回归绿
- [x] 单票 A 失败 / B 通过 / change 级仍报 A / 修 A 后通过
- [x] PASS 标记 good→bad→fixed 覆写证据入 `evidence/`
- [x] 正式入口成功链证据（change / decision_id / ticket / action / rc）入 `evidence/acceptance-report.json`
- [x] 专项单测与 `clarify_parity_accept.py` 退出 0；运行时副本已按机制同步（规则集 revision 未变则仅脚本副本）
- [x] 本 change 含 `proposal.md` / `tasks.md` 与规约 Validation Matrix / Definition of Done
