# Design: sdd-spec-acceleration

**Change**: `sdd-spec-acceleration`
**范围权威**: `proposal.md` + Phase 0（范围=全量 3）
**前置假设**: 派生副本可写（Cursor / ZCode 家目录）

## 1. Architecture Overview

```text
[权威源 templates/AGENTS/WORKFLOW/glossary]
        → 单向同步 →
[Cursor ~/.cursor/openspec-workflow + skills]
[ZCode workspace + openspec-sdd skill]
```

状态权威仍为各目标仓 change 的 workpad；本 change 只增强「如何填 Spec / 如何审 / 如何测」。

## 2. Architecture Drivers / Quality Attribute Scenarios

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|---------------|
| QAS-1 可遵从 | Agent 开 Phase 1 | 见 S1–S5 / 同出口纪律 | 模板含固定节 | 模板文首检查表 | `rg "填写顺序|S1–S5" templates/design.md` |
| QAS-2 可审 | 开 Phase 2 | qc-report 含三维对抗+isolation | 节存在 | qc-report 模板 | `test -f templates/qc-report.md` |
| QAS-3 可测追溯 | Phase 3 开票 | 票含 AS refs；测试名可追 AS-id | 契约字段 | execution-contract 字段 | `rg "AS refs" templates/execution-contract.md` |

## 3. Candidate Options and Trade-offs

见 proposal §3；采纳 A。

## 4. Seams

| Seam | 位置 | Interface 要点 | 删除测试 |
|------|------|----------------|----------|
| S-tmpl | `templates/*` | Agent 复制后的填写契约 | 缺节则 Phase1/2 无法按文执行 |
| S-rule | `AGENTS.md` / `WORKFLOW.md` | 阶段出口与 HITL 载荷 | 派生副本 revision 不同步则 guard 失败 |
| S-sync | Cursor/ZCode 副本 | 单向覆盖 + 派生标记 | `rg "sdd-spec-acceleration" CURSOR.md` |

## 5. Decision Records

| 决策 | 候选 | 裁决 | 理由 | ADR |
|------|------|------|------|-----|
| D1 编排 | A/B | A 规程模板 | 禁止第二状态源 | — |
| D2 Scratch→Promote | 写规程 vs 改 CLI | 写规程（N8） | 低侵入 | — |
| D3 语义对抗分级 | fatal vs advisory | 默认 advisory；不可测/范围漂移升 Blocking | 不抢七项 fatal | — |

## 6. Failure Modes and Blast Radius

| 失败模式 | 触发 | 影响 | 检测 | 缓解 |
|----------|------|------|------|------|
| 模板过重无人填 | 全量节强制 | 进度慢 | 反馈 | 允许 N/A+理由 |
| 同步漏文件 | 手工 rsync 漏 | 副本漂移 | verify revision | 清单化同步 |
| 实现改 spec 未作废 G2 | 忘记 N12 | 脏门禁 | reconcile | 规程硬句 |

## 7. API / Contract Changes

无运行时 API。契约=模板字段与 HITL 枚举。

## 8. Data Model Changes

无。

## 9. Migration Strategy

新 change 用新模板；进行中 change 不强制回溯；派生副本全量覆盖同步。

## 10. Walking Skeleton / Viability Spike (W0)

| 字段 | 值 |
|------|-----|
| 待验证假设 | 模板增强后 Agent 能按节填写且 QC 能引用 |
| 最薄路径 | 改 design.md §0 → rg 可见 → 同步 Cursor 同文件可见 |
| 退出判据 | 三处（权威源/Cursor/ZCode）`design.md` 均含「填写顺序」 |
| 失败路由 | 回改同步清单 |
| 票号 | W0 |
| DoD 层 | L3（跨三处副本） |

## 11. Evolution / Revisit Triggers

| 决策 | 复评触发 | 复评动作 |
|------|----------|----------|
| D1 | 团队引入独立编排 runtime | 新 ADR |
| D3 | 语义洞导致 ≥2 次严重返工 | 考虑升 fatal |

## 12. Landing Order

1. W0：design §0 + 同步探测
2. 模板全量（AS/contract/qc-report/proposal）
3. AGENTS/WORKFLOW/glossary
4. 同步 Cursor/ZCode + 派生标记
5. 闭环：三处 rg 验收

## 13. 质量属性覆盖自查

- [x] QAS 有 fitness check
- [x] 难回退有候选
- [x] 可逆性与改选触发
- [x] 失败模式
- [x] W0 L3
