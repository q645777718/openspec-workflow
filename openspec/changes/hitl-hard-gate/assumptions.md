# Assumptions: hitl-hard-gate

**Change**: `hitl-hard-gate`
**Owner**: `engineering-software-architect`

> 假设台账。状态域：open | validated | invalidated | expired

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 决策矩阵阶段键为 `0`..`6`，osw 为 `S0`..`S6` | `templates/decision-matrix.json` 与 `osw_state.PHASES` | 不归一化则门禁静默失效 | `test_unconfigured_blocks` | architect | validated | 2026-12-31 |
| A2 | 库层 `advance()` 不内置门禁不会造成绕过 | 命令入口与 `verify.py decision` 双重执法 | 若库层被直接调用则绕过 | `test_cli_advance_blocks_unconfigured` | architect | validated | 2026-12-31 |
| A3 | 既有活动 change 已具备决策门禁配置 | `acceptance-coverage-closure` / `clarify-dispatch-parity` 均 `store_verified=True` | 未配置的会立刻变红 | `verify.py all` 的 `decision` 项 | architect | validated | 2026-12-31 |
| A4 | 归档 change 不追溯现行门禁 | 冻结历史由基线哈希守护 | 误伤历史 change | `test_archived_exempt` | architect | validated | 2026-12-31 |
| A5 | `--force` 只用于阶段序，不用于决策 | `osw_state` 文档 | 若 `--force` 可跳决策则门禁失效 | `test_force_does_not_bypass_decisions` | architect | validated | 2026-12-31 |
