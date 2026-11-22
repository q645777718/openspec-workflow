# Execution Contract: sdd-spec-acceleration

**Change**: `sdd-spec-acceleration`
**Status**: designed
**Owner**: —
**输入**: proposal.md、design.md、规约、acceptance-samples.md
**范围权威**: Phase 0（全量 3 + P）
**Blocked by（change 级）**: G2 pass + verified（QC attempt≥5）
**Status note**: 模板/规程已落地；QC4 return 后微调 Blocking + 并入 e2e 宽度规程

## 0. 切片说明

- 串行；文档/规程变更；W0 = 三处副本可见关键句。
- W0 N/A？否 — 跨权威源与派生副本，属跨环境同步 seam → W0 L3。

## 1. W0 — 三处副本探测路径

- **Title**: 填写顺序句同步探测
- **What it delivers**: 权威源 design§0 存在且可被 Cursor/ZCode 同步看见
- **Blocked by**: —
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L3
- **AS refs**: SA-R9-1, SA-R1-1
- **落地文件集**:
  - `templates/design.md`
  - sync targets under `~/.cursor/openspec-workflow` / `~/.zcode/...`
- **Acceptance criteria**:
  - [ ] AS W0 verify 三处绿
  - [ ] 证据入 workpad

## 2. T01 — 模板增强

- **Title**: design / AS / contract / qc-report / proposal 模板
- **What it delivers**: R1,R4,R5,R7 及 S1–S3、T1–T7、N2/N3/N5/N6/N9/N10 落模板
- **Blocked by**: W0（可与 W0 同会话串行：先写权威源再同步）
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L1
- **AS refs**: SA-R1-1, SA-R4-1, SA-R7-1
- **落地文件集**:
  - `templates/design.md`
  - `templates/acceptance-samples.md`
  - `templates/execution-contract.md`
  - `templates/qc-report.md`
  - `templates/proposal.md`
- **Acceptance criteria**:
  - [ ] SA-R1-1 / SA-R4-1 / SA-R7-1 verify 绿

## 3. T02 — 规程与词汇表

- **Title**: AGENTS / WORKFLOW / glossary
- **What it delivers**: R2,R3,R6,R8,N1,N4,N8,N11–N16,S4
- **Blocked by**: T01
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L1
- **AS refs**: SA-R8-1
- **落地文件集**:
  - `AGENTS.md`
  - `WORKFLOW.md`
  - `docs/glossary.md`
- **Acceptance criteria**:
  - [ ] SA-R8-1 verify 绿

## 4. T03 — 同步派生副本

- **Title**: 同步 Cursor + ZCode
- **What it delivers**: R9；更新 CURSOR.md / openspec-sdd 派生标记
- **Blocked by**: T02
- **Status**: ready-for-agent
- **执行者**: —
- **attempt**: 0
- **DoD 层**: L3
- **AS refs**: SA-R9-1
- **落地文件集**:
  - Cursor openspec-workflow 派生目录
  - Cursor SDD skill
  - ZCode openspec-workflow 派生目录
  - ZCode openspec-sdd skill
- **Acceptance criteria**:
  - [ ] SA-R9-1 三处绿
  - [ ] 派生 revision / 增量说明已写

## 5. 闭环门闩

- **Title**: 主路径全链路签字
- **Blocked by**: T03
- **DoD 层**: L3
- **AS refs**: SA-R9-1
- **Acceptance criteria**:
  - [ ] 闭环 verify 绿
  - [ ] 可证伪证据
  - [ ] Non-Goals 未误完成

## 6. 集成与验收

- [ ] W0 L3
- [ ] Pass-state
- [ ] Maker ≠ Checker（G2/G3 verified 由用户/独立角色）
- [ ] WIP=1
