# clarify-dispatch-parity — 验收终报（修复后）

**基线提交**：`88fb9d71ed150e69e264a361d755b951d386ea97`  
**本修复提交**：`8c29bd49c63c7bd0711b0e1905c578abb272bda6`  
**证据目录**：`openspec/changes/clarify-dispatch-parity/evidence/`

## 原有能力与实际缺口 → 修复

| 行为 | 独立验收发现 | 修复后 |
|------|-------------|--------|
| `verify.py decision-consistency` | `str` 传入 `Path.is_file` 崩溃 | `load_artifact_decisions(Path\|str)`；`check_change_consistency`；advisory 行带 `ADVISORY:` |
| 票验收拦边界 | 未接通一致性 | `flow_gate ticket-accept`（串行）+ `task-done` 内 `_decision_consistency_gate` |
| P4 slim | 锚点 `Review` ≠ `Code Review` | `rule-packs.json` 已对齐；`rules_pack.verify` 核 slim 锚点 |
| action → 组包/消费 | 仅 phase 标签 | `--action implement\|diagnose`；inject 槽写入 pack；`assemble` 填入 `task_contract.action_inject` |
| accept 脚本 C | 只调库、宣称入口 PASS | 子进程实测 `verify.py` advisory/`--strict` + 空/正/错次数/错集合 |

## 修改文件与生效入口

- `scripts/wf/decision/consistency.py` — Path 兼容、`check_change_consistency`
- `scripts/verify.py` — 用共享核；advisory 前缀
- `scripts/flow_gate.py` — `ticket-accept`、task-done 边界门、`--action`
- `scripts/rules_pack.py` — action overlay + slim 锚点校验
- `scripts/wf/context_governance.py` — inject 填槽
- `openspec/ext/rule-packs.json` — P4 标题 + Phase3 actions
- `scripts/clarify_parity_accept.py` — 子进程复验
- `tests/test_clarify_dispatch_parity.py` — 入口/票验收/P0–P5/action
- `runtime-skills/sdd/SKILL.md` — diagnose / ticket-accept 命令

生效：`decision_ctl` / `flow_gate --profile slim [--action …]` / `verify.py decision-consistency` / `ticket-accept`。

## 场景命令与退出码（摘自 acceptance-report.json）

复跑：`python3 scripts/clarify_parity_accept.py` → exit **0**  
完整 JSON：[`acceptance-report.json`](acceptance-report.json) · 日志：[`accept-run.log`](accept-run.log)

| 场景 | 命令要点 | rc | 结论 |
|------|---------|----|------|
| 四态派发 | `decision_ctl next-step` ×4 | 0 | PASS |
| 审批→恢复×2 | `resume-check --restore` | 0 | 同 decision_id |
| 空产物 | `verify.py decision-consistency` | 0 | SKIP 形状 |
| 正确边界 advisory/strict | 同上 ±`--strict` | 0 / 0 | PASS |
| 错误次数 advisory | 同上 | 0 | PASS + `ADVISORY: last_accept…` |
| 错误次数 strict | `--strict` | **1** | FAIL 点名冲突 |
| 错误 5xx 缺 501 strict | `--strict` | **1** | `removed=['501']` |
| ticket-accept 错边界 | `flow_gate ticket-accept` | **1** | 拦 |
| ticket-accept 修正后 | 同入口 | **0** | 放行 + marker |
| slim P0–P5 | `compose_pack(…, slim)` | — | 全 ok（含 P4） |
| implement vs diagnose | `--action` | — | inject 槽不同 |
| 缺 risk-profile | slim/full `start` | 均 ≠0 | 门禁决定一致 |
| 单测 | `unittest tests.test_clarify_dispatch_parity` | 0 | 17 OK |

## Token（同估算器 `rules_pack.measure_text`）

| 栏 | 值 |
|----|-----|
| 改前 full（P0） | 31549 |
| 改后 full（P0） | 见 accept report `after_full_tokens` |
| 改后 slim（P0） | ≈18919 |
| P3 implement slim | ≈20371 |
| 宿主账单 | **未测** |

## Cursor / ZCode 对照

见 `acceptance-report.json` → `cross_host`：同一业务输入下 next-step / restore decision_id / boundary 并列记录（**适配器/CLI 夹具**）。

| 层级 | 结论 |
|------|------|
| CANDIDATE | 机械证明绿 |
| 业务验收 | ticket-accept 修正边界后 PASS |
| 真实宿主弹窗 | **未验证** |
| 宿主账单 | **未测** |

## 仍未验证 / 已知限制

1. Cursor / ZCode **真实弹窗**与交互审批  
2. 宿主 **用量账单**  
3. 活动 change `clarify-dispatch-parity` 自身 decision gate **未 init** ⇒ 对本 change 跑 `verify.py decision-consistency` 会 SKIP（夹具在临时 change 上已覆盖入口）  
4. OpenSpec clarify/design/spec 骨架仍多「待填」（非本轮行为阻断；未回填 G0–G5 台账行）

## 运行时同步

- 规则集 revision 仍 = `46f39cedab3c`（未改 AGENTS/WORKFLOW/glossary）  
- `scripts/install-agent-runtime.sh --host all` 同步 `/sdd` 等 pinned 技能到 Cursor/ZCode  
