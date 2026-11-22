# Execution Contract: command-style-dynamic-dispatch

**Change**: `command-style-dynamic-dispatch`  
**Status**: designed  
**Owner**: —  
**输入**: proposal.md、design.md、规约、acceptance-samples.md  
**范围权威**: Phase 0 共同理解（APPROVED）  
**Blocked by（change 级）**: G2 pass + verified  
**联调回修上限（本 change）**: N/A — 无业务联调；规则集自测失败走自愈环，上限 3  
**发布校验**: 本 change **声明需要**同步运行时派生副本 → 适用 T05（未授权则降级 advisory + 遗留风险）  
**角色锁**：Phase 3 禁止静默改规约；改 spec 先作废 G2

## 0. 切片说明

- 串行；规则集文档 / 配置 / 校验器变更。  
- W0 跨配置清单、校验器、命令表 → **L3**。  
- 无业务 OpenAPI/DDL（design 已 N/A）。  
- 工作区未提交草稿可复用，须与本契约验收对齐，禁止平行第二套正文。  
- 测试一体化票：本 change 无业务 L2/L3 → **整节 N/A**（理由：纯规则集）。  
- 联调回修节：**N/A**（同上）。

## 1. W0 — 派发形状核对骨架

- **Title**: dispatch 子命令 + 命令表登记 + fixture PASS/FAIL  
- **What it delivers**: 证明 S-VerifyDispatch / S-DispatchTable 最薄路径（CSD-R8-1, CSD-R8-2）  
- **Blocked by**: G2 pass  
- **Status**: ready-for-agent  
- **执行者**: engineering-backend-architect  
- **attempt**: 0  
- **DoD 层**: L3  
- **AS refs**: CSD-R8-1, CSD-R8-2  
- **落地文件集**:
  - `scripts/verify.py`
  - `WORKFLOW.md`（命令表行，若尚未对齐）
  - `openspec/changes/command-style-dynamic-dispatch/evidence/`（W0 输出）
- **Acceptance criteria**:
  - [ ] `verify dispatch` 对好样本 PASS、种红 FAIL 且含 FIX
  - [ ] `verify commands` 派发子命令双向差集为空
  - [ ] 证据（命令+输出）入台账/evidence

## 2. T01 — 词汇表与 ADR/CONTEXT 对齐

- **Title**: 机制术语入词汇表；CONTEXT 摘要不冲突；ADR-0005 索引已挂  
- **What it delivers**: CSD-R10-1；D6  
- **Blocked by**: W0  
- **Status**: ready-for-agent  
- **执行者**: —  
- **attempt**: 0  
- **DoD 层**: L1  
- **AS refs**: CSD-R10-1  
- **落地文件集**:
  - `docs/glossary.md`
  - `CONTEXT.md`
  - `docs/adr/0005-command-style-dispatch-not-graph-runtime.md`
  - `docs/adr/INDEX.md`
- **Acceptance criteria**:
  - [ ] 三术语 + `_Avoid_` 齐备
  - [ ] CONTEXT 与词汇表无冲突定义

## 3. T02 — 规则三件套调和（语义 / 表 / 操作）

- **Title**: AGENTS 语义、config `dispatch_table`、WORKFLOW 操作；旧按需表并入  
- **What it delivers**: CSD-R1-1 … R3-1, R5-1, R6-1, R7-1  
- **Blocked by**: T01  
- **Status**: ready-for-agent  
- **执行者**: —  
- **attempt**: 0  
- **DoD 层**: L1  
- **AS refs**: CSD-R1-1, CSD-R2-1, CSD-R3-1, CSD-R5-1, CSD-R6-1, CSD-R7-1  
- **落地文件集**:
  - `AGENTS.md`
  - `openspec/config.yaml`
  - `WORKFLOW.md`
- **Acceptance criteria**:
  - [ ] 对应 AS 检索绿
  - [ ] 无旧按需第二份正文
  - [ ] 与 W0 命令表声称一致

## 4. T03 — 编排者边界 + 台账模板（可选）

- **Title**: 编排者禁止改下一跳；台账模板 Command 槽（若需）  
- **What it delivers**: CSD-R4-1, CSD-R7-1（模板侧）  
- **Blocked by**: T02  
- **Status**: ready-for-agent  
- **执行者**: —  
- **attempt**: 0  
- **DoD 层**: L1  
- **AS refs**: CSD-R4-1, CSD-R7-1  
- **落地文件集**:
  - `agents/agents-orchestrator.md`
  - `.opencode/agents/agents-orchestrator.md`（若仓库维护镜像）
  - `.superpowers/sdd/progress.md` 或 `templates/superpowers/sdd/progress.md`（若加 Command 表示例）
- **Acceptance criteria**:
  - [ ] 编排者边界含禁止句
  - [ ] 若改模板：示例含三字段

## 5. T04 — 书面场景与可证伪证据整理

- **Title**: 场景齐备 + falsifiability 证据归档  
- **What it delivers**: CSD-R9-1；可证伪 DoD  
- **Blocked by**: T03  
- **Status**: ready-for-agent  
- **执行者**: —  
- **attempt**: 0  
- **DoD 层**: L2  
- **AS refs**: CSD-R9-1, CSD-R8-1  
- **落地文件集**:
  - `openspec/changes/command-style-dynamic-dispatch/acceptance-scenarios.md`
  - `openspec/changes/command-style-dynamic-dispatch/evidence/`
- **Acceptance criteria**:
  - [ ] ≥2 场景覆盖回流与支援命中/未命中
  - [ ] CSD-R8-1 种红证据已归档（可复用 W0 输出）

## 6. T05 — 运行时副本同步（声明触发）

- **Title**: 同步 Cursor + ZCode 派生副本并更新 revision  
- **What it delivers**: CSD-R8-3；DoD 副本条  
- **Blocked by**: T04  
- **Status**: ready-for-agent  
- **执行者**: release-verification（规程）+ 实现者执行同步  
- **attempt**: 0  
- **DoD 层**: L3  
- **AS refs**: CSD-R8-3  
- **落地文件集**:
  - Cursor / ZCode 派生目录（用户授权范围内）
- **Acceptance criteria**:
  - [ ] 用户已显式授权，或已写入降级声明与遗留风险
  - [ ] 授权时：三处探测句绿且 revision 更新
  - [ ] 简短同步纪要入 workpad 或 evidence

## 7. 闭环门闩

- **Title**: 主路径全链路签字  
- **What it delivers**: DoD 合取；Non-Goals 未误完成  
- **Blocked by**: T05  
- **Status**: ready-for-agent  
- **执行者**: —  
- **attempt**: 0  
- **DoD 层**: L3  
- **AS refs**: CSD-R8-1, CSD-R8-2, CSD-R9-1  
- **落地文件集**:
  - `openspec/changes/command-style-dynamic-dispatch/workpad.md`
- **Acceptance criteria**:
  - [ ] DoD 清单勾选
  - [ ] 可证伪证据齐
  - [ ] Non-Goals 未误完成（无图运行时 / 未放宽并行 / 未改主责表）

## 8. 集成与验收

- [ ] W0 L3
- [ ] Pass-state gating
- [ ] Maker ≠ Checker
- [ ] WIP=1
- [ ] 测试一体化：N/A（纯规则集）
- [ ] 联调回修：N/A（纯规则集）
- [ ] 发布校验：T05（副本面）
