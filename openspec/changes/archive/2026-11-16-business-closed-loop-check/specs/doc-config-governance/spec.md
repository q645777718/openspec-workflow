# Delta: doc-config-governance

## MODIFIED Requirements

### R2 技能数量口径

**32 个技能 = 24 上游内嵌 + 5 OpenSpec 自带 + 3 本仓自建**（含 `business-closed-loop-check`）。允许清单含「32 个技能」「3 个本仓自建技能」。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 | 分级 |
|-----------|--------|----------|----------|----------|------|
| V4-R2-1 | 技能数量口径 | 允许清单法 | 清单外 = 0 | G2 | fatal |

## Definition of Done

- [x] 允许清单与 AGENTS 已更新为 32 / 3
- [x] **运行时副本已同步，且其派生标记的 `revision` 已更新**
- [x] `verify.py skill-count` PASS

## Test Strategy

### 双向样本

| ID | G | B |
|----|---|---|
| G-V4-R2-1 / B-V4-R2-1 | 32/3 口径 | 写回 31/2 → skill-count FAIL |

### 既有缺口登记

- 未改行不追溯。触发条件 = 其下次被修改。
