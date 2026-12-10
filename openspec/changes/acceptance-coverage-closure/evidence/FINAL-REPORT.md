# FINAL REPORT — acceptance-coverage-closure

## Verdict

本 change 适用门禁：`verify.py all --change acceptance-coverage-closure` → **PASS=41 FAIL=0 SKIP=7**；业务门禁 pass；OpenSpec 产物齐全 pass。

## Baseline

- Pre-change HEAD: `d4a6e65f008ed536458f4b0be3849e78ad162c4d`（clarify-dispatch-parity）
- 规则集派生 revision: `43c5bf8d0b97`（已同步 Cursor/ZCode 运行时副本）

## Reuse table（摘要）

| 能力 | 覆盖 |
|------|------|
| Validation Matrix / requirement ledger | 部分 → 本项接到完成核证 |
| verify completion / 五门 | 部分 → 增标准×证据闭包 |
| ticket-accept / decision-consistency | 部分 → 不替代本闭包 |
| flow_gate done | 部分 → opt-in 阻断 + accept-coverage 强制 |
| 入口错配 / 冲突原因 / 连续链 / 影响面 / 幂等补验 | 缺失 → 已实现 |

## Formal entry

- 强制验收入口：`python3 scripts/flow_gate.py accept-coverage --change-dir <change>`
- 完成入口：`python3 scripts/flow_gate.py done ...`（`acceptance_closure: true` 或显式 `.flow/acceptance-criteria.json` 时阻断全过）
- CLI 同引擎：`python3 scripts/acceptance_ctl.py check --change-dir <change>`
- 接线检查：`python3 scripts/verify.py acceptance-closure`（advisory）

## S1–S7

命令：`python3 scripts/acceptance_closure_accept.py` → exit 0  
单测：`python3 -m unittest tests.test_acceptance_coverage_closure` → 9/9 OK  
证据：`evidence/acceptance-report.json`、`evidence/accept-run.log`

| 场景 | 结果 |
|------|------|
| S1 漏验 | PASS |
| S2 入口错配 | PASS |
| S3 失败原因 | PASS |
| S4 连续路径 | PASS |
| S5 最小返工 | PASS |
| S6 范围边界 | PASS |
| S7 正常入口 | PASS（`flow_gate accept-coverage`；补验材料仅含 C） |

## Unverified / leftovers

1. **第一项遗留（单列）**：干净 clone 后 `clarify-dispatch-parity` 的 requirement-ledger 无法从现有恢复包重建原批准态 —— **不修、不替用户重批、不阻塞本项夹具**。
2. 真实宿主弹窗 / 宿主账单：**NOT_EVALUATED**（不设臆定 Token 降幅）。
