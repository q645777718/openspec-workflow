# Plan: 规格增量对齐上游 —— 操作头增量层 + ship 归档自动合并（路线 b）

## Definition of Done（每条必须可判定）

| id | Given | When | Then | 验证命令 |
|----|-------|------|------|----------|
| D1 | 一个含 `## ADDED Requirements` 操作头的 change 规约 | 跑 `verify.py specs` | 操作头被识别为合法增量；缺操作头且非全篇重写时给出可诊断输出 | `pytest -q tests/test_delta_merge.py -k added_head_recognized` |
| D2 | 每条 `### Requirement:` 无任何 Scenario 且无对应 V-ID 行 | 跑校验 | FAIL 并点名该 Requirement | `pytest -q tests/test_delta_merge.py -k requirement_needs_scenario_or_vid` |
| D3 | `.openspec.yaml` 声明 `skip_specs: true` 的 change（纯重构） | 跑校验 | 豁免 delta 检查，不误报 | `pytest -q tests/test_delta_merge.py -k skip_specs_exempt` |
| D4 | change 规约带 `## ADDED Requirements` + 一条新 Requirement | 跑 `osw ship` | `openspec/specs/<cap>/spec.md` 追加该 Requirement；INDEX.md 自动登记一行 | `pytest -q tests/test_delta_merge.py -k ship_merges_added` |
| D5 | 主 spec 已有同名 Requirement，增量带 `## MODIFIED Requirements` | 跑 `osw ship` | 主 spec 中该 Requirement 正文被替换；同名 V-ID 矩阵行同步更新 | `pytest -q tests/test_delta_merge.py -k ship_merges_modified` |
| D6 | 主 spec 已有同名 Requirement，增量带 `## REMOVED Requirements` | 跑 `osw ship` | 主 spec 删除该 Requirement；INDEX.md 冲突列外的「更新」数相应变化 | `pytest -q tests/test_delta_merge.py -k ship_merges_removed` |
| D7 | 增量引用了不存在的能力目录 + ADDED 头 | 跑 `osw ship` | 自动创建 `openspec/specs/<cap>/spec.md` 骨架（Purpose + Requirements）并落入内容 | `pytest -q tests/test_delta_merge.py -k ship_creates_capability_skeleton` |
| D8 | 增量 MODIFIED/REMOVED 指向主 spec 不存在的 Requirement | 跑 `osw ship` | 拒绝合并并点名缺失项（fail closed），MANIFEST 不落盘 | `pytest -q tests/test_delta_merge.py -k ship_rejects_missing_requirement` |
| D9 | 同一 change 重复 ship（幂等） | 第二次 `osw ship` | 合并结果不重复追加（幂等），INDEX.md 不重复登记 | `pytest -q tests/test_delta_merge.py -k merge_idempotent` |
| D10 | proposal.md 模板含 `## Capabilities` 节 | 检查模板 + 新脚手架产物 | 模板含 New/Modified Capabilities 与 `skip_specs` 说明；`osw new` 产物带该节 | `pytest -q tests/test_delta_merge.py -k proposal_capabilities_section` |

## 反向用例（由验收方写，开发方不看）

| id | 场景 | 期望 |
|----|------|------|
| N1 | 增量头拼写错误（`## Added Requirements`） | 不识别为操作头，按全篇重写给出诊断，不静默合并 |
| N2 | 合并中途磁盘满/写失败 | 不留下半份主 spec（先写 tmp 再 os.replace） |
| N3 | 39 份存量主 spec | 一份都不被改写（路线 b 承诺），`verify.py specs` 全绿 |

## 迁移义务

- 本 change 落地后，**新 change** 的规约增量须带操作头；存量活动 change（acceptance-coverage-closure、clarify-dispatch-parity）不追溯，其归档仍走手工路径。
