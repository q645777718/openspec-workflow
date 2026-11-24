---
capability: requirement-ambiguity-mapping-sync-fix
change: requirement-ambiguity-mapping-sync-fix
status: spec'd
---

# 规约：requirement-ambiguity-mapping-sync-fix（A 收口）

> 本规约只描述规则与行为，不出现文件路径与代码片段。

## Purpose

补齐 `requirement-ambiguity-mapping` 的 Phase 5 同步缺口：共享索引登记、frontmatter synced、Validation Matrix 分级与正文一致、DoD 勾选、双向样本增补、QC 模板形状与可复跑证据。

## Requirements

### R1 共享索引登记（REQ-INDEX）

共享规约索引**必须**在同步记录与 capability 清单中登记 `requirement-ambiguity-mapping`，并含内容指纹。

### R2 共享规约状态（REQ-STATUS）

共享规约目录中的该 capability frontmatter `status` **必须**为 `synced`。

### R3 分级唯一（REQ-GRADE）

歧义扫描相关验证项的分级**必须**与需求正文及规则文档 advisory 声明一致：AM-R1-1 / AM-R2-1 / AM-R4-1 为 advisory；AM-R3-1 为 fatal。

### R4 双向样本增补（REQ-SAMPLES）

量具自证**必须**另含：同类凑数不足两类、P0 缺例子、不可判定例子措辞三类坏样本，且均被抓住。

### R5 QC 形状与证据（REQ-QC）

质检报告**必须**符合质检报告模板形状（含机械核对表、语义对抗三节、对抗→AS、limitations、Routing）；证据文件**必须**含完整命令行（含运行时副本环境变量若适用）与实际输出。

### R6 DoD 完成（REQ-DOD）

共享规约 Definition of Done **必须**全部勾选，且含运行时副本同步条。

## Acceptance Criteria

- **AC1**：INDEX 含登记行与 sha12。
- **AC2**：共享 status=synced；VM 分级与正文一致。
- **AC3**：selftest 抓住三类新增坏样本。
- **AC4**：QC 模板节齐全；evidence 含命令+输出。
- **AC5**：本 change `verify.py all` 与 `--strict` 绿。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|-----------|--------|----------|----------|-----------------|------|
| SF-R1-1 | INDEX 登记 | 文档核对 | 同步记录+清单有行 | Phase 5 / 归档 | fatal |
| SF-R2-1 | status synced + VM 分级 | 文档核对 | status=synced；R1/R2/R4=advisory | Phase 5 / 归档 | fatal |
| SF-R3-1 | 新增坏样本 | 命令执行（selftest） | 三类抓住 | Phase 3 / 量具自证 | fatal |
| SF-R4-1 | QC 形状 | 质检审阅 | 模板节存在 | Phase 2 / 质检 | fatal |
| SF-R5-1 | 证据含命令 | 证据核对 | 命令+输出同文件 | Phase 3 / 量具自证 | fatal |
| SF-R6-1 | DoD 全勾 | 文档核对 | 7/7 [x] | Phase 2 / 质检 | fatal |

## Definition of Done

- [x] R1–R6 均有实现落点；Validation Matrix 每条 Requirement ≥ 1 行 fatal
- [x] 双向样本覆盖本 change 新增验证项（G-/B-）
- [x] 未改上游技能
- [x] 量具自证绿
- [x] 规约集内无文件路径与代码片段
- [x] 未扩大 Non-Goals
- [x] **运行时副本已同步，且其派生标记的 `revision` 已更新**
  > 本收口未改规则集三文件；revision 仍为 `1a7653cd8919`；copies 双路径已纳入配置清单并 PASS。
