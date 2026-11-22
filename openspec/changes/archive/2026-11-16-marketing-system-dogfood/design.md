# Design: marketing-system-dogfood

**Change**: `marketing-system-dogfood`  
**范围权威**: `proposal.md` + Phase 0  
**前置假设**: 无

## 0′. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 架构一句话 | 假装领域规约 → 验收样本 → 构成深度表 → verify 形状 |
| 关键 seam | 活动生命周期 ↔ 抽象渠道；活动状态 ↔ 效果摘要只读 |
| 难回退决策 | 狗粮不入共享规约 / 不入根 CONTEXT |
| 人读 brief | 已同轮：`human-brief.md` |
| 构成深度 | 权威：`constituent-depth.md` |

## 0. 填写顺序

| 步 | 状态 |
|----|------|
| S1–S5 | human-ok（用户授权一路归档） |

## 1. Architecture Overview

```text
[规约 marketing-campaign-sketch]
        ↓
[验收样本 / 等价类 / 对抗]
        ↓
[constituent-depth.md] → [verify.py constituent-depth]
        ↓
[归档；不同步共享规约]
```

无业务进程、无存储、无消息总线。

## 2. QAS

| QAS | 刺激 | 期望响应 | 度量 | 机制 | fitness check |
|-----|------|----------|------|------|---------------|
| QAS-1 | 有 design 无构成深度表 | FAIL | 退出码 1 | constituent-depth | `python3 scripts/verify.py constituent-depth` |
| QAS-2 | deep 证据为 TODO | FAIL | 退出码 1 | 同左 | 同左 |
| QAS-3 | 合格深度表 | PASS | 退出码 0 | 同左 | 同左 |

## 3. 候选方案

| 候选 | 结论 |
|------|------|
| 文档+verify 狗粮 | **采纳**（Q1=A） |
| 玩具 CLI | 否决 |
| 真营销系统 | 否决 |

## 4. Seams

| Seam | Interface | 删除测试 |
|------|-----------|----------|
| S-campaign | 创建/停用活动 | 无「停用后不可绑定」样本则规约失效 |
| S-channel | 抽象渠道枚举绑定 | 未创建仍可绑定则 IX1 失败 |
| S-depth | 构成深度表形状 | 缺表或 TODO 证据则 verify FAIL |

## 5. 决策

| 决策 | 裁决 | ADR |
|------|------|-----|
| 不同步共享规约 | 采纳 | — |
| 术语不入根 CONTEXT | 采纳 | — |

## 6. 失败模式

| 失败 | 检测 | 处置 |
|------|------|------|
| 缺深度表 | verify | return Phase 1 |
| 空心 deep | verify | return Phase 3 |
| 误同步共享规约 | 归档检查清单 | 禁止合并该 capability |

## 7. API / Contract

N/A + 理由：无跨端 HTTP/MQ；渠道为领域枚举抽象。

## 8–9. 数据模型 / 安全

N/A + 理由：无持久化；无新攻击面。

## 10. W0

N/A + 理由：无跨进程运行时；以 verify 种红为闭环。

## 11. 结构影响面

N/A + 理由：不命中三触发；无代码图改动。

## 12. 落地顺序

1. 规约与样本与深度表  
2. contract/tasks  
3. verify 种红证据  
4. QC / Review / 归档（不同步营销 capability）

## 13. DEEPENING

N/A：无模块加深；见构成深度表 L7。

## 14. 逻辑流

创建活动 →（IX1）绑定渠道 → 查看摘要；停用 →（IX2）只读摘要、拒再绑定。
