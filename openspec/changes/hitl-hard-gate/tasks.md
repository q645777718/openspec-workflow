# 任务: hitl-hard-gate

## T01 决策门禁判定函数

- [x] `osw_state.require_decisions_ok(change, phase)`：阶段键归一化（`S0`→`0`）
- [x] 未初始化 ⇒ 该阶段全部必需类型视为缺失（有必需类型才阻断）
- [x] 缺决策 / 待回答 / 失效 ⇒ 点名类型 + 给补救命令
- [x] `StoreCorrupt` ⇒ 干净的 `StateError`（不暴露 traceback）
- 验收：`pytest -q tests/test_hitl_hard_gate.py -k unconfigured`

## T02 推进入口接线

- [x] `osw state advance` 前置 `require_decisions_ok`；`--force` 不跳过
- [x] `osw run collect` / `auto` 推进 S4 前同样过门禁
- 验收：`pytest -q tests/test_hitl_hard_gate.py -k "advance or force"`

## T03 发布入口接线

- [x] `osw ship` 在**任何写入之前**判定决策门禁（被拒不留 MANIFEST.json）
- 验收：`pytest -q tests/test_hitl_hard_gate.py -k ship`

## T04 verify 门禁升级

- [x] `decision` 移出 `ADVISORY_CHECKS`（升 FAIL）
- [x] 未初始化活动 change ⇒ FAIL 并给补救命令
- [x] 归档 change 豁免
- 验收：`pytest -q tests/test_hitl_hard_gate.py -k verify_decision`

## T05 新 change 自动初始化

- [x] `osw new` 写 `.flow/decision-gate.json`（enabled=true, mode=all）
- 验收：`pytest -q tests/test_hitl_hard_gate.py -k new_autoinits`

## T06 防篡改

- [x] 决策记录被改（哈希不符）⇒ 阻断
- 验收：`pytest -q tests/test_hitl_hard_gate.py -k tampered`

## T07 回归与夹具

- [x] `tests/gate_fixture.py` 共享夹具（合成批准，仅用于非 HITL 用例）
- [x] 既有 20 个测试补齐夹具，全量套件不回归
- 验收：`.venv/bin/python -m pytest -q tests/`

## 依赖图

```text
T01 → T02 → T03 → T05
        └→ T04 ──┘
T06 → T07
```
