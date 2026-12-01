# ZCode 适配器端到端验证（2026-12-01）

**代码提交**: `54c8596d139828012f996ecdc8e47f36490810a7`
**ZIP**: `/tmp/openspec-workflow-master-54c8596.zip`
**ZIP SHA-256**: `b3fa25c7d19b6f8149bb5e5acde89072913b1648cc15916f41150e0ce2fcd98c`

## 1. 适配器修复

`decision_ctl present --format zcode` 现在输出可直接用于 ZCode `AskUserQuestion` 的参数：

- `tool`: `AskUserQuestion`
- `tool_args.questions[]`: `question` / `header` / `multiSelect` / `options`
- `decision_ids` / `challenges` / `respond_commands`
- 选项数不在 2–4 或 pending 超过 4 个 ⇒ `UNSUPPORTED` exit 2，不丢选项。

`flow_gate` 的 `NEEDS_DECISION` 下一步已指向 `present --format zcode` 与宿主弹窗。

## 2. 真实弹窗端到端

决策：`dec-8d4f243d52cf1388`（L3 `acceptance_criteria_change`，run=`popup-e2e-2026-12-01`，challenge=`7dfc4f904f9a1021db69e0852b4f8496`）。

| 步骤 | 命令 / 动作 | 实际结果 | 证据 |
|---|---|---|---|
| 1 | `flow_gate phase 0`（批准前） | FAIL：`NEEDS_DECISION；待：dec-8d4f…` | `e2e-before.txt` |
| 2 | `decision_ctl present --format zcode` | 输出 `AskUserQuestion` tool_args（2 options） | `e2e-present-zcode.json` |
| 3 | ZCode `AskUserQuestion` 真实弹窗 | 用户选择 **“确认通过”** | 本会话交互 |
| 4 | `decision_ctl respond --source native-tool --adapter zcode --challenge 7dfc… --host-session zcode:local-1:3.9.1:51d542b3` | **APPROVED**；`identity_verified=false`；`record_sha256=41e6c5bf5c3b3ac09072ad1a7f0ce1cf638927be2305bc9de653941bed247f04` | `e2e-respond.txt` |
| 5 | `flow_gate phase 0`（批准后） | **PASS**（`人工决策门禁: enforced（无阻塞）`） | `e2e-after.txt` |

## 3. 回归

| 命令 | 结果 | 退出码 | 证据 |
|------|------|--------|------|
| `python3 -m unittest discover -s tests -p 'test_*.py'` | 545 tests / 0 errors / 0 failures / 5 skip | 0 | `e2e-full-git.txt` |
| 同上 `CI=1` | 545 / 0 / 0 / 5 skip | 0 | `e2e-full-ci.txt` |
| 同上（裸 ZIP 无 `.git`） | 545 / 0 / 0 / 11 skip | 0 | `e2e-full-bare-zip.txt` |
| `tests.test_unified_decision` | 47 / OK | 0 | 模块回归 |

## 4. 边界

- 本次弹窗由 Agent 按 `present --format zcode` 的 `tool_args` 调用宿主工具；脚本本身仍不能直接调用 `AskUserQuestion`。
- 程序强制的是 **gate 阻断与响应绑定**：没有 APPROVED 时 `flow_gate` 不通过；真实弹窗调用仍是宿主模型/插件职责。
- `identity_verified=false`：native-tool 证明宿主通道与真实响应，不证明密码学身份。
