# Design: human-readable-spec-layer

**Change**: `human-readable-spec-layer`  
**范围权威**: `proposal.md` + Phase 0  
**前置假设**: 无

## 0′. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 架构一句话 | 模板定义形状 → 作者填 brief → verify 形状核对 → G2 fatal |
| 关键 seam | 人读层 ↔ 规约权威；人读层 ↔ G2 质检 |
| 难回退决策 | 形状 fatal / 文笔不 fatal |
| 人读 brief | 已与本设计同轮产出 |

## 0. 填写顺序

| 步 | 填充章节 | 人工确认焦点 | 状态 |
|----|----------|--------------|------|
| S1 | §1 Overview + Non-Goals | 范围 | human-ok（用户授权一路归档） |
| S2 | §4 Seams | 边界 | human-ok |
| S3 | §2 QAS + §3 候选 + §5 | 难回退 | human-ok |
| S4 | §6 失败 + §10 W0 + §12 | 闭环 | human-ok |
| S5 | AS + contract | 可测 | human-ok |

## 1. Architecture Overview

```text
[Phase1 作者] → [human-brief + 扫读节模板]
       ↓
[verify.py human-brief] → [G2 fatal 形状]
       ↓
[人类扫读] ← 权威仍在 specs/tasks（链接，不复制行为）
```

无运行时业务服务；变更面 = 规则集派生安装。

## 2. Architecture Drivers / Quality Attribute Scenarios

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|---------------|
| QAS-1 | 活动 change 有 design 但缺 brief | G2 形状 FAIL | verify 退出码 1 | human-brief 子命令 | `python3 scripts/verify.py human-brief` |
| QAS-2 | brief 五节齐全非空 | PASS | 退出码 0 | 同左 | 同左 |
| QAS-3 | 模板缺扫读节 | FAIL | 退出码 1 | 模板存在性核对 | 同左 |

## 3. 候选方案与取舍

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 | 改选触发 |
|------|----------|------|------|--------|------|----------|
| 模板+verify | 可复算 | 无新技能 | 实现校验器 | 高 | 采纳 | — |
| 新斜杠技能 | 可发现性 | 入口清晰 | 技能数+1 | 高 | 否决 | 用户改口要斜杠 |
| HTML 渲染 | 观感 | 好看 | 双源 | 中 | 否决 | 对外演示硬需求 |

## 4. Seams

| Seam | 两侧 | 契约 |
|------|------|------|
| S-brief | 人读摘要 ↔ 规约集 | brief 不得新增行为；冲突以规约为准 |
| S-gate | verify ↔ G2 | 形状 FAIL ⇒ 不得 pass |

## 5. 决策 / ADR

无新 ADR（可逆、规则集内局部）。难回退点已在 proposal 候选表。

## 6. 失败模式

| 失败 | 检测 | 处置 |
|------|------|------|
| 缺 brief | verify | return Phase 1 |
| 空占位节 | verify | return Phase 1 |
| 用 brief 偷换 spec | 审查 / QC 语义 | return；纪律已写边界 |

## 7. API / Contract

N/A + 理由：无跨端 HTTP/MQ；产物为 Markdown 与校验器子命令。

## 8–9. 数据模型 / 安全

N/A + 理由：无持久化业务模型；无新增攻击面。

## 10. Walking Skeleton (W0)

N/A + 理由：无跨 seam 运行时骨架；以 `verify.py human-brief` 种红/种绿为闭环。

## 11. 结构影响面证据

N/A + 理由：未命中三触发（无业务 seam / 无新基础设施 / 非架构体检加深）。

## 12. 落地顺序

1. 模板与 WORKFLOW/AGENTS/glossary/config（已部分落地）  
2. `verify.py human-brief` + 命令表  
3. 本 change 规约 delta + 共享规约同步  
4. 运行时副本 revision  

## 13. 测试策略要点

见 acceptance-samples：G/B 成对覆盖缺文件、空节、模板缺扫读节。

## 14. 逻辑流

作者同轮写 design+brief → QC 跑 human-brief → 形状过才可 G2 pass → 归档保留 brief。
