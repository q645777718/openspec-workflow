# Plan: HITL 硬门禁 —— 决策缺失即阻断推进与发布

## Definition of Done（每条必须可判定）

| id | Given | When | Then | 验证命令 |
|----|-------|------|------|----------|
| D1 | 一个**未初始化**决策门禁的 change（无 `.flow/decision-gate.json`） | 跑 `decision_ctl status` | `gate.ok=false`、`mode=unconfigured`、`missing` 列出该阶段全部必需类型 | `pytest -q tests/test_hitl_hard_gate.py -k unconfigured_blocks` |
| D2 | 同上 change | 跑 `osw state advance --phase S0` | 拒绝推进，exit 非 0，输出含 `decision_ctl init` 补救命令 | `pytest -q tests/test_hitl_hard_gate.py -k advance_blocks_unconfigured` |
| D3 | 已初始化但阶段必需决策缺失 | 跑 `osw state advance` | 拒绝推进，错误点名缺失的决策类型 | `pytest -q tests/test_hitl_hard_gate.py -k advance_blocks_missing` |
| D4 | 阶段必需 L3 决策均已 `APPROVED` | 跑 `osw state advance` | 推进成功（不误伤） | `pytest -q tests/test_hitl_hard_gate.py -k advance_passes_when_approved` |
| D5 | verdict=pass 但 L3 决策未获批 | 跑 `osw ship` | 拒绝发布，exit 非 0，点名决策类型 | `pytest -q tests/test_hitl_hard_gate.py -k ship_blocks_missing` |
| D6 | 决策全部获批且 verdict=pass | 跑 `osw ship` | 发布成功 | `pytest -q tests/test_hitl_hard_gate.py -k ship_passes` |
| D7 | 仓库存在未配置决策门禁的活动 change | 跑 `verify.py decision` | 该检查 FAIL（不再 advisory），`verify all` 退出码非 0 | `pytest -q tests/test_hitl_hard_gate.py -k verify_decision_fatal` |
| D8 | 归档 change（`status: archived`） | 跑 `verify.py decision` | 不因决策门禁变红（冻结历史豁免） | `pytest -q tests/test_hitl_hard_gate.py -k archived_exempt` |
| D9 | 全新 change | 跑 `osw new` | 自动生成 `.flow/decision-gate.json`，`status` 显示 `mode != unconfigured` | `pytest -q tests/test_hitl_hard_gate.py -k new_autoinits` |
| D10 | 决策记录被篡改（改 payload 不改哈希） | 跑 `decision_ctl status` | 判 `invalid` 并阻断 | `pytest -q tests/test_hitl_hard_gate.py -k tampered_blocks` |

## 反向用例（由验收方写，开发方不看）

| id | 场景 | 期望 |
|----|------|------|
| N1 | 只记录 `ACCEPT_WITH_RISKS` 但风险表为空 | 判 invalid，不放行 |
| N2 | 决策记录的 `input_hash` 与当前产物不符 | 判 stale/invalid，不放行 |
| N3 | 阶段 4（`phase_requirements` 为空） | 不因该阶段无必需类型而误报 |
| N4 | `--force` 推进 | 仍留台账痕迹，且不改写决策状态 |

## 迁移义务（本 change 自己也要遵守）

- 本 change 落地后，仓库内既有活动 change 在补齐真实决策前**会变红**——这是有意结果，不得靠改门禁消红。
