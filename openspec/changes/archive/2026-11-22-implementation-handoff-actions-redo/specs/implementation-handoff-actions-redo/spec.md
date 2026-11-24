---
capability: implementation-handoff-actions
change: implementation-handoff-actions-redo
status: spec'd
---

# 规约增量：implementation-handoff-actions（归档诚实收口）

> 本规约只描述规则与行为，不出现文件路径与代码片段。术语见词汇表。

## Purpose

在实现交接三动作能力本体已落地的前提下，保证归档台账与可复跑证据同真相，禁止证据 FAIL 却写 pass。

## Requirements

### R1 台账与证据同真相

活动 change 在宣称门禁 `pass` 且 `verified=true` 时，对应证据中的同名核对结论必须为通过；若证据为失败，则该门禁及其下游结论作废。

### R2 基准哈希单一真相

每个 fatal 门禁的 baseline-hash 必须等于采证完成时被审产物集的复算值；禁止同一门禁并存多套互斥哈希。

### R3 真实环境戳

台账环境戳必须为宿主与绝对路径与规则集 revision 三元组，不得使用夹具占位戳冒充真实运行。

### R4 归档无嵌套污染

归档目录不得包含同名嵌套的其它 change 混合产物；发现时须迁出隔离并登记。

## Acceptance Criteria

- **AC1**：`all`/`strict`/`workpad` 对 redo change FAIL=0。
- **AC2**：progress 的 G3/G4 与 redo workpad 一致。
- **AC3**：原 D 归档无嵌套同名目录；遗留已登记。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|-----------|--------|----------|----------|-----------------|------|
| IHR-R1-1 | 证据与台账同真相 | 核对 | evidence FAIL=0 且 workpad PASS | Phase 3 / Phase 5 | fatal |
| IHR-R2-1 | 哈希单一 | 复算 | 台账=复算 | Phase 3 | fatal |
| IHR-R3-1 | 环境戳 | 形状 | host:abs@rev | Phase 0 / Phase 3 | fatal |
| IHR-R4-1 | 无嵌套污染 | 目录 | 归档无同名嵌套 | Phase 5 | fatal |

## Definition of Done

- [x] 嵌套污染已迁出
- [x] redo workpad 真戳 + 哈希=复算
- [x] evidence FAIL=0 含 COMMAND
- [x] proposal/tasks/QC/review 形状齐
- [x] progress 与 workpad 同源
- [x] 原 D 遗留已登记 INDEX
- [x] **运行时副本已同步，且其派生标记的 `revision` 已更新**

## Test Strategy

### 双向样本

- `G-IHR-R1-1`：evidence FAIL=0 + workpad PASS
- `B-IHR-R1-1`：证据含 workpad FAIL 却台账 pass（原 D 反例）
- `G-IHR-R2-1`：单套哈希
- `B-IHR-R2-1`：多套哈希并存（原 D 反例）

### 既有验证项缺口登记

（本 change 不修改既有 IHA-* 验证项正文；触发条件 = 其下次被修改。）
