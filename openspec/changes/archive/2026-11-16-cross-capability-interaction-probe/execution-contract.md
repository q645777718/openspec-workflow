# Execution Contract: cross-capability-interaction-probe

**Change**: `cross-capability-interaction-probe`  
**Status**: done  
**Owner**: `engineering-backend-architect`（规则集/校验器；文档与 PM 边界协同）  
**输入**: proposal.md、design.md、规约、acceptance-samples.md  
**范围权威**: Phase 0 拆解  
**Blocked by（change 级）**: —  
**HITL**：用户授权一路归档  
**角色锁**：改 spec 须作废 G2（本轮已直接改共享规约并记入 sync）

## 0. 切片说明

- 串行；规则集变更。  
- **W0 N/A + 理由**：无跨 seam 运行时骨架；以 delivery-chain 种红为闭环。  
- **测试一体化 / 联调 / 发布校验**：N/A（无 FE·BE 联调、不声明发版）。

## 1. T01 — 模板与规程

- **Title**: 拆解模板 + WORKFLOW/AGENTS + glossary  
- **Status**: done  
- **DoD 层**: L1  
- **落地文件集**: `templates/requirements-decomposition.md`, `WORKFLOW.md`, `AGENTS.md`, `docs/glossary.md`  
- **AS refs**: IX-R1-1, IX-R1-2  
- **Acceptance criteria**:
  - [x] 模板含跨能力交互节与无联动声明
  - [x] Phase 0 ⑤′ 与 G0 出口成文

## 2. T02 — 技能与专家边界

- **Title**: cross-capability-probe + product-manager  
- **Blocked by**: T01  
- **Status**: done  
- **DoD 层**: L1  
- **落地文件集**: `.opencode/skills/cross-capability-probe/SKILL.md`, `.opencode/agents/product-manager.md`  
- **AS refs**: IX-R2-1  
- **Acceptance criteria**:
  - [x] 技能目录存在；清单计数 31；边界要求探针

## 3. T03 — 机械核对

- **Title**: delivery-chain 形状 + allowlist + 基线  
- **Blocked by**: T02  
- **Status**: done  
- **DoD 层**: L2  
- **落地文件集**: `scripts/verify.py`, `scripts/invariants.json`, `scripts/baselines/skills.sha256`  
- **AS refs**: IX-R3-1, IX-R3-2  
- **Acceptance criteria**:
  - [x] `verify.py delivery-chain` PASS
  - [x] `verify.py skill-count` PASS
  - [x] 种红空表 FAIL → 回滚 PASS

## 4. T04 — 规约同步与运行时副本

- **Title**: 共享规约 + revision 同步  
- **Blocked by**: T03  
- **Status**: done  
- **DoD 层**: L1  
- **落地文件集**: `openspec/specs/agent-delivery-chain/spec.md`, `openspec/specs/doc-config-governance/spec.md`, 运行时副本  
- **AS refs**: IX-R4-1  
- **Acceptance criteria**:
  - [x] 运行时副本已同步，且派生标记 revision 已更新（`f8712fc8c033`）
  - [x] `verify.py revision` PASS

## 5. 闭环门闩

- **Title**: 防「审核‖推送」孤岛复发  
- **Status**: done  
- **DoD 层**: L2  
- **Acceptance criteria**:
  - [x] 活动拆解含 IX1/IX2
  - [x] evidence 种红记录存在
  - [x] Non-Goals 未误做 Event Storm 整包

## 6. 测试一体化 / 联调 / 发布

**N/A + 理由**：规则集文档与校验器变更，无业务 L2/L3 联调与发版声明。
