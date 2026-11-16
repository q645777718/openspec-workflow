# Execution Contract: human-readable-spec-layer

**Change**: `human-readable-spec-layer`  
**Status**: done  
**Owner**: `engineering-backend-architect`（规则集 / 校验器）  
**输入**: proposal、design、规约、acceptance-samples、human-brief  
**范围权威**: Phase 0 拆解  
**Blocked by（change 级）**: —  
**HITL**：用户授权一路归档；中间微调自行处理  
**角色锁**：改 spec 须作废 G2  

## 0. 切片说明

- 串行；规则集变更。  
- **W0 N/A**：无跨 seam 运行时；以 human-brief 种红为闭环。  
- **测试一体化 / 联调 / 发布校验**：N/A。

## 1. T01 — 模板与规程

- **Title**: human-brief 模板 + 三类扫读节 + WORKFLOW/AGENTS/glossary/config/专家边界  
- **Status**: done  
- **DoD 层**: L1  
- **落地文件集**: `templates/human-brief.md`, `templates/proposal.md`, `templates/design.md`, `templates/tasks.md`, `WORKFLOW.md`, `AGENTS.md`, `docs/glossary.md`, `openspec/config.yaml`, `.opencode/agents/engineering-software-architect.md`  
- **AS refs**: G-HB-R2-1  
- **Acceptance criteria**:
  - [x] 五节模板存在
  - [x] proposal/design/tasks 含扫读摘要
  - [x] G2 被审产物集含人读摘要

## 2. T02 — 校验器

- **Title**: verify.py human-brief + 命令表接线  
- **Blocked by**: T01  
- **Status**: done  
- **DoD 层**: L2  
- **落地文件集**: `scripts/verify.py`  
- **AS refs**: G-HB-R1-1, B-HB-R1-1, G-HB-R2-1, B-HB-R2-1  
- **Acceptance criteria**:
  - [x] `verify.py human-brief` PASS（本 change 有 design+brief）
  - [x] `verify.py commands` PASS
  - [x] 种红空节 FAIL → 恢复 PASS（证据文件）

## 3. T03 — 规约同步与运行时

- **Title**: 共享规约 human-readable-layer + revision 同步  
- **Blocked by**: T02  
- **Status**: done  
- **DoD 层**: L1  
- **落地文件集**: `openspec/specs/human-readable-layer/spec.md` 及运行时副本  
- **AS refs**: HB-R4-1  
- **Acceptance criteria**:
  - [x] 共享规约已同步
  - [x] **运行时副本已同步，且其派生标记的 `revision` 已更新**
  - [x] `verify.py revision` PASS

## 4. 闭环门闩

- **Title**: 防「无人读层仍宣称齐套」  
- **Status**: done  
- **DoD 层**: L2  
- **Acceptance criteria**:
  - [x] 有 design 无 brief → FAIL（种红证据）
  - [x] Non-Goals 未引入 HTML/新技能

## 5. 测试一体化 / 联调 / 发布

**N/A + 理由**：规则集与校验器变更，无业务联调与发版声明。
