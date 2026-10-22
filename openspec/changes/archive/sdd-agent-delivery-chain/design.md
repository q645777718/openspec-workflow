# Design: sdd-agent-delivery-chain

**Change**: `sdd-agent-delivery-chain`
**范围权威**: `proposal.md` + Phase 0 共同理解（用户确认选项 1）
**前置假设**: 权威源与 Cursor/ZCode 派生目录可写；无第二编排 runtime

## 0. 填写顺序（AI 填 / 人工逐步确认）

| 步 | 填充章节 | 人工确认焦点 | 状态 |
|----|----------|--------------|------|
| S1 | §1 Overview + proposal Non-Goals | 范围遗漏或越界 | human-ok（Phase0 已确认） |
| S2 | §4 Seams + §7 API/Contract | 契约左移与条件强制是否可驱动 AS | human-ok（Q2/Q4） |
| S3 | §2 QAS + §3 候选 + §5 决策 | 难回退是否够硬 | human-ok（R/Q1/Q8） |
| S4 | §6 失败模式 + §10 W0 + §12 落地 + §14 逻辑流 | 逻辑断层与闭环 | human-ok（用户 2026-10-22） |
| S5 | AS + execution-contract | 可测性与票粒度 | human-ok（用户 2026-10-22） |

## 1. Architecture Overview

本 change 改的是 **规则集交付面**（专家边界、路由、模板、规程、verify），不是业务运行时。

```text
[需求源 A|B|C] → product-manager → 需求拆解文档
        ↓
engineering-software-architect (+ testing-acceptance-author AS)
        → design（条件：接口契约 / DDL）+ specs + contract
        ↓
Phase3: FE 专家 ∥ BE 专家（L1 TDD）
        ↓
testing-integration（L2/L3 生成·执行·报告·缺陷；可增补单测）
        ↓ (L2/L3 失败)
integration-diagnosis → 回流 FE/BE（联调迭代计数）
        ↓ (声明发版时)
release-verification → 发布检查报告 / 冒烟
        ↓
Phase4 code-reviewer（只审，不改为测试执行）
```

状态权威仍为各目标仓 change 的 workpad；本 change 只定义「谁做什么、强制什么产物、如何机械查」。

## 2. Architecture Drivers / Quality Attribute Scenarios

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|---------------|
| QAS-1 职责可发现 | Agent 查专家清单 | 见 16 专家含三新角色与扩写职责 | 清单与边界段存在 | AGENTS 路由 + agents 文件 | verify experts + 检索新 slug |
| QAS-2 产物可门禁 | 开 G2/G3 | 拆解/契约条件/联调槽可机械查 | 检查 PASS | verify 新子命令或扩展 | `python3 scripts/verify.py …` 相关项 PASS |
| QAS-3 副本一致 | 规则变更落地后 | Cursor/ZCode 含关键句与新 revision | 三处命中 | 单向同步 + 派生标记 | 三处检索交付链关键句 |

## 3. Candidate Options and Trade-offs

见 proposal §3；采纳 **A**。专家策略见 Phase0 Q1=A。

## 4. Seams

| Seam | 位置 | Interface 要点 | 删除测试 |
|------|------|----------------|----------|
| S-roster | 专家清单与边界段 | slug、阶段路由、禁止自填 verified | 缺新专家或边界段 → experts/路由检索失败 |
| S-artifact | 拆解/契约/DDL/联调槽模板 | 条件强制与 N/A 理由形状 | 删强制节 → 交付链 verify 红 |
| S-verify | 可复跑检查入口 | ERROR/WHY/FIX；对声明/槽位断言 | 删检查 → selftest 或 AS 种红失败 |
| S-sync | 派生副本 | 单向覆盖 + revision | 只改权威源 → L3 三处不一致 |

## 5. Decision Records

| 决策 | 候选 | 裁决 | 理由 | ADR |
|------|------|------|------|-----|
| D1 阶段机 | 映射 vs 新 Phase | 映射六阶段 | 用户 R；保门禁 | — |
| D2 专家数 | 扩+3 vs 全新建 vs 零新建 | 扩+3 | 用户 Q1=A | — |
| D3 测试所有权 | L1 实现者 vs 测试一体化全包 | L1=TDD；一体化主责 L2/L3 | 用户 Q9；Maker≠Checker | — |
| D4 机械门禁 | 仅文档 vs +verify | +verify | 用户 Q8=B | — |

## 6. Failure Modes and Blast Radius

| 失败模式 | 触发 | 影响 | 检测 | 缓解 |
|----------|------|------|------|------|
| 无 PRD 硬闯 Phase1 | 跳过拆解 | 下游契约空心 | 拆解产物门禁 | blocked 索取或 B 模归档聊天 |
| UI 工具不可用仍标绿 | 声明 UI 却无 runner | 假完成 | UI 条件强制 + blocked | 工具就绪或改声明 |
| 联调无限空转 | 无迭代上限 | 耗尽会话 | 迭代槽 + 上限 | blocked / ACCEPT_WITH_RISKS |
| 测试一体化自签 verified | 角色越权 | 门禁崩 | 边界段禁止句 + Maker≠Checker | 边界审查 |
| 专家数未改文案 | 清单仍写 13 | 文档漂移 | allowlist/检索 | 同步改 AGENTS 计数 |

## 7. API / Contract Changes

无业务 HTTP API。规则集契约：

| 契约 | 变更 | 兼容性 | 验证 |
|------|------|--------|------|
| 需求拆解文档形状 | 新增模板与 Phase0 出口强制 | 新 change 适用；进行中不回溯 | AS + verify |
| design 契约/DDL 条件节 | 条件强制文案 | 允许 N/A+理由 | AS |
| 执行契约联调/发布票样板 | 可复制节 | 声明触发 | AS |
| workpad 联调槽 | 诊断摘要 + 迭代计数 | 扩展字段 | verify |
| 专家边界段 | 三新文件 + 四旧扩写 | 须过 experts 结构检查 | experts |

## 8. Data Model Changes

无持久化业务模型。可选：对齐记录声明「需求源模式」枚举字段（A/B/C/组合）。

## 9. Migration Strategy

- 新 change：用新模板与新路由
- 进行中 change：不强制回溯；若触达联调/发布则建议补槽
- 派生副本：全量覆盖同步权威源相关树

## 10. Walking Skeleton / Viability Spike (W0)

| 字段 | 值 |
|------|-----|
| 待验证假设 | 新建专家文件 + AGENTS 清单句可被 experts 与三处副本看见 |
| 最薄路径 | 权威源写入一新专家边界骨架 → verify experts → 同步 Cursor/ZCode → 三处检索 slug |
| 退出判据 | 三处均命中 `testing-integration`（或约定探测句）且 experts 不因缺边界段失败 |
| 失败路由 | 回改边界段结构项 / 同步清单 |
| 票号 | W0 |
| DoD 层 | L3 |

## 11. Evolution / Revisit Triggers

| 决策 | 复评触发 | 复评动作 |
|------|----------|----------|
| D1 | 用户要求截图式独立 Phase | 新 change / ADR |
| D2 | 专家匹配率明显下降 | 合并角色或裁剪人设篇幅 |
| D3 | ≥2 次因缺一体化测试导致线上缺陷 | 强化 L2/L3 强制面 |
| D4 | 机械检查误报过多 | 收窄断言或改 advisory |

## 12. Landing Order

1. W0：新专家骨架 + 清单句 + 三处探测
2. 扩写 PM/架构/FE/BE 边界与 WORKFLOW/AGENTS 路由
3. 模板：拆解文档、design 条件节、契约联调/发布、workpad 槽
4. verify 机械门禁 + selftest 样本
5. glossary 术语补强
6. 同步派生副本 + revision
7. 闭环门闩 + 可证伪证据

## 13. 质量属性覆盖自查

- [x] QAS 有 fitness check
- [x] 难回退有候选
- [x] 可逆性与改选触发
- [x] 失败模式
- [x] W0 L3

## 14. 主路径逻辑流（逐步）

1. Phase0：按 A/B/C 取需求源 + 知识库索引 → 产出需求拆解文档（含风险）→ 人工确认
2. Phase1：架构输出模块划分；若跨端 → 接口契约；若持久化 → DDL；AS 同轮；契约含测试一体化票与条件发布票
3. Phase2：QC；含边界类与可证伪；交付链 R↔V
4. Phase3：FE/BE TDD（L1）→ testing-integration（L2/L3）→ 失败则 integration-diagnosis 回流（≤上限）→ 声明发版则 release-verification
5. Phase4：三轴 code-review（不执行测试一体化职责）
6. Phase5：归档；规则变更则同步派生副本
