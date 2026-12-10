# clarify-dispatch-parity — 最后一轮收口终报

**基线提交（已独立验收）**：`251bed250e59cbb7159e211f781fc591558ed288`  
**本轮修复**：工作区未提交（相对基线；见下方修改文件；**未推送**）  
**证据目录**：`openspec/changes/clarify-dispatch-parity/evidence/`

## 修改文件

| 文件 | 作用 |
|------|------|
| `scripts/wf/decision/consistency.py` | 集合缺字段/空集/漂移分判；票契约选择性继承；按 `ticket_id` 过滤产物 |
| `scripts/flow_gate.py` | `ticket-accept` / `task-done` 单票扫描；验收标记每次覆写（FAIL 使旧 PASS 失效） |
| `scripts/clarify_parity_accept.py` | 正式 CLI 反例：集合 / 单票范围 / 旧 PASS / 入口链 / assemble 送达 |
| `tests/test_clarify_dispatch_parity.py` | 单测覆盖上述行为（20 OK） |
| `evidence/*` | accept-run / acceptance-report / verify-all / 本终报 |

## 各缺陷：修前 → 修后

### 1. 承接集合约束的票只凭 ID 也能通过

| | 结果 |
|--|------|
| **修前** | 决定 `members=["500","501"]` + 票 `boundary={}` → `flow_gate ticket-accept` **rc=0**、`checked=1` |
| **修后** | 同前置 → **rc≠0**；输出含决定 ID、`members: missing`、冲突产物；明确空集与非空决定冲突失败；空=空通过；补全正确集合后通过 |
| **证据** | `acceptance-report.json` → `set_constraint`；单测 `test_set_missing_field_vs_empty_vs_drift` / `test_set_only_id_blocked…` |

多维决定仍按票契约选择性继承：票只声明次数边界时不强制复制 `members`（原场景 C / 次数边界用例保持绿）。

### 2. 单票验收扫描范围过大

| | 结果 |
|--|------|
| **修前** | `ticket-accept` 扫全 change 产物 → 无关票被牵连 |
| **修后** | 同 change：A 集合错误 → A **rc≠0** 且点名 A 的决定；保留 A 错误验收 B（无该依赖）→ B **rc=0**；change 级 `--strict` 仍报 A；只修 A 后 A 通过 |
| **证据** | `acceptance-report.json` → `ticket_scope` |

`task-done` 同样传入 `ticket_id=task`；change 级 `verify.py decision-consistency` 仍全量核对。

### 3. 旧 PASS 标记

| | 结果 |
|--|------|
| **查清** | 写入方 = `flow_gate._write_accept_marker`；仓库内**无门禁把该文件当 live 状态**（当前结果 = 命令退出码） |
| **修复** | 每次验收覆写标记；失败写 `status=FAIL`，旧 `PASS` 无法残留为最后结果 |
| **证据** | 同票 good→bad→fixed：`PASS/rc0 → FAIL/rc1 → PASS/rc0`（`stale_pass_marker.sequence`） |

### 4. 正常入口链 + 动作材料送达

| 链 | 结果 |
|----|------|
| 识别问题 → 夹具回答（store / `accept-demo-approve`，来源已标注）→ 更新票 → `ticket-accept` 通过 | PASS（CLI；与 `/sdd` 共用 `flow_gate` / `decision_ctl`） |
| 必须先审批 → `resume-check --restore` ×2 同 `decision_id` | PASS（既有） |
| Phase 3 `implement` assemble | 执行上下文含 `T-IMPL-MARKER-991177` / `src/order_export.py` / `ASSERT_EXPORT_MARKER_991177` |
| Phase 3 `diagnose` assemble | 执行上下文含失败断言 / 实际输出 / `RESTORE_ACTION_ALPHA` |
| 真实 Cursor/ZCode 会话 | **未验证** |
| 宿主账单 | **未测** |

入口：`flow_gate.load_rules(--action)` → `GOV.assemble` → `task_contract.action_inject`（非仅槽位名/SKILL 文本）。

## 回归

| 项 | 结果 |
|----|------|
| `python3 -m unittest tests.test_clarify_dispatch_parity` | **20 OK** |
| `python3 scripts/clarify_parity_accept.py` | **exit 0**（含原 A–E / 场景 C） |
| P0–P5 slim 组包 / flow_gate 默认 full | 保持 |
| `verify.py decision-consistency` advisory / `--strict` | 保持 |
| `verify.py all` | 见 `verify-all.log`（分类如下） |

### `verify.py all` 失败分类

| 类别 | 项 |
|------|----|
| **本 change 交付缺口（本轮适用已修）** | 集合 ID-only、单票范围、旧 PASS 覆写、assemble 送达 — 由专项单测 + accept 脚本覆盖；**非** `verify.py all` 行项 |
| **既有（活动 change 骨架未填）** | `specs` / `human-brief` / `constituent-depth` / `business-landing` / `reports` / `architecture` / `completion` / `clarify` / `assumptions` / `gate-binding` / `requirement-ledger` 等（与上轮终报「待填」一致；非本轮行为阻断范围） |
| **环境** | `project-discovery` / `index-freshness` / `architecture-consistency` 指纹过期 |

## 运行时副本

- 规则集 revision 仍 = `46f39cedab3c`（未改 AGENTS / WORKFLOW / glossary；组包内容本轮未改）
- 已执行 `scripts/install-agent-runtime.sh --host all`（同步含 `flow_gate` / `consistency` 的 workflow 副本）
- `verify.py revision` → PASS（Cursor / ZCode 派生标记一致）

## Token / 账单

- 组包估算：与上轮同口径（P0 slim ≈18919 等）；本轮未改 rule-packs → **组包内容未变**
- 宿主账单：**未测**

## 剩余未验证

1. Cursor / ZCode **真实弹窗**与交互审批  
2. 宿主 **用量账单**  
3. 真实 IDE 会话里专家消费 assemble 上下文（CLI/`GOV.assemble` 已证；宿主会话标未验证）  
4. 活动 change OpenSpec 骨架补齐 / G0–G5 台账（非本轮缺陷范围）
