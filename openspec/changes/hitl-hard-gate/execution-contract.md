# 执行契约: hitl-hard-gate

**Change**: `hitl-hard-gate`
**Status**: in-progress
**Owner**: —
**输入**: proposal.md、design.md、`specs/hitl/spec.md`、`selection-matrix.md`
**范围权威**: `specs/hitl/spec.md` R1–R6
**Blocked by（change 级）**: —
**HITL 载荷**（仅认）：`APPROVED` | `REVISE`+文档 | `ACCEPT_WITH_RISKS`+风险表 | `BLOCKED`+三段 brief
**角色锁**：Phase 3 **禁止**静默改规约；若必须改 spec → 先作废 G2，退回 Phase 1。

## 0. 切片说明

- 串行 / 并行约束：本流水线**不允许并行派发**；按 blocking edges 逐张推进。
- 垂直切片原则：每张票贯穿所需层，可独立 demo / verify。
- W0 以「未配置 → 阻断」最薄链路代替跨模块 seam 验证。

## 1. W00 — 最薄端到端路径

- **Title**: 未初始化即阻断的最小链路
- **What it delivers**: `osw state advance --phase S0` 在未配置决策门禁时被拒并给出补救命令。
- **Blocked by**: —
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L3（端到端）
- **落地文件集**:
  - `scripts/osw_state.py`
- **AS refs**: V-R1-1, V-R7-1
- **implementation notes**: 只实现最小字段与一条失败路径；不做功能扩展。
- **Acceptance criteria**:
  - [ ] `pytest -q tests/test_hitl_hard_gate.py -k unconfigured_blocks` 通过
  - [ ] 证据（命令 + 输出）入台账

## 2. T01 — 判定函数

- **Title**: `require_decisions_ok` + 阶段键归一化
- **What it delivers**: 统一判定入口，未配置/缺决策/篡改都抛 `StateError`。
- **Blocked by**: W00
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L2（领域逻辑）
- **落地文件集**:
  - `scripts/osw_state.py`
- **AS refs**: V-R1-1, V-R1-2, V-R2-1, V-R6-1
- **implementation notes**: 无必需类型的阶段（如 S4）不阻断。
- **Acceptance criteria**:
  - [ ] `pytest -q tests/test_hitl_hard_gate.py -k "unconfigured or missing"` 通过
  - [ ] 篡改记录抛干净的 `StateError`

## 3. T02 — 推进接线

- **Title**: `osw state advance` / `osw run` 前置门禁
- **What it delivers**: 缺决策拒绝推进；`--force` 不跳过。
- **Blocked by**: T01
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L2（领域逻辑）
- **落地文件集**:
  - `scripts/osw_state.py`
  - `scripts/osw_run.py`
- **AS refs**: V-R2-1, V-R2-2
- **implementation notes**: `--force` 只跳阶段序。
- **Acceptance criteria**:
  - [ ] `pytest -q tests/test_hitl_hard_gate.py -k "advance or force"` 通过

## 4. T03 — 发布接线

- **Title**: `osw ship` 首行判定
- **What it delivers**: 被拒时不留 `MANIFEST.json`。
- **Blocked by**: T01
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L2（领域逻辑）
- **落地文件集**:
  - `scripts/osw_ship.py`
- **AS refs**: V-R3-1
- **implementation notes**: 判定必须在任何写入之前。
- **Acceptance criteria**:
  - [ ] `pytest -q tests/test_hitl_hard_gate.py -k ship` 通过

## 5. T04 — verify 升级

- **Title**: `verify.py decision` 升 FAIL
- **What it delivers**: 未初始化活动 change 判 FAIL；归档豁免。
- **Blocked by**: T01
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L1（对外契约）
- **落地文件集**:
  - `scripts/verify.py`
- **AS refs**: V-R4-1, V-R4-2
- **implementation notes**: 移出 `ADVISORY_CHECKS`。
- **Acceptance criteria**:
  - [ ] `pytest -q tests/test_hitl_hard_gate.py -k verify_decision` 通过

## 6. T05 — 自动初始化

- **Title**: `osw new` 写决策门禁配置
- **What it delivers**: 新 change 一开始即 `mode=all`、`enabled=true`。
- **Blocked by**: T03
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L2（领域逻辑）
- **落地文件集**:
  - `scripts/osw_new.py`
- **AS refs**: V-R5-1
- **implementation notes**: 失败必须可见，不静默降级。
- **Acceptance criteria**:
  - [ ] `pytest -q tests/test_hitl_hard_gate.py -k new_autoinits` 通过

## 7. T06 — 防篡改

- **Title**: `StoreCorrupt` 转干净阻断
- **What it delivers**: 改记录不改哈希 ⇒ 阻断。
- **Blocked by**: T01
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L3（持久化）
- **落地文件集**:
  - `scripts/osw_state.py`
- **AS refs**: V-R6-1
- **implementation notes**: 不暴露 traceback。
- **Acceptance criteria**:
  - [ ] `pytest -q tests/test_hitl_hard_gate.py -k tampered` 通过

## 8. T07 — 回归与夹具

- **Title**: 既有套件补齐夹具，全量不回归
- **What it delivers**: `tests/gate_fixture.py` + 20 个测试补夹具。
- **Blocked by**: T06
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L3（端到端）
- **落地文件集**:
  - `tests/gate_fixture.py`
  - `tests/test_hitl_hard_gate.py`
- **AS refs**: V-R1-1, V-R2-1
- **implementation notes**: 夹具只用于非 HITL 用例；HITL 用例不调用「一键全批」。
- **Acceptance criteria**:
  - [ ] `.venv/bin/python -m pytest -q tests/` 全绿
