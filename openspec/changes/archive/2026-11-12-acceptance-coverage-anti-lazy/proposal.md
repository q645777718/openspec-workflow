# Proposal: acceptance-coverage-anti-lazy

## Problem Statement

`test-quality` 保证边界**类目**地板；`criterion-authorship` 保证样本作者独立。二者仍允许「每适用类 1 条」合法过 G2，远低于真人 QA 对一功能展开的完备度。

## Proposed Solution

1. **等价类/组合清单先行**（fatal）— 样本映射清单行  
2. **新建 `testing-acceptance-adversary`**（Maker≠Checker）产缺口攻击清单  
3. **对抗关闭规则**（高严补齐/改判据；低严可推迟；未分级/未处理 fatal）；high 触发写死在规约  
4. **漏测探针活库** + change 勾选 fatal  
5. **样本密度下限** advisory  

## Capabilities

| Capability | 动作 |
|------------|------|
| `acceptance-coverage-completeness` | **新增** |
| `criterion-authorship` | delta：样本作者须出清单 |
| `gate-quality` | delta：G2 增列完备度 fatal/advisory 项 |

## Impact

- 专家 16→17；阶段数不变  
- 配置清单产物 + G2 paths  
- 模板 / 词汇表 / WORKFLOW / verify  

## Alternatives Rejected

- 一律 ≥100 KPI（死条款）  
- Phase 2 裁判兼对抗（Maker=Checker）  
- 单开新阶段  

## Shared Understanding

见 `requirements-decomposition.md`；用户 2026-11-12 确认并授权一路至归档。
