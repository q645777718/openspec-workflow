---
capability: business-landing-depth
change: constituent-depth-exploration-loop
status: synced
---

# 规约：business-landing-depth（业务落地主路径）

> 无路径与代码片段。与 `implementation-depth`（构成深度表）**正交**：**禁止**互相冒充。

## Requirements

### R1 业务落地映射强制或合法主路径 N/A

活动 change 在方案质检前**必须**具备业务落地映射表（业务结果 → 方案机制 → 验证项或样本标识），或合法主路径 N/A（理由 + 触发条件；适用范围仅：纯文档/措辞/词汇表同步，或仅改门禁接线且不引入新可执行行为/产物语义）。设计说明**必须**含机制如何支撑映射的说明。

### R2 选型候选

设计说明**必须**给出至少两个候选方案（含驱动因素与改选触发），或合法 N/A 声明。

### R3 条件架构探深

当设计触及跨模块边界、跨进程、新基础设施或难回退决策时，**必须**按既有模块加深或两遍设计纪律留下可核痕迹，或给出 N/A 与理由。**禁止**另造第三套加深方法论。

### R4 正交构成深度

**禁止**以构成深度表通过作为本 capability 满足的证据。两套门禁分立。

### R5 可复跑校验

规则集**必须**提供可复跑校验入口核对本 capability 的形状要求；该入口**必须**列入执行文档命令表，并由方案质检作为 fatal 调用。

### R6 规则变更副本

若改动规则层，Definition of Done **必须**含运行时副本同步与 revision 更新条（未授权则降级 advisory 并登记遗留风险）。

## Acceptance Criteria

- **AC1**：映射或主路径 N/A 可机核。  
- **AC2**：两候选或 N/A 可机核。  
- **AC3**：条件探深痕迹或 N/A 可机核。  
- **AC4**：文档含禁止冒充。  
- **AC5**：校验子命令与命令表双向覆盖。  

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|----------|--------|----------|----------|-----------------|------|
| BLD-R1-1 | 映射或 N/A | 校验器 | PASS | Phase 2 | fatal |
| BLD-R2-1 | 两候选或 N/A | 校验器 | PASS | Phase 2 | fatal |
| BLD-R3-1 | 条件探深 | 校验器 | PASS | Phase 2 | fatal |
| BLD-R4-1 | 禁止冒充成文 | 文档核对 | 关键词存在 | Phase 2 | fatal |
| BLD-R5-1 | 子命令与命令表 | commands | 差集空 | Phase 2 | fatal |
| BLD-R6-1 | 副本 DoD | 文档 | 含同步条 | Phase 2 | fatal |

## Definition of Done

- [ ] 全部 fatal 通过  
- [ ] `business-landing` 校验 PASS  
- [ ] 运行时副本已同步，且其派生标记的 revision 已更新  
- [ ] 种红证据存在  

## 双向样本

- **G-BLD-R1-1**：映射表行齐且 VM 非空 → 通过  
- **B-BLD-R1-1**：有 design 无映射节 → 不通过  
- **G-BLD-R2-1**：候选两行 → 通过  
- **B-BLD-R2-1**：仅一行候选且无 N/A → 不通过  
- **G-BLD-R4-1**：文案含禁止冒充 → 通过  
- **B-BLD-R4-1**：仅 constituent-depth PASS 宣称落地完成 → 不符合  
- **G-BLD-R5-1**：命令表含 business-landing → 通过  
- **B-BLD-R5-1**：有子命令无命令表行 → 不通过  
