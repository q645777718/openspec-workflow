# Delta: doc-config-governance（cross-capability-interaction-probe）

## MODIFIED Requirements

### R2 技能数量口径（允许清单法）

系统 SHALL 将技能数量唯一定义为：**31 个技能 = 24 个上游内嵌技能 + 5 个 OpenSpec 自带技能 + 2 个本仓自建技能**（`codegraph-impact` + `cross-capability-probe`）。允许清单片段 MUST 含「31 个技能」「24 个上游内嵌技能」「5 个 OpenSpec 自带技能」「2 个本仓自建技能」。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 | 分级 |
|-----------|--------|----------|----------|----------|------|
| V4-R2-1 | 技能数量口径统一 | 允许清单法扫描三份文档+运行时协议 | 清单外片段命中数 = 0；清单含 31/24/5/2 本仓自建 | G2 | fatal |

## Definition of Done

- [x] 允许清单与 AGENTS 权威口径已更新为 31 / 2 本仓自建
- [x] `verify.py skill-count` PASS
- [x] 范围未超出本 change（仅计数口径增量）

## Test Strategy

### 双向样本（good / bad）

| ID | 必过 G（构造） | 必失败 B（构造） |
|----|----------------|------------------|
| G-V4-R2-1 / B-V4-R2-1 | 清单与 AGENTS 均为 31/2 | 写回「30 个技能」或「1 个本仓自建技能」→ skill-count FAIL |

### 既有验证项缺口登记

- 本 capability 其余未改行：不追溯。触发条件 = 其下次被修改。
