# 执行契约：requirement-ambiguity-mapping-sync-fix

**Change**: `requirement-ambiguity-mapping-sync-fix`
**attempt**: 1

## Tickets（串行）

### T01 — 共享规约与 INDEX

- **Title**: INDEX + status + VM + DoD
- **What it delivers**: 共享规约对齐；INDEX 登记
- **执行者**: engineering-technical-writer
- **Blocked by**: —
- **Status**: done
- **attempt**: 1
- **implementation notes**: 不改归档目录
- **Acceptance criteria**:
  - [x] INDEX #19 存在
  - [x] status=synced；AM-R1/R2/R4=advisory；DoD 全勾
- **落地文件集**:
  - `openspec/specs/INDEX.md`
  - `openspec/specs/requirement-ambiguity-mapping/spec.md`

### T02 — selftest 三坏样本

- **Title**: ≥2 类 / P0 / 坏例子
- **What it delivers**: verify.py selftest 增补
- **执行者**: engineering-backend-architect
- **Blocked by**: T01
- **Status**: done
- **attempt**: 1
- **implementation notes**: —
- **Acceptance criteria**:
  - [x] 三坏样本抓住
- **落地文件集**:
  - `scripts/verify.py`

### T03 — QC 与证据

- **Title**: QC 模板形状 + 命令证据
- **What it delivers**: qc-report；evidence 含命令
- **执行者**: project-manager-senior
- **Blocked by**: T02
- **Status**: done
- **attempt**: 1
- **implementation notes**: isolation=degraded
- **Acceptance criteria**:
  - [x] Mechanical checks 表存在
  - [x] 语义对抗三节存在
- **落地文件集**:
  - `openspec/changes/requirement-ambiguity-mapping-sync-fix/qc-report.md`
  - `openspec/changes/requirement-ambiguity-mapping-sync-fix/evidence/**`

### T04 — verify 收口

- **Title**: all/strict/selftest/commands + copies
- **What it delivers**: 全绿；invariants 双路径
- **执行者**: engineering-backend-architect
- **Blocked by**: T03
- **Status**: done
- **attempt**: 1
- **implementation notes**: —
- **Acceptance criteria**:
  - [x] all 与 --strict PASS
- **落地文件集**:
  - `scripts/invariants.json`
  - `openspec/changes/requirement-ambiguity-mapping-sync-fix/evidence/**`

## W0 — Walking Skeleton

- **DoD 层**: L3
W0 N/A — 文档/量具收口。

## 闭环门闩

闭环 N/A — 无跨 seam 业务主路径。
