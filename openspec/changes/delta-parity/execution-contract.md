# Execution Contract: delta-parity

**Change**: `delta-parity`
**Status**: designed
**Owner**: engineering-software-architect
**输入**: proposal.md、design.md、规约（`specs/delta-parity/spec.md`）、test-strategy.md
**范围权威**: Phase 0 对齐记录（issue.md）
**Blocked by（change 级）**: —
**HITL 载荷**（仅认）：`APPROVED` | `REVISE`+文档 | `ACCEPT_WITH_RISKS`+风险表 | `BLOCKED`+三段 brief
**角色锁**：Phase 3 禁止静默改规约；若必须改 spec → 先作废 G2，退回 Phase 1。

## 0. 切片说明

- 串行推进：T01 → T02 → T03 → T04 → T05（合并器是校验器与 ship 的共同依赖）。
- 垂直切片：每票独立可测（pytest -k），无跨端契约。
- 本 change 为工具仓自身改造，无 W0 spike 必要（骨架 = 现有 templates/ + scripts/wf/ 惯例）。

## 1. 任务票

### T01 增量语法模板 + proposal Capabilities 节

- **Title**: 增量语法供给
- **What it delivers**: `templates/spec-delta.md`（三操作头契约 + `R{}` 占位示例）与 `templates/proposal.md` 的 `## 2′. Capabilities` 节。
- **Blocked by**: —
- **attempt**: 0
- **Acceptance criteria**:
  - [ ] 模板含三操作头与占位示例（`-k spec_delta_template_exists`）
  - [ ] proposal 含 New/Modified Capabilities 与 skip_specs（`-k proposal_capabilities_section`）

### T02 校验器增量分支 + skip_specs

- **Title**: 增量语法校验
- **What it delivers**: `check_specs` 操作头识别（D1）、条目完整性（D2）、skip_specs 豁免（D3）、错拼头显式诊断（N1）。
- **Blocked by**: T01
- **attempt**: 0
- **Acceptance criteria**:
  - [ ] `pytest -q tests/test_delta_merge.py -k DeltaVerifyTests` 全绿

### T03 合并器

- **Title**: 操作头到主 spec 的翻译与写入
- **What it delivers**: `scripts/wf/spec_merge.py`：落号/替换/删除、幂等、fail closed、原子写、INDEX 登记。
- **Blocked by**: T01
- **attempt**: 0
- **Acceptance criteria**:
  - [ ] `pytest -q tests/test_delta_merge.py -k DeltaMergeTests` 全绿（D4–D9）

### T04 ship 接线

- **Title**: 发布前自动合并
- **What it delivers**: `ship()` 在 mark_shipped/MANIFEST 之前合并；skip_specs 跳过；被拒无 MANIFEST。
- **Blocked by**: T03
- **attempt**: 0
- **Acceptance criteria**:
  - [ ] `pytest -q tests/test_delta_merge.py` + `tests/test_osw_phase2.py` 全绿

### T05 回归全绿 + dogfood

- **Title**: 全量回归与本 change 自证
- **What it delivers**: 全量 pytest + verify all 通过；存量主 spec 零改写；本 change 规约用新语法书写。
- **Blocked by**: T02, T04
- **attempt**: 0
- **Acceptance criteria**:
  - [ ] `python3 scripts/verify.py all` PASS
  - [ ] `python3 -m pytest -q tests/` 全绿
