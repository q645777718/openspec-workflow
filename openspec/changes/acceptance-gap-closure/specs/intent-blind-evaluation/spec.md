---
capability: intent-blind-evaluation
change: acceptance-gap-closure
status: spec'd
---

# Capability: intent-blind-evaluation（意图识别盲测）

## Purpose

把意图识别从「静态案例清单」升级为**可复跑、可评分、可复测**的评测：盲测输入与答案分离，评分表逐例留判定与依据，机械 runner 只校验完备性而不冒充模型能力。

## Requirements

### R1 盲测输入与答案隔离

评测集 SHALL 含至少 10 条历史需求盲测输入；输入 MUST 只保留原始需求文本，不得含后续澄清、决策、实现或缺陷信息。答案键 MUST 独立存放；runner MUST 提供泄漏检查（答案键内容不得出现在盲测输入中）。

#### Scenario: 答案泄漏

- **WHEN** 盲测输入文件包含答案键中的期望 bucket 字符串
- **THEN** 泄漏检查命中并判定该输入不可用

### R2 可复跑 runner 与完备校验

runner SHALL 提供 prepare / check-leakage / validate / stats 四类操作；validate MUST 在评分表存在空行、缺 run 记录、verdict 越域或缺判分依据时以非零退出，且 MUST NOT 输出通过率。

#### Scenario: 评分表空缺

- **WHEN** 任一案例缺四项判定之一
- **THEN** validate 非零退出且不产生通过率

### R3 逐例判定与报告

评分表 SHALL 对每个案例记录：关键遗漏是否发现、无依据新增需求数、可由代码库自答却仍询问的问题数、问题是否改变业务规则/架构/验收；MUST 附判分依据。报告 MUST 注明模型、提示词、仓库版本与人工评审人，并 MUST 显式声明自评局限。

#### Scenario: 报告缺评审人

- **WHEN** 报告缺少人工评审人字段
- **THEN** 该报告不成立，不得计入验收

### R4 已知漏问反例与复测

评测 MUST 含至少一个已知漏问案例；MUST 记录修前判定（FAIL）、反例、修复动作与修后复测（PASS）。

#### Scenario: 只有修后结果

- **WHEN** 只记录修后通过而无修前失败记录
- **THEN** 不满足 R4

## Acceptance Criteria

- **AC1**：12 条盲测 + 18 条回归的评分表无空格，runner validate 退出 0。
- **AC2**：泄漏检查 0 命中；注入答案串时命中。
- **AC3**：已知漏问有修前 FAIL / 修后 PASS 两段证据。
- **AC4**：报告含模型、提示词哈希、revision、人工评审人（未签核须标注）。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|-----------|--------|----------|----------|-----------------|------|
| IBE-R1-1 | 盲测输入与答案隔离、泄漏检查 | 命令执行 | 0 命中；注入即命中 | Phase 3 / 测试一体化 | fatal |
| IBE-R2-1 | runner 完备校验 | 命令执行 | 空缺即非零且无通过率 | Phase 3 / 测试一体化 | fatal |
| IBE-R3-1 | 评分表四项判定与报告字段 | 命令执行 + 审阅 | 无空格；字段齐 | Phase 3 / 测试一体化 | fatal |
| IBE-R4-1 | 已知漏问修前/修后 | 命令执行 | 修前 FAIL、修后 PASS | Phase 3 / 测试一体化 | fatal |

## Definition of Done

- [ ] R1–R4 均有实现落点；Validation Matrix 每条 Requirement ≥1 行
- [ ] 盲测 12 条与回归 18 条评分表无空格
- [ ] 已知漏问反例与复测证据入仓
- [ ] 报告注明模型/提示词/版本/评审人与自评局限
- [ ] 不以格式校验或 fixture 通过冒充模型意图识别通过
- [ ] 未扩大 Non-Goals

## R↔V

| Requirement | Validation |
|-------------|------------|
| R1 盲测输入与答案隔离 | IBE-R1-1 |
| R2 可复跑 runner 与完备校验 | IBE-R2-1 |
| R3 逐例判定与报告 | IBE-R3-1 |
| R4 已知漏问反例与复测 | IBE-R4-1 |
