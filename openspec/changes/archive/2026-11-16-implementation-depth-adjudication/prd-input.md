# PRD 输入（需求源模式 B · 本会话归档）

**Change**: `implementation-depth-adjudication`  
**来源**: 用户反馈 openspec-workflow 实现侧「准确度不足」——以 `ai-timeseries-platform` 多 agent 为例：能力接线（Kafka/Drools/RAG）可过门，但身份/立场等构成层从未进入规约，门禁无法失败。用户纠正：根因不是「缺人设 prompt skill」，而是**工作流未评估「这块要不要深入实现」**。

## 问题陈述

流水线精于校验「已声明是否合规」，对「该深做却未声明」基本是盲的。现有深度相关能力管别的轴：

- `DEEPENING` / design-it-twice → 模块接口深度
- `acceptance-coverage-completeness` → 验收样本完备
- `scope-closure` → 源材料 ↔ 范围
- W0 L3 → 跨 seam 骨架

缺少：**能力构成层 × 深浅裁决**（`deep | shallow | N/A+触发`），以及标 `deep` 后的可证伪与空心完成检测。

## 目标（Phase 0 已拍板 · 见 requirements-decomposition）

进实现前强制构成深度表；G2 核对表与 `deep`↔VM/DoD；G3 对 `deep` 层做空心形状核对。不换底座、不新增阶段、不引入 Spec Kit 运行时。

## 参考外源（方案灵感，非权威）

- 实现前：spec depth 选择、spec-critique、DEEPENING 词汇
- 实现后：verify-tasks 空心层、quoin gap-analysis stub 检测
