---
capability: test-effectiveness-and-readability
change: acceptance-gap-closure
status: spec'd
---

# Delta Spec: test-effectiveness-and-readability（本 change 增量）

> 本文件只新增 R7/R8；既有 R1–R6 见共享规约同名能力（test-effectiveness-and-readability）。同步时合并。

## Requirements

### R7 测试声明 ↔ 证据对账

测试策略的非功能适用性声明**必须**与证据对账：声明为「是/适用」的行**必须**指向覆盖矩阵中状态为已通过的测试标识，或指向存在的证据文件；**禁止**在「是/适用」行内同时写 `planned`/`N/A`（矛盾）。声明为 `N/A` **必须**给理由；声明为 `planned` **必须**给负责人与触发条件。

#### Scenario: 是 + planned

- **WHEN** 适用性列写「是」而方法列写 `planned`
- **THEN** 校验器判定矛盾并失败

#### Scenario: 证据路径不存在

- **WHEN** 声明引用的证据文件不存在或为空
- **THEN** 校验器失败并指出路径

### R8 未执行项不计已验证

未执行项**不得**进入「已验证」集合；校验与实际执行只认带命令与输出的已通过行。`planned` / `N/A` **不得**被计为通过。

#### Scenario: planned 计为通过

- **WHEN** 汇总把 `planned` 行计作通过
- **THEN** 违反 R8

## Acceptance Criteria

- **AC1**：活文档 test-strategy 无「是且无命令」行。
- **AC2**：`verify.py test-evidence --strict` 对「是+planned」失败。
- **AC3**：selftest 含该矛盾的负样本且被捕获。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|-----------|--------|----------|----------|-----------------|------|
| TE-R7-1 | 声明与证据对账 | 命令执行（测试证据检查） | 矛盾即失败 | Phase 3 / testing-integration | fatal |
| TE-R8-1 | 未执行不计已验证 | 命令执行 + 审阅 | planned/N-A 不计通过 | Phase 3 / testing-integration | fatal |

## Definition of Done

- [ ] R7–R8 均有实现落点；Validation Matrix 每条 Requirement ≥1 行
- [ ] 活文档与归档勘误完成
- [ ] selftest 负样本覆盖「是+planned」
- [ ] 未扩大 Non-Goals

## R↔V

| Requirement | Validation |
|-------------|------------|
| R7 测试声明 ↔ 证据对账 | TE-R7-1 |
| R8 未执行项不计已验证 | TE-R8-1 |
