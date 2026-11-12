---
capability: criterion-authorship
change: acceptance-coverage-anti-lazy
---

# Delta：criterion-authorship

## ADDED Requirements

### R6 等价类/组合清单义务

- 验收样本作者在产出验收样本集时，**必须**同时起草**等价类/组合清单**，并保证每条样本映射清单行（或登记推迟）。
- 清单与样本同属 Phase 1 协同产物，进入 G2 被审产物集（路径由配置清单声明）。
- 本要求**不**改变「不写实现 / 不改规约 / 不裁决 pass」的既有禁止项。
- 与验收对抗者 **Maker≠Checker**：不得兼任本 change 的对抗者产出身份。

## Acceptance Criteria

- **AC-R6**：样本作者边界输出含清单；配置清单注册清单产物；G2 paths 含清单。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 阶段/角色 | 分级 |
|-----------|--------|----------|----------|-----------|------|
| V7-R6-1 | 清单义务接线 | 文档核对 | 作者边界+配置清单+G2 paths 齐备 | Phase 2 | fatal |

### 双向样本

- **G-V7-R6-1**：三处声明齐备 → 通过  
- **B-V7-R6-1**：配置清单删去 equivalence-inventory → 不通过  

**既有缺口登记**：本 delta 未修改的既有验证项不追溯；数量见主规约；触发条件 = 其下次被修改。

## Definition of Done

- [ ] V7-R6-1 通过  
- [ ] 全部 fatal 验证项通过  
- [ ] advisory 验证项已记录结论（本 delta 无新增 advisory）  
- [ ] 全部改动限于本 change 交付范围  
- [ ] 运行时副本同步条以 `acceptance-coverage-completeness` DoD 引用覆盖  
