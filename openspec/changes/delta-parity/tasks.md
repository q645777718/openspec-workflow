# 任务: delta-parity

## T01 增量语法模板 + proposal Capabilities 节

- [x] `templates/spec-delta.md`：三操作头语法契约 + `R{}` 占位说明 + skip_specs 约定
- [x] `templates/proposal.md` 增 `## 2′. Capabilities`（New/Modified Capabilities + skip_specs 勾选）
- 验收：`pytest -q tests/test_delta_merge.py -k proposal_capabilities_section`

## T02 校验器增量分支 + skip_specs

- [x] `verify.py check_specs`：操作头识别（D1）；每 Requirement ≥1 Scenario 或 ≥1 V-ID 行（D2）
- [x] `.openspec.yaml` 声明 `skip_specs: true` 豁免（D3）；错拼头 `## Added Requirements` 显式诊断不静默（N1）
- [x] REMOVED 条目正文可省略（模板约定，不做 D2 检查）
- 验收：`pytest -q tests/test_delta_merge.py -k DeltaVerifyTests`

## T03 合并器

- [x] `scripts/wf/spec_merge.py`：ADDED 自动落号（R 段接续 + V-ID 行 `R{}` 落号，覆盖列裸 `R{}` 一并落号）/ MODIFIED 保留原 R 号整段替换 + V-ID 行替换 / REMOVED 删段删矩阵行
- [x] 幂等：同标题同正文二次 ADDED 跳过；INDEX.md 同 change 行替换不重复
- [x] fail closed：MODIFIED/REMOVED 目标缺失、ADDED 同名冲突、ADDED 缺矩阵行 ⇒ MergeError（D8）
- [x] 原子写：tmp + `os.replace`，不留半成品（N2）；主 spec 缺失时建骨架（D7）
- 验收：`pytest -q tests/test_delta_merge.py -k DeltaMergeTests`

## T04 ship 接线

- [x] `osw_ship.ship()` 在 `mark_shipped`/MANIFEST 之前调用合并器；`skip_specs: true` 跳过
- [x] 被拒时无 MANIFEST 落盘；`osw new` 自动写 `skip_specs: false` 声明
- 验收：`pytest -q tests/test_delta_merge.py`（全套）+ `pytest -q tests/test_osw_phase2.py`（ship 流程回归）

## T05 回归全绿 + dogfood

- [x] 全量 pytest 通过（833 passed, 5 skipped）；verify all 全绿
- [x] 存量 39 份主 spec 零改写（N3）；本 change 规约自身用新操作头语法（新能力纯 ADDED）
- 验收：`python3 scripts/verify.py all`
