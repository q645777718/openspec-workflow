---
capability: evidence-based-selection-order-redo
change: evidence-based-selection-order-redo
status: spec'd
---

# 规约：evidence-based-selection-order-redo（选型顺序归档收口）

> 本规约只描述规则与行为，不出现文件路径与代码片段。术语见词汇表。

## Purpose

在不重做选型顺序能力本体的前提下，修正 Change B 归档的证据链与门禁基准哈希冻结顺序，使台账与可复跑证据一致，并把原归档缺口登记为已知遗留。

## Requirements

### R1 证据先于冻结

门禁基准哈希必须在被审产物集（含证据目录）写入完成之后计算并写入台账；禁止先冻哈希再追加证据。

### R2 台账与证据同结论

活动变更的全量校验证据必须失败数为零，且台账中 G3/G4 的基准哈希等于复算值。

### R3 原归档遗留入索引

原 Change B 的隔离降级与证据漂移遗留必须登记到共享规约索引的已知遗留表，并在跨变更进度索引中可见。

### R4 产物形状对齐模板

提案源材料节、任务扫读节、质检语义对抗与复核节、审查复核记录必须符合现行模板必填节。

### R5 不改能力本体

选型顺序校验器、模板四步闸与命令表接线保持有效；不改上游技能库正文。

## Acceptance Criteria

- **AC1**：本变更证据目录含带命令行的全量校验输出，且失败数为零。
- **AC2**：台账核对通过；G3/G4 台账哈希等于复算。
- **AC3**：索引含原 B 遗留行；进度索引注明 redo。
- **AC4**：提案/任务/质检/审查形状符合模板。
- **AC5**：选型顺序严格模式对本变更仍通过；命令表双向差集为空。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|-----------|--------|----------|----------|-----------------|------|
| EBR-R1-1 | 证据先于哈希 | 比对 | 证据时间/内容先于台账哈希写入纪律成立 | Phase 3 | fatal |
| EBR-R2-1 | 全量校验失败数 | 命令输出 | FAIL=0 且 workpad PASS | Phase 3 | fatal |
| EBR-R2-2 | G3/G4 复算 | 解析核对 | 台账=复算 | Phase 3 | fatal |
| EBR-R3-1 | 遗留入索引 | 检索 | INDEX 含 L-B-ISO 与 L-B-EV | Phase 5 | fatal |
| EBR-R4-1 | 形状节 | 解析核对 | 模板必填节存在 | Phase 2 | fatal |
| EBR-R5-1 | 本体未毁 | 命令 | selection-order --strict PASS；commands 差集空 | Phase 3 | fatal |

## Definition of Done

- [x] 证据含 COMMAND 且 FAIL=0
- [x] workpad G3/G4 = 复算；workpad 子命令 PASS
- [x] INDEX/progress 登记 L-B-*
- [x] proposal/tasks/QC/review 形状齐备
- [x] 未改上游技能；未就地改原 B 归档正文
- [x] **运行时副本已同步，且其派生标记的 `revision` 已更新**（本轮规则集未再改 revision；保持 `360fb48e5ba7`）

## Test Strategy

### 双向样本

- `G-EBR-R2-1`：verify all FAIL=0 ⇒ 通过
- `B-EBR-R2-1`：先冻后写 evidence ⇒ workpad drift（本轮用正向纪律避免）
- `G-EBR-R5-1`：selection-order --strict PASS
- `B-EBR-R5-1`：既有 selftest 三坏样本仍抓住（回归）

### 既有验证项缺口登记

既有 selection-order 验证项不追溯补样；触发条件 = 其下次被修改。
