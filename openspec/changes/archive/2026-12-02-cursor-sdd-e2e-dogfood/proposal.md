# Proposal: cursor-sdd-e2e-dogfood

**Change**: `cursor-sdd-e2e-dogfood`  
**范围权威**: Phase 0 对齐（clarify Q1–Q5）+ 已批准需求基线 `dec-adffe860396ace92`  
**档位**: light

## 0. 扫读摘要

| 字段 | 内容 |
|------|------|
| 问题 | 需在 Cursor 宿主上真实证明 SDD 流水线可跑通，而非只读文档声称兼容 |
| 交付 | 一次 G0→G5 狗粮通跑 + 可复跑证据；≥1 次 Phase3 前 H1 决策 |
| 不做 | 业务功能；主线代码修复；quarantine 补归档；ZCode H3 |
| 人读 brief | `human-brief.md`（与 design 同轮） |

## 1. Problem Statement

Cursor 已被探测为 H1 fallback 宿主，但缺少一次**完整流水线狗粮**把阶段门禁、`flow_gate`、`decision_ctl` H1 回写与归档串起来。仅有兼容探测不足以证明「未批不得推进」与 G 门禁可复跑。

## 2. Proposed Solution

开本 light change，按已钉死决策：

1. 完整走 G0→G5 归档；
2. Phase 3 前强制 ≥1 次 Cursor H1 `decision_ctl respond`；
3. G3「实现切片」= 复跑既有仓内脚本（`flow_gate` / `verify.py` / `decision_ctl` / 相关 unittest），本 change **只产证据与台账**，**不新增可执行代码**、**默认不改主线**；
4. 若 fatal 形状或实现洞挡住 → 按 Q2 停住登记，另开修复 change（本轮记发现，不硬改）。

## 3. Capabilities

| Capability | 说明 |
|------------|------|
| `cursor-sdd-e2e-dogfood` | 定义 Cursor 宿主 SDD e2e 狗粮的验收与证据义务（验证既有流水线，不新增业务能力语义） |

## 4. Impact Analysis

| 面 | 影响 |
|----|------|
| 主线代码 | 无（默认）；洞则另开 change |
| 共享规约 | 本轮不同步新业务 capability 到主 specs（归档时按实际裁决） |
| 运行时 | 复用既有脚本与 Cursor H1 决策路径 |
| 风险 | light；见 `risk-profile.md` |

## 5. Alternative Approaches Considered

| 候选 | 结论 |
|------|------|
| A 完整 G0→G5 狗粮（采纳） | 用户 Q1=A |
| B 只到 G3 | 否决：不足以证明归档与全链 |
| C 只到 G2 | 否决：不覆盖实现/决策门禁 |

## 6. Non-Goals

- 不新增业务产品功能
- 不把 quarantine 三载体补正式归档
- 不做 ZCode H3 弹窗验收
- 不在本 change 内修主线实现洞（发现即停）
- 不新增可执行代码 / change 内 harness（Q3=A）

## 7. 主路径（可观察）

```text
对齐(G0) → 设计/规约 → QC(G2) → [H1 决策] → 复跑证据(G3) → 审查(G4) → 归档(G5)
```
