# Execution Contract: business-closed-loop-check

**Change**: `business-closed-loop-check`  
**Status**: done  
**Owner**: `engineering-backend-architect`  
**输入**: proposal / design / AS  
**HITL**: 用户授权一路落地

## 0. 切片说明

- 规则集变更；**W0 N/A + 理由**（无目标仓跨 seam 运行时骨架）。
- **闭环门闩 N/A + 理由**：本 change 交付的是检测手段本身，不以业务仓主路径为验收对象；形状用 `verify.py closed-loop` 种红自证。
- 测试一体化 / 联调 / 发布：**N/A**。

## 1. T01 — 模板与规程

- **Status**: done  
- **落地**: `templates/acceptance-samples.md`, `templates/execution-contract.md`, `WORKFLOW.md`, `AGENTS.md`, `docs/glossary.md`  
- **AS refs**: BCL-R1-1

## 2. T02 — 技能与专家

- **Status**: done  
- **落地**: `.opencode/skills/business-closed-loop-check/`, `.opencode/agents/testing-integration.md`  
- **AS refs**: BCL-R2-1

## 3. T03 — verify + 计数

- **Status**: done  
- **落地**: `scripts/verify.py`, `scripts/invariants.json`, baselines  
- **AS refs**: BCL-R3-1  
- **Acceptance**: `verify.py closed-loop` / `skill-count` / `commands` PASS；种红证据

## 4. T04 — 副本同步

- **Status**: done（归档前）  
- **AS refs**: BCL-R4-1  
- **DoD**: 运行时副本已同步，且派生标记 revision 已更新

## 8. 集成与验收

- [x] 闭环门闩 N/A + 理由（见 §0）
- [x] `verify.py closed-loop` 模板/技能绿
- [x] Non-Goals 未误做
