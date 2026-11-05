# Execution Contract: codegraph-architect-impact

**Change**: `codegraph-architect-impact`  
**Status**: designed  
**Owner**: `engineering-backend-architect`（规则集/脚本主责；文档票可与 technical-writer 支援）  
**输入**: proposal.md、design.md、规约、acceptance-samples.md  
**范围权威**: Phase 0 对齐记录  
**Blocked by（change 级）**: —  
**HITL 载荷**：`APPROVED` | `REVISE` | `ACCEPT_WITH_RISKS` | `BLOCKED`  
**角色锁**：Phase 3 禁止静默改规约；改 spec 先作废 G2。

## 0. 切片说明

- 串行推进；本流水线不允许并行派发。
- 本 change 为规则集 + 工具链契约；W0 验证工具链最薄路径（L3）。
- 联调/发布校验：**N/A**（无 FE·BE 运行时联调、不声明发版）。
- 测试一体化票：**N/A + 理由** — 无 L2/L3 业务接口；验证以静态检索 + ensure/explore 命令证据为主。

## 1. W0 — Walking Skeleton

- **Title**: CodeGraph 工具链最薄可跑通
- **What it delivers**: pin + ensure --check +（本仓）init/status + explore 一句，证据入 `evidence/`
- **Blocked by**: —
- **Status**: ready-for-agent
- **执行者**: `engineering-backend-architect`
- **attempt**: 0
- **DoD 层**: L3
- **落地文件集**:
  - `scripts/codegraph.pin`
  - `scripts/ensure-codegraph.sh`
  - `templates/cursor-mcp-codegraph.json`
  - `openspec/changes/codegraph-architect-impact/evidence/w0-toolchain.md`
- **AS refs**: CG-R6-1, CG-R6-2
- **Acceptance criteria**:
  - [ ] ensure --check PASS
  - [ ] status 显示已索引或 init 成功
  - [ ] explore 输出摘录入 evidence
  - [ ] 命令+输出入台账

## 2. T01 — 规则与执行文档

- **Title**: AGENTS 决策 + WORKFLOW 步骤 + Phase2 advisory 句
- **What it delivers**: R1/R2/R8 成文
- **Blocked by**: W0
- **Status**: ready-for-agent
- **执行者**: `engineering-backend-architect`
- **attempt**: 0
- **DoD 层**: L1
- **落地文件集**:
  - `AGENTS.md`
  - `WORKFLOW.md`
- **AS refs**: CG-R1-1, CG-R2-1, CG-R8-1
- **Acceptance criteria**:
  - [ ] CG-R1-1 / CG-R2-1 / CG-R8-1 检索通过

## 3. T02 — 模板与专家边界

- **Title**: design/proposal 证据节 + architect 边界
- **Blocked by**: T01
- **Status**: ready-for-agent
- **执行者**: `engineering-backend-architect`
- **attempt**: 0
- **DoD 层**: L1
- **落地文件集**:
  - `templates/design.md`
  - `templates/proposal.md`
  - `.opencode/agents/engineering-software-architect.md`
  - `agents/engineering-software-architect.md`（若为镜像则同步）
- **AS refs**: CG-R3-1, CG-R4-1
- **Acceptance criteria**:
  - [ ] CG-R3-1 / CG-R4-1 通过

## 4. T03 — 薄技能 + config + 计数

- **Title**: codegraph-impact 技能挂载与技能计数更新
- **Blocked by**: T02
- **Status**: ready-for-agent
- **执行者**: `engineering-backend-architect`
- **attempt**: 0
- **DoD 层**: L1
- **落地文件集**:
  - `.opencode/skills/codegraph-impact/SKILL.md`
  - `openspec/config.yaml`
  - `AGENTS.md`（计数口径）
  - `scripts/invariants.json`
  - `README.md` 或 `CURSOR.md`（若含计数）
- **AS refs**: CG-R5-1
- **Acceptance criteria**:
  - [ ] `verify.py skill-count`（或等价允许清单核对）PASS
  - [ ] config design+independent 含 codegraph-impact

## 5. T04 — 词汇表与场景 + context-manifest

- **Title**: 术语齐备、书面场景、context-manifest Phase1 reads
- **Blocked by**: T03
- **Status**: ready-for-agent
- **执行者**: `engineering-backend-architect`
- **attempt**: 0
- **DoD 层**: L1
- **落地文件集**:
  - `docs/glossary.md`
  - `CONTEXT.md`
  - `openspec/changes/codegraph-architect-impact/acceptance-scenarios.md`
  - `templates/context-manifest.yaml`
- **AS refs**: CG-R7-1, CG-R9-1
- **Acceptance criteria**:
  - [ ] CG-R7-1 / CG-R9-1 通过

## 6. T05 — 可证伪证据 + 副本同步/降级

- **Title**: 种红回滚证据；运行时副本同步或降级声明
- **Blocked by**: T04
- **Status**: ready-for-agent
- **执行者**: `engineering-backend-architect`
- **attempt**: 0
- **DoD 层**: L2
- **落地文件集**:
  - `openspec/changes/codegraph-architect-impact/evidence/falsifiability.md`
  - 运行时副本（授权后）或 workpad 降级声明
- **AS refs**: CG-R10-1, CG-R3-1, CG-R6-1
- **Acceptance criteria**:
  - [ ] 种红→红→回滚证据齐全
  - [ ] 副本 revision 对齐或降级声明入台账/归档风险

## 7. 闭环门闩

- **Title**: 矩阵 fatal 全绿 + DoD
- **Blocked by**: T05
- **Status**: ready-for-agent
- **执行者**: `engineering-backend-architect`
- **attempt**: 0
- **DoD 层**: L3
- **AS refs**: CG-R1-1, CG-R6-2, CG-R9-1, CG-R10-1
- **Acceptance criteria**:
  - [ ] 全部 fatal AS 通过
  - [ ] Non-Goals 未误完成
  - [ ] 证据指针入 workpad

## 8. 测试一体化 / 发布校验

- 测试一体化：**N/A** — 无 L2/L3 业务接口面
- 发布校验：**N/A** — 未声明发版

## 9. Definition of Done（契约级）

- [ ] W0 先于功能票完成
- [ ] 各票 AS refs 满足
- [ ] 运行时副本已同步且 revision 已更新（或降级声明）
- [ ] G3 可复算证据齐全
