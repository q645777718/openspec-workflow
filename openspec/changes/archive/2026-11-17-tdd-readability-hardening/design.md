# Design: tdd-readability-hardening

**Change**: `tdd-readability-hardening`  
**范围权威**: `proposal.md` + Phase 0 需求拆解 + `CONTEXT.md`  
**前置假设**: 无外部密钥；规则集可写；运行时副本同步需用户授权（未授权则 advisory 降级）

> **用户授权**：2026-11-17「一直执行到归档，中间微调直接微调」⇒ S1–S5 **human-ok**。

## 0′. 扫读摘要

| 字段 | 内容 |
|------|------|
| 架构一句话 | Phase 3 → 必读 `tdd-readability` → RGR 收口写台账 → `verify.py refactor-log` → G3 |
| 关键 seam | 规则层覆盖上游 tdd；workpad Refactor 收口表；verify 子命令；companion |
| 难回退决策 | 规则层覆盖 no-refactor（不改技能字节） |
| 人读 brief | `human-brief.md` |
| 构成深度 | `constituent-depth.md` |
| 业务落地 | 拆解 BL1–BL5；§3′ |

## 0. 填写顺序

| 步 | 状态 |
|----|------|
| S1–S5 | **human-ok**（用户全流程授权） |

## 1. Architecture Overview

```text
[上游 tdd 快照 no-refactor 句] --覆盖--> [AGENTS/WORKFLOW RGR]
                                              |
                                              +--> [tdd-readability] 开场必读
                                              |
[ticket done] --> [workpad ### Refactor 收口] --> [verify refactor-log] --> G3
```

结构影响面：**N/A**（规则集/校验器，无目标仓代码 seam）。

## 2. QAS

| QAS | 刺激 | 期望响应 | 度量 | 机制 | fitness |
|-----|------|----------|------|------|--------|
| QAS-1 | 实现票标完成 | 台账有合规收口行 | 行存在且含自述/N/A | Refactor 收口表 | `verify.py refactor-log` |
| QAS-2 | 上游 tdd 仍含 no-refactor | 流水线以 RGR 为准 | 规则层可检索覆盖句 | AGENTS opt-out | 文档检索 + skills 基线仍绿 |
| QAS-3 | 缺 companion 目录 | preflight/形状 FAIL | 技能文件存在 | 必载纪律 | `refactor-log` 存在性核 |
| QAS-4 | 构造参≥8 未记 | advisory 可记；不挡 G3 | 台账可选行 | soft 预算 | 人工/advisory |

## 3. Candidate Options and Trade-offs

| 候选 | 结论 |
|------|------|
| A 改上游 tdd 正文 | 否决：违快照纪律 |
| B 仅 advisory 无 G3 形状 | 否决：根因无硬杠杆 |
| C 规则层覆盖 + companion + verify | **采纳** |
| D pinned 斜杠 | 否决：安装面过大 |

## 3′. 机制如何支撑

| ID | 支撑 |
|----|------|
| BL1 | 覆盖声明 + companion + 收口表 → 每 slice 可核 Refactor |
| BL2 | 技能字节不变 + 显式覆盖 → skills PASS 且指令不打架 |
| BL3 | 正反例 + soft 预算 advisory |
| BL4 | refactor-log + 命令表 + Phase 3 检查项 |
| BL5 | 口径 33=24+5+4 |

## 4. Seams

| Seam | Interface | 删除测试 |
|------|-----------|----------|
| S-Overlay | 规则层覆盖句可检索；上游 tdd 字节不变 | 删覆盖句 → Agent 可回退 no-refactor；改 tdd 字节 → skills FAIL |
| S-RefactorLog | 台账 `### Refactor 收口` 表行形状 | 删节/空自述 → refactor-log FAIL |
| S-Companion | `tdd-readability` 技能存在且可 Read | 删技能 → refactor-log FAIL |
| S-VerifyRL | 子命令∈命令表且接 Phase 3 检查项 | 缺命令表行 → commands FAIL；缺检查项 → 规程缺口 |

## 5. Decision Records

- **ADR**：不新建。难回退点已在提案/拆解；可逆性=改规则层撤回覆盖。
- 子命令名钉死：`refactor-log`。

## 6. Failure Modes

| 失败 | 检测 | 处置 |
|------|------|------|
| 空 `done` 无自述 | verify FAIL | 回流补自述 |
| 假 N/A | advisory / 审查 | Phase 4 可读性轴 |
| companion 未装到 Agent 根 | preflight 提醒 | install 或 Read 仓内路径 |
| 运行时副本未授权 | revision/copies SKIP 或 advisory | 登记死文档风险 |

## 7. API / Contract

**N/A**：无跨端 HTTP/MQ；契约面=台账表形状 + CLI 子命令。

## 8. DDL

**N/A**

## 9. Migration

不回溯。生效后新 Phase 3 必须遵守。

## 10. W0

**N/A**：规则集无跨进程骨架；以 `refactor-log` 种红为闭环证明。

## 11. Test Strategy

见 `acceptance-samples.md`；机械核 `verify.py refactor-log` / `skill-count` / `commands` / `skills`。

## 12. 落地顺序

1. glossary + AGENTS/WORKFLOW 覆盖与规程  
2. companion `tdd-readability`  
3. `verify.py refactor-log` + 命令表 + Phase 3 检查项  
4. allowlist 33 / skill-count / record-skills  
5. 规约 delta 同步；运行时副本（授权时）  
6. QC / Review / 归档  

## 13. 实现说明

- 禁止改 `.opencode/skills/tdd/**`  
- 新增 `.opencode/skills/tdd-readability/**`  
- workpad 固定节 `### Refactor 收口`  
- FE/BE 实现票 done 前写收口行  

## 14. 逻辑流

```text
实现开场 Read tdd + tdd-readability
 → Red → Green → Refactor（必做）
 → 写 Refactor 收口行
 → verify refactor-log
 → 才允许 ticket done / 冲 G3
```
