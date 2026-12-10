# clarify-dispatch-parity — 验收终报

## 原有能力与实际缺口

| 行为 | 改前 | 改后 |
|------|------|------|
| 公共派发条件 | 部分（decision fingerprint + ResumePlanner） | `wf.decision.dispatch.next_action` 四态 + `decision_ctl next-step` |
| 业务澄清/启动审批/实施授权 | 无独立类型 | `decision-matrix.json` 三类 + 旧记录可读 |
| 审批后恢复同题 | 无 saved_for_approval | `resume-check --restore` → `same_questions`；重复恢复不新登记 |
| 用户改答 | invalidate 存在 | `broker.revise_answer` / `decision_ctl revise`；派发只认最新有效 |
| 原子登记 | 政策层一次一问 | `record_kind` + `accepted_scope` + clarify 账本分栏 |
| 引用+边界 | 弱 | `verify.py decision-consistency`（advisory；C 用 `--strict`） |
| 动作精简输入 | 仅 full pack | `profiles.slim`；`/sdd` 显式 `--profile slim`；flow_gate 默认 full 兼容 |

## 修改文件与生效入口

- `scripts/wf/decision/{dispatch,consistency,model,broker,resume}.py`
- `scripts/decision_ctl.py`（`next-step` / `revise` / `--save-for-approval`）
- `scripts/rules_pack.py`、`openspec/ext/rule-packs.json`（`profiles.slim`）
- `scripts/flow_gate.py`（`--profile`，默认 full）
- `scripts/verify.py` + `WORKFLOW.md` 命令表（`decision-consistency`）
- `runtime-skills/sdd/SKILL.md`（正常路径显式 slim）
- `templates/{decision-matrix.json,clarify.md}`
- `tests/test_clarify_dispatch_parity.py`、`scripts/clarify_parity_accept.py`

生效入口：`/sdd` → `flow_gate.py … --profile slim`；决策：`decision_ctl.py`；核对：`verify.py decision-consistency`.

## 场景命令与结果

见 `evidence/acceptance-report.json`（`clarify_parity_accept.py` 产出）。

- 四态：LOOKUP_REPO / ASK_USER / SAVE_PENDING_THEN_APPROVE / PROCEED — PASS
- 审批恢复同题（两次 restore 同一 decision_id）— PASS
- 公共入口 slim：`load-phase-0.json` profile=slim action=interview tokens≈18911 — PASS
- 场景 C：正例边界一致；第 4 次改拒 / 5xx 收窄 — 检出冲突 PASS
- `/sdd` SKILL 含 `--profile slim` — PASS

## Token（同任务 interview / 同估算器）

| 栏 | 值 |
|----|-----|
| 改前 full（P0） | 31549 |
| 改后 full（P0） | 31864 |
| 改后 slim（P0） | 18911 |
| 相对改前 full 节省 | 12638 |
| 宿主账单 | **未测** |

## 仍未验证

- Cursor 真实交互弹窗：**未验证**（仅适配器/夹具）
- ZCode 真弹窗：**未验证**
- 宿主用量账单：**未测**
