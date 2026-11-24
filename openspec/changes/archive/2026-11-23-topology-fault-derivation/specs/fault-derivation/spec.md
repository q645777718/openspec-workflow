---
capability: fault-derivation
change: topology-fault-derivation
status: spec'd
---

# Capability: fault-derivation

## Purpose

为流水线提供拓扑故障推导的可填模板与可复跑机械核：活动变更须在测试策略中给出七信号故障推导表与反向验证表，或给出合法 N/A；校验默认警告、严格模式可阻断。

## Requirements

### R1 七信号表形状

系统 SHALL 要求活动变更的测试策略存在「结构性风险 / 故障推导」节，并按固定顺序列出 S1–S7 七个信号；每行须给出识别信号、触发证据（触发或「未触发」加理由）、应推导用例、可观察断言口径、测试层次、环境工具与验收样本编号，或整表/整节 N/A 且含理由。

#### Scenario: 缺表

- **WHEN** 活动变更有测试策略但缺七信号表且无合法 N/A
- **THEN** 严格模式下的故障推导核对 FAIL；默认模式记警告

#### Scenario: 表头不误判

- **WHEN** 七信号表与反向验证表使用标准 Markdown 表头
- **THEN** 表头不被当作数据行，形状核对 PASS

### R2 断言可观察

系统 SHALL 要求触发信号的断言口径可观察：禁止「线程刚好醒来」「碰巧成功」等 flaky 措辞，也禁止只断言方法返回成功。

#### Scenario: flaky 断言

- **WHEN** 触发信号的断言含 flaky 禁语
- **THEN** 严格模式下的故障推导核对 FAIL

### R3 反向验证表

系统 SHALL 要求：任一信号触发时，反向验证表至少一行，且结论为「抓住」。

#### Scenario: 触发却结论未抓住

- **WHEN** 触发信号存在但反向验证结论为「未抓住」或缺失
- **THEN** 严格模式 FAIL

#### Scenario: 自测负样本

- **WHEN** 自测注入删触发行 / flaky 断言 / 结论未抓住
- **THEN** 三个负样本均被检出

### R4 校验器接线与运行时副本

系统 SHALL 将故障推导核对默认接入为警告级，并接入全量检查与自测；机械命令须与命令表双向无差集；规则变更的运行时副本派生标记 revision SHALL 等于规则集当前 revision。

#### Scenario: 默认不误伤

- **WHEN** 存在形状缺口且未启用严格模式
- **THEN** 结论为 PASS 并输出警告行，不阻断

#### Scenario: 严格可阻断

- **WHEN** 存在形状缺口且启用严格模式
- **THEN** 结论为 FAIL

#### Scenario: revision 对齐

- **WHEN** 规则集当前 revision 为 R
- **THEN** 运行时副本派生标记 revision = R

## Acceptance Criteria

- **AC1**：本变更的测试策略七信号逐行齐备，反向验证结论为「抓住」。
- **AC2**：三个自测负样本全部被抓；合法表头不再误报。
- **AC3**：命令表双向差集为空；默认警告、严格失败。
- **AC4**：运行时副本派生标记 revision 与规则集一致。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|-----------|--------|----------|----------|-----------------|------|
| FD-R1-1 | 七信号与字段形状 | 命令输出 | 缺行/非法层次在严格模式 FAIL | Phase 2 / 质检 | fatal |
| FD-R2-1 | flaky 禁语 | 命令输出 | 含禁语在严格模式 FAIL | Phase 3 / 测试一体化 | fatal |
| FD-R3-1 | 反向验证抓住 | 命令输出 | 触发无反向或未抓住在严格模式 FAIL | Phase 3 / 测试一体化 | fatal |
| FD-R4-1 | 命令表双向差集 | 命令输出 | 子命令与命令表行双向无差集 | Phase 2 / 质检 | fatal |
| FD-R4-2 | 默认警告、严格失败 | 命令输出 | 非严格仅警告；严格 FAIL | Phase 3 / 测试一体化 | fatal |
| FD-R4-3 | 运行时副本 revision | 复算核对 | 派生标记 revision = 规则集 revision | Phase 5 / 归档 | fatal |

## Definition of Done

- [x] 测试策略模板含七信号表与反向验证表
- [x] 校验器含故障推导子命令，并接入全量检查与自测
- [x] 规则文档的警告级清单与 Phase 3 出口形状核对已接线
- [x] 执行文档的命令表与 Phase 3 检查项已接线
- [x] 词汇表含相关术语
- [x] 本变更测试策略七信号逐行 + 反向验证抓住
- [x] **运行时副本已同步，且其派生标记的 `revision` 已更新**
- [x] 命令表双向差集为空；自测中故障推导相关项 PASS

## R↔V

| Requirement | Validation |
|-------------|------------|
| R1 七信号表形状 | FD-R1-1 |
| R2 断言可观察 | FD-R2-1 |
| R3 反向验证表 | FD-R3-1 |
| R4 校验器接线与运行时副本 | FD-R4-1, FD-R4-2, FD-R4-3 |
