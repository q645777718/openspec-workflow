# 提案: hitl-hard-gate

## 为什么

HITL（human-in-the-loop）此前只是文档纪律：`decision_ctl status` 显示 0 条决策记录、
`mode: unconfigured`，`gate.ok: true`，change 照样能 `osw ship` 成功。
`verify.py decision` 是 advisory，`osw state advance` / `osw ship` 不查决策门禁。
结果是「用户确认」可以完全被跳过——这是软门禁。

## 改什么

1. **fail closed**：未初始化决策门禁的活动 change 视为「缺该阶段全部必需决策」，
   不再放行（用户明确要求：不做默认 unconfigured 不阻断）。
2. `osw state advance` 前置 `require_decisions_ok`；`--force` 也不跳过决策门禁。
3. `osw ship` 在任何写入之前判定决策门禁（避免被拒时留下 MANIFEST.json）。
4. `osw run collect` / `auto` 推进 S4 前同样过门禁。
5. `verify.py decision` 由 advisory 升 **FAIL**；归档 change 豁免（冻结历史不追溯）。
6. `osw new` 自动写 `.flow/decision-gate.json`（新 change 一开始就是已配置状态）。
7. 决策存储损坏/被篡改（`StoreCorrupt`）转成干净的 `StateError` 并阻断。
8. `tests/test_hitl_hard_gate.py` 12 例回归 + `tests/gate_fixture.py` 共享夹具。

## 影响

- 兼容性：**有意破坏**——既有活动 change 在补齐真实决策前会变红。
- 迁移：每个活动 change 需 `decision_ctl init` + 记录真实人工决策。
- 边界：本 change 只能证明「有记录且未被篡改」，不能证明「用户真的说过」；
  宿主 UI 证据需另附，代码里如实标注，不冒充。
