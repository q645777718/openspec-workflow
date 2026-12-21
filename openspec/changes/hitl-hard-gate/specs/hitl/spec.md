---
capability: hitl
change: hitl-hard-gate
status: active
---

# 规约：hitl-hard-gate（HITL 硬门禁）

> 本规约只描述规则与行为，不出现文件路径与代码片段。
> 动机：「用户确认」此前只写在文档里，零决策记录的改动照样能推进、能发布。

## Requirements

### R1 未初始化即阻断（fail closed）

- 活动 change 未初始化决策门禁时，该阶段全部必需决策类型视为缺失。
- 有必需决策类型的阶段必须拒绝推进；无必需类型的阶段不得误伤。
- 阻断时须点名缺失类型并给出可复制的补救命令。

### R2 推进入口前置判定

- 阶段推进命令在推进前判定决策门禁。
- 强制推进参数只跳过阶段顺序检查，不得跳过决策门禁。

### R3 发布入口前置判定

- 发布前判定发布相关的人工决策。
- 判定必须在任何发布产物写入之前，被拒时不得留下半成品。

### R4 验收门禁不再 advisory

- 验收检查中，未初始化决策门禁的活动 change 判失败。
- 归档 change 豁免（冻结历史不追溯现行门禁）。

### R5 新 change 默认已配置

- 新建 change 时自动写入决策门禁配置（启用，阶段要求全量生效）。

### R6 防篡改

- 决策记录哈希不符或被篡改时判定为损坏并阻断。
- 阻断输出为单行错误，不暴露调用栈。

## Validation Matrix

| 验证项 ID | 场景/输入 | 期望 | 方法 | 证据落点 | 分级 |
|-----------|-----------|------|------|----------|------|
| V-R1-1 | 未初始化决策门禁的 change 推进 | 拒绝并给补救命令 | 单元 + 入口 | `test_unconfigured_blocks` | fatal |
| V-R1-2 | 无必需类型的阶段（如 S4） | 不阻断 | 单元 | `test_phase_without_requirements_is_not_blocked` | fatal |
| V-R2-1 | 已配置但缺某类决策 | 拒绝并点名类型 | 单元 | `test_advance_blocks_missing` | fatal |
| V-R2-2 | 强制推进参数 | 仍不跳过决策门禁 | 入口 | `test_force_does_not_bypass_decisions` | fatal |
| V-R3-1 | verdict 通过但发布决策未获批 | 拒绝且不留下发布产物 | 入口 | `test_ship_blocks_missing` | fatal |
| V-R3-2 | 发布决策已获批 | 正常发布 | 单元 | `test_ship_passes_when_approved` | fatal |
| V-R4-1 | 未配置的活动 change 跑验收 | 该检查判失败 | 单元 | `test_verify_decision_fatal` | fatal |
| V-R4-2 | 归档 change 跑验收 | 豁免，不判失败 | 单元 | `test_archived_exempt` | fatal |
| V-R5-1 | 新建 change | 自动写决策门禁配置 | 入口 | `test_new_autoinits` | fatal |
| V-R6-1 | 决策记录被改不改哈希 | 阻断并提示篡改 | 单元 | `test_tampered_blocks` | fatal |
| V-R6-2 | 决策全部获批后推进 | 放行 | 单元 + 入口 | `test_advance_passes_when_approved` | fatal |

## Definition of Done

- 上述验证项全部通过，且回归套件整体为绿。
- `verify.py all` 的 `decision` 项不再 advisory。
- 归档 change 不被追溯；既有活动 change 迁移后可恢复绿。
