# 弹窗门禁修复轮（2026-12-01）

**提交**: `b702112f5dc7e4c855ab760ce02235c751916224`
**ZIP**: `/tmp/openspec-workflow-master-b702112.zip`
**ZIP SHA-256**: `72c2c2484875a45fd2a0eafdffd8b707d07271113706a4ba8c787ece8d2b0a08`

## 修复内容

- `flow_gate` 在 decision gate `unconfigured` / pending / missing 时返回 `status=NEEDS_DECISION`，并附：
  - `init_command`（配置门禁）
  - `present_command`（取得弹窗载荷）
  - `request`/`respond` 命令
  - `next_action` 明确写“不得继续当前阶段”
- `decision_ctl present` 新增：输出每个 pending 决策的 `decision_id`、`question`、`options`、`recommended_option`、`challenge`、`host/adapter`、`host_session` 占位与 `respond_command`；无 config 时 `NEEDS_INIT`，均 exit 2。
- 新增 4 项测试：
  - `test_flow_gate_unconfigured_is_needs_decision_not_silent`
  - `test_present_without_config_requires_init`
  - `test_present_lists_pending_with_challenge_and_respond_command`
  - `test_flow_gate_pending_is_needs_decision_with_present_command`

**边界**：脚本不能直接调用宿主 `AskUserQuestion`；这次修复保证门禁输出可直接弹窗的载荷与下一步命令，并把“只记 NE 继续跑”变成明确的 `NEEDS_DECISION` 阻断。真正的弹窗仍由 Agent 调宿主工具完成。

## 验证

| 命令 | 结果 | 退出码 | 证据 |
|------|------|--------|------|
| `python3 -m unittest tests.test_unified_decision.GateTests -v` | Ran 9 / OK | 0 | `popup-fix-tests.txt` |
| `python3 -m unittest tests.test_unified_decision` | Ran 45 / OK | 0 | 模块回归 |
| 全量（git） | 543 tests / 0 errors / 0 failures / 6 skip | 0 | `popup-fix-full-git.txt` |
| 全量（`CI=1`） | 543 tests / 0 errors / 0 failures / 6 skip | 0 | `popup-fix-full-ci.txt` |
| 全量（裸 ZIP 无 `.git`） | 543 tests / 0 errors / 0 failures / 11 skip | 0 | `popup-fix-full-bare-zip.txt` |
| `decision_ctl present`（当前 change） | `status=READY`，pending=[] | 0 | `popup-fix-present.txt` |
| `flow_gate phase 0`（当前 change） | PASS | 0 | `popup-fix-flow-gate-phase0.txt` |

全量从 539 增至 543（新增 4 项门禁/载荷测试），0 failures。
