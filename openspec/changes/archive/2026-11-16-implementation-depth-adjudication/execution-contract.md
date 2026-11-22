# Execution Contract: implementation-depth-adjudication

**Change**: `implementation-depth-adjudication`  
**Status**: done  
**Owner**: 主 Agent（规则仓变更）  
**输入**: proposal、design、规约、acceptance-samples、constituent-depth、human-brief  
**范围权威**: Phase 0 拆解  
**Blocked by（change 级）**: —  
**HITL**：用户授权一路归档；中间微调自行处理；需同步时再审  
**角色锁**：改 spec 须作废 G2  

## 0. 切片说明

- 串行；规则集变更。  
- **W0 N/A**：无跨 seam 运行时；以 `verify.py constituent-depth` 种红为闭环。  
- **测试一体化 / 联调 / 发布校验**：N/A。

## 跨端契约 / UI / 发版

| 项 | 声明 |
|----|------|
| 跨端契约 | N/A：无 HTTP/MQ/FE·BE |
| UI 脚本 | N/A：无 UI |
| 发布校验 | N/A：未声明发版 |
| W0 L3 | N/A：无跨进程运行时；校验器闭环 |
| 业务闭环 | N/A：无跨 seam hop |

## Tickets

### T01 — 模板与配置注册

- **Title**: 注册构成深度产物与 G2 paths  
- **Status**: done  
- **DoD 层**: L1  
- **落地文件集**:
  - `templates/constituent-depth.md`
  - `openspec/config.yaml`
  - `templates/design.md`
- **AS refs**: G-IDA-R1-1  
- **Acceptance criteria**:
  - [x] 配置可解析到 constituent-depth 路径
  - [x] G2 paths 含该文件

### T02 — 规则文档与规约接线

- **Title**: AGENTS/WORKFLOW/gate-quality/共享规约  
- **Blocked by**: T01  
- **Status**: done  
- **DoD 层**: L1  
- **落地文件集**:
  - `AGENTS.md`
  - `WORKFLOW.md`
  - `docs/glossary.md`
  - `CONTEXT.md`
  - `openspec/specs/implementation-depth/spec.md`
  - `openspec/specs/gate-quality/spec.md`
- **AS refs**: G-IDA-R5-1, G-V2-R10-1  
- **Acceptance criteria**:
  - [x] Phase 2/3 fatal 关键词可检索
  - [x] 共享规约已同步

### T03 — 校验器 constituent-depth

- **Title**: 实现 verify 子命令  
- **Blocked by**: T01  
- **Status**: done  
- **DoD 层**: L2  
- **落地文件集**:
  - `scripts/verify.py`
- **AS refs**: G-IDA-R1-1, B-IDA-R1-1, G-IDA-R4-1, B-IDA-R4-1, G-IDA-R6-1  
- **Acceptance criteria**:
  - [x] `python3 scripts/verify.py constituent-depth` PASS
  - [x] `python3 scripts/verify.py commands` PASS
  - [x] 种红 TODO 证据 FAIL → 恢复 PASS（见 evidence）

### T04 — 专家边界句

- **Title**: 架构师/对抗者边界补句  
- **Blocked by**: T02  
- **Status**: done  
- **DoD 层**: L1  
- **落地文件集**:
  - `.opencode/agents/engineering-software-architect.md`
  - `.opencode/agents/testing-acceptance-adversary.md`
  - `agents/engineering-software-architect.md`
  - `agents/testing-acceptance-adversary.md`
- **AS refs**: G-IDA-R5-1  
- **Acceptance criteria**:
  - [x] 边界段含构成深度义务句

### T05 — 自证证据与收尾

- **Title**: 可证伪证据 + revision/副本  
- **Blocked by**: T03  
- **Status**: done  
- **DoD 层**: L2  
- **落地文件集**:
  - `openspec/changes/implementation-depth-adjudication/evidence/falsifiability-constituent-depth.md`
  - `runtime-skills/sdd/SKILL.md`
- **AS refs**: G-IDA-R4-1, IDA-R9-1  
- **Acceptance criteria**:
  - [x] evidence 含命令+输出
  - [x] 运行时副本派生标记 revision 已更新（或显式降级）

## 闭环门闩

- **Title**: 防「无构成深度表仍宣称齐套」  
- **Status**: done  
- **DoD 层**: L2  
- **Acceptance criteria**:
  - [x] 有 design 无表 → FAIL（缺文件）
  - [x] deep 证据 TODO → FAIL（种红证据）
  - [x] Non-Goals 未引入 AST/新专家/人设库门禁

## 测试一体化 / 联调 / 发布

**N/A + 理由**：规则集与校验器变更，无业务联调与发版声明。
