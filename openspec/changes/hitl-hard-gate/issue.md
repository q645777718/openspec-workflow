# Issue: HITL 硬门禁 —— 决策缺失即阻断推进与发布

## 需求来源

- 原话（用户）：「**强制门禁，不要做默认 unconfigured 保持不阻断**」
- 上一轮结论：HITL 目前是**软**的——`decision_ctl status` 显示决策记录 0 条、`mode: unconfigured`，
  `gate.ok: true`，change 仍可 ship 成功。WORKFLOW.md 写「必须由用户给出，agent 不得代答」，
  但没有任何代码读这句话。

## 现状（可核对）

| 路径 | 是否查决策门禁 | 证据 |
|------|----------------|------|
| `flow_gate.py` | 是（仅 `current` profile + unconfigured 时 fail closed） | `_decision_check` 834 行 |
| `osw state advance` | **否** | `osw_state.advance` 只查阶段序 / 产物 / verdict 形状 |
| `osw ship` | **否** | 只查 verdict 形状 + 哈希对账 |
| `verify.py decision` | 是，但**advisory** | `check_decisions` 文档串明写 advisory |

复现：

```
$ .venv/bin/python scripts/decision_ctl.py status --change-dir openspec/changes/planner-astar-replan
"gate": {"ok": true, "mode": "unconfigured", "approved": [], "missing": [], "pending": []}
"store": {"total": 0}
```

0 条决策记录，Phase 0 要求的 `requirement_scope` / `acceptance_criteria_change` /
`risk_acceptance` 三类 L3 决策一个都没有，仍然 ship 成功。

## 用户可感知变化

- `osw state advance` 在缺阶段必需决策时**拒绝推进**，并打印可执行的补救命令。
- `osw ship` 在 L3 决策未获批时**拒绝发布**。
- `verify.py decision` 由 advisory 升 **FAIL**：`verify all` 退出码非 0。
- `osw new` 自动 `decision_ctl init`，新 change 一开始就是已配置状态。
- **unconfigured 不再放行**：未初始化即视为「缺全部阶段必需决策」。

## 影响面

- 涉及模块：`scripts/wf/decision/gate.py`、`scripts/osw_state.py`、`scripts/osw_ship.py`、
  `scripts/verify.py`、`scripts/osw_new.py`，新增 `tests/test_hitl_hard_gate.py`
- 是否破坏兼容：**是**（有意）——既有活动 change 在补齐真实决策前会变红
- 是否需要迁移：是。每个活动 change 需 `decision_ctl init` + 记录真实人工决策

## 明确不做

- 不代用户记录 `APPROVED`（那正是本 change 要防的伪造）。
- 不提供 `--force` 之外的静默旁路；`--force` 必须留下理由。
