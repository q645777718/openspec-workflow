# FINAL REPORT — acceptance-coverage-closure

## Verdict

本 change 适用门禁：`verify.py all --change acceptance-coverage-closure` → 业务组需以本机复跑为准；溯源修复后 S1–S7 harness 与单测全绿。

## Baseline / Fix

- 首交 HEAD（假 PASS 基线）: `08ac891a66f429d6e7b365d1ff38d17e9d1bfb7f`
- 规则集派生 revision: `43c5bf8d0b97`
- 本修复：CLI / 边界拒绝 / 连续链证据必须绑定 `evidence/runs/*.jsonl` 业务 CLI 运行日志（command / rc / stdout sha）；去掉 `demo_ev` 自填绿洗。

## Formal entry

- 强制验收入口：`python3 scripts/flow_gate.py accept-coverage --change-dir <change>`
- 完成入口：`python3 scripts/flow_gate.py done ...`（`acceptance_closure: true` 或显式标准台账时阻断全过）
- CLI 同引擎：`python3 scripts/acceptance_ctl.py check --change-dir <change>`
- Fixture CLI：`python3 -m wf.closure_fixture_cli --mode … --out evidence/runs/<id>.jsonl`
- Done 前置准备：`python3 -m wf.closure_done_prep`（req_ctl + terminal DecisionBroker，不伪造 APPROVED）
- 接线检查：`python3 scripts/verify.py acceptance-closure`（advisory）

## S1–S7

命令：`python3 scripts/acceptance_closure_accept.py` → exit 0  
单测：`python3 -m unittest tests.test_acceptance_coverage_closure` → 10/10 OK  
证据：`evidence/acceptance-report.json`、`evidence/accept-run.log`、`evidence/runs/`

| 场景 | 结果 | 要点 |
|------|------|------|
| S1 漏验 | PASS | 缺 C 阻断；A/B 仍 pass；分母=3 |
| S2 入口错配 | PASS | 自报 assertions_found → NE；绑定 fixture + ASSERT_OK → pass |
| S3 失败原因 | PASS | crash=fail；裸 rc=NE；手填 conflict=NE；日志 CONFLICT → pass |
| S4 连续路径 | PASS | 跨票拼接未标 fragmented 仍 NE；同 run_id 连续链 → pass |
| S5 最小返工 | PASS | 缺口票幂等；B 指纹漂移只重开 B |
| S6 范围边界 | PASS | NA 不挡；缺正式 CLI 仍 NE |
| S7 正常入口 | PASS | 真实 `flow_gate done --profile slim` 到达闭包；缺 C 时点名 C |

## Provenance rules（本修复）

1. 需要 CLI / reject_boundary / chain 的标准：缺 `log_path` ⇒ `not_evaluated`
2. `conflict_code` / assertions 必须能从绑定日志 stdout/stderr 解析；手填字段无效
3. 成功 rc=0 即使正文提到 CONFLICT 也不得当作边界拒绝
4. 跨票 stitch（claimed ticket ≠ log ticket）即使省略 `fragmented` 也不得 PASS

## Unverified / leftovers

1. **第一项遗留（单列）**：干净 clone 后 `clarify-dispatch-parity` 的 requirement-ledger 无法从现有恢复包重建原批准态 —— **不修、不替用户重批、不阻塞本项**。
2. 真实宿主弹窗 / 宿主账单：**NOT_EVALUATED**（不设臆定 Token 降幅）。
