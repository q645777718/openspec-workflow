# Delta: human-readable-layer

## MODIFIED Requirements

### R4 无新增斜杠技能（口径随 doc-config）

本 capability **仍**禁止为本层新增 pinned 斜杠技能。技能总数口径跟随 `doc-config-governance`：**33 个技能（24+5+4）**；`tdd-readability` 为非 pinned 本仓自建，不违本条。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 | 分级 |
|-----------|--------|----------|----------|----------|------|
| HB-R4-1 | 无新增斜杠技能且口径一致 | pinned 清单 + 允许清单 | pinned 未增 `tdd-readability`；口径 33/4 | Phase 2 | fatal |

## Definition of Done

- [ ] HB-R4-1 口径与 doc-config 一致

## Test Strategy

### 双向样本

- **`G-HB-R4-1`**：pinned 不含 companion；口径 33 ⇒ 通过。
- **`B-HB-R4-1`**：把 companion 写入 pinned ⇒ 不通过。
