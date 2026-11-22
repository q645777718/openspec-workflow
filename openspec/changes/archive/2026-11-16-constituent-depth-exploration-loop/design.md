# Design: constituent-depth-exploration-loop

**Change**: `constituent-depth-exploration-loop`  
**范围权威**: proposal + Phase 0（推倒重来）  
**前置假设**: 无

## 0′. 扫读摘要

| 字段 | 内容 |
|------|------|
| 架构一句话 | 拆解映射 → design 支撑/候选/条件加深 → business-landing → G2 |
| 关键 seam | 业务映射 ↔ 验收；业务落地 ↔ 构成深度（正交） |
| 难回退决策 | 合取 fatal；分立 verify 名 |
| 人读 brief | 已同轮 |
| 构成深度 | 见 `constituent-depth.md` |
| 业务落地 | 拆解映射权威；本节「机制如何支撑」 |

## 0. 填写顺序

| 步 | 状态 |
|----|------|
| S1–S5 | human-ok（用户授权一路归档） |

## 1. Architecture Overview

```text
[Phase0 拆解·业务落地映射]
        ↓
[Phase1 design·机制支撑 + 两候选 + 条件 DEEPENING]
        ↓
[verify.py business-landing] → [G2 fatal]
        ⊥
[constituent-depth]（正交，禁止冒充）
```

## 2. QAS

| QAS | 刺激 | 期望响应 | 度量 | 机制 | fitness check |
|-----|------|----------|------|------|---------------|
| QAS-1 | 有 design 无映射表 | FAIL | 退出码 1 | business-landing | `python3 scripts/verify.py business-landing` |
| QAS-2 | 映射行缺 VM | FAIL | 退出码 1 | 同左 | 同左 |
| QAS-3 | 合格映射+两候选 | PASS | 退出码 0 | 同左 | 同左 |

## 3. 候选方案与取舍

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 | 改选触发 |
|------|----------|------|------|--------|------|----------|
| A 映射+分立 verify | 防再混名 | 入口清晰 | 子命令+1 | 高 | **采纳** | — |
| B 塞进 architecture | 少命令 | 与业务映射糊在一起 | 高 | 否决 | 用户改口合并 |
| C 只写纪律无 verify | 快 | 易回滑 | 高 | 否决 | — |

## 3′. 机制如何支撑（业务落地支撑）

| 映射行 ID | 支撑说明 |
|-----------|----------|
| BL1 | 拆解强制映射表 + G2 调 business-landing，缺表/空映射不得 pass |
| BL2 | design 候选章 ≥2 行由同一校验器核 |
| BL3 | 触发词+W0 非 N/A 时核 DEEPENING 痕迹 |
| BL4 | AGENTS/WORKFLOW/glossary 写死正交与禁止冒充 |
| BL5 | 命令表登记 business-landing；commands 双向差集 |

## 4. Seams

| Seam | Interface | 删除测试 |
|------|-----------|----------|
| S-map | 业务结果→VM | 删映射节 → verify FAIL |
| S-orth | 业务落地 vs 构成深度 | 仅 depth PASS 不得宣称落地 |

## 5. 决策

| 决策 | 裁决 | ADR |
|------|------|-----|
| 合取 fatal | 采纳 | — |
| 分立子命令名 | 采纳 | — |

## 6. 失败模式

| 失败 | 检测 | 处置 |
|------|------|------|
| 缺映射 | verify | return Phase 0/1 |
| 冒充 | 文案+审查 | return |

## 7. API / Contract

N/A + 理由：无跨端 HTTP/MQ。

## 8–9. 数据 / 安全

N/A + 理由：无业务持久化。

## 10. W0

N/A + 理由：无跨进程运行时；以 verify 种红为闭环。

## 11. 结构影响面

N/A + 理由：不命中三触发。

## 12. 落地顺序

1. 模板/词汇/AGENTS/WORKFLOW/gate-quality  
2. verify business-landing  
3. 本 change 自证映射+种红  
4. 归档同步共享规约  

## 13. DEEPENING

探深 N/A + 理由：本 change 无跨 seam 运行时模块加深；复用既有 DEEPENING 纪律作**条件触发接线**，不新造方法论。

## 14. 逻辑流

对齐映射 → 设计支撑与候选 → G2 business-landing → 实现。
