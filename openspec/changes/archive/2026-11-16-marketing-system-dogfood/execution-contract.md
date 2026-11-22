# Execution Contract: marketing-system-dogfood

**Change**: `marketing-system-dogfood`  
**Status**: done  
**Owner**: 主 Agent  
**HITL**: 用户授权一路归档  
**范围权威**: Phase 0 拆解  

## 0. 切片说明

- 文档+校验器狗粮；**无**业务服务代码。  
- W0 / 测试一体化 / 联调 / 发布校验：**N/A**。

## 跨端契约 / UI / 发版

| 项 | 声明 |
|----|------|
| 跨端契约 | N/A：无 HTTP/MQ |
| UI | N/A |
| 发布校验 | N/A |
| W0 L3 | N/A |
| 业务闭环 | N/A |

## Tickets

### T01 — 规约与深度表

- **Status**: done  
- **DoD 层**: L1  
- **落地文件集**:
  - `openspec/changes/marketing-system-dogfood/specs/marketing-campaign-sketch/spec.md`
  - `openspec/changes/marketing-system-dogfood/constituent-depth.md`
  - `openspec/changes/marketing-system-dogfood/design.md`
  - `openspec/changes/marketing-system-dogfood/human-brief.md`
  - `openspec/changes/marketing-system-dogfood/proposal.md`
- **AS refs**: G-MCS-R1-1, MCS-R5-1  
- **Acceptance criteria**:
  - [x] 规约含 R1–R5 与 VM
  - [x] 构成深度表含 Q3 取值

### T02 — 样本与对抗

- **Blocked by**: T01  
- **Status**: done  
- **DoD 层**: L1  
- **落地文件集**:
  - `openspec/changes/marketing-system-dogfood/acceptance-samples.md`
  - `openspec/changes/marketing-system-dogfood/equivalence-inventory.md`
  - `openspec/changes/marketing-system-dogfood/acceptance-attack-list.md`
- **AS refs**: G-MCS-R4-1, B-MCS-R4-1  
- **Acceptance criteria**:
  - [x] G/B 成对
  - [x] 攻击项已关闭

### T03 — verify 种红

- **Blocked by**: T01  
- **Status**: done  
- **DoD 层**: L2  
- **落地文件集**:
  - `openspec/changes/marketing-system-dogfood/evidence/falsifiability-constituent-depth.md`
- **AS refs**: G-MCS-R5-1, B-MCS-R5-1  
- **Acceptance criteria**:
  - [x] constituent-depth PASS
  - [x] 种红 TODO→FAIL→恢复 PASS（命令+输出）

### T04 — 归档不同步

- **Blocked by**: T03  
- **Status**: done  
- **DoD 层**: L1  
- **落地文件集**:
  - `openspec/changes/marketing-system-dogfood/tasks.md`
- **AS refs**: MCS-R5-1  
- **Acceptance criteria**:
  - [x] 归档目录存在（Phase 5 移动后核对）
  - [x] 共享规约目录无 marketing-campaign-sketch
  - [x] 根 CONTEXT 无新增营销术语

## 闭环门闩

- [x] TODO FAIL / 合格 PASS 已取证（见 evidence）  
- [x] 未同步共享规约  

