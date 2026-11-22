# Delta: doc-config-governance

## MODIFIED Requirements

### R2 技能数量口径

**33 个技能 = 24 个上游内嵌技能 + 5 个 OpenSpec 自带技能 + 4 个本仓自建技能**（本仓自建含 `codegraph-impact`、`cross-capability-probe`、`business-closed-loop-check`、`tdd-readability`）。

允许清单片段更新为：「33 个技能」「24 个上游内嵌技能」「5 个 OpenSpec 自带技能」「4 个本仓自建技能」。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 | 分级 |
|-----------|--------|----------|----------|----------|------|
| V4-R2-1 | 技能数量口径 | 允许清单法 | 清单外片段 = 0；权威口径为 33/4 | Phase 2 | fatal |

## Definition of Done

- [ ] 允许清单与规则文档已更新为 33 / 4
- [ ] **运行时副本已同步，且其派生标记的 `revision` 已更新**
- [ ] `verify.py skill-count` PASS

## Test Strategy

### 双向样本

| ID | G | B |
|----|---|---|
| G-V4-R2-1 / B-V4-R2-1 | 33/4 口径 | 写回 32/3 且未改 allowlist → skill-count 对旧文 FAIL 或清单外片段 |

### 既有缺口登记

- 未改行不追溯。触发条件 = 其下次被修改。
