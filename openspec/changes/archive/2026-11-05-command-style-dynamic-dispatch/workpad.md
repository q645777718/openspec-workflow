mengjialedeMacBook-Pro:/Users/mjl/.zcode/workspace/default/openspec-workflow@96938d3f0059
target=/Users/mjl/.zcode/workspace/default/openspec-workflow@nogit
change=command-style-dynamic-dispatch

## 门禁记录

| gate-id | 被审产物集 | baseline-hash | 结论 | mode | attempt | 时间戳 | verified |
|---------|-----------|---------------|------|------|---------|--------|----------|
| G0 | CONTEXT.md + requirements-decomposition.md + prd-input.md（提案尚未产出；G0 先对 Phase0 对齐集；进 Phase1 后若扩集须重算） | e266ae94cc6c | pass | — | 1 | 2026-11-05T02:41:56Z | true |
| G2 | specs/**/spec.md + execution-contract.md + design.md + acceptance-samples.md | af26614706ce | pass | — | 2 | 2026-11-05T03:02:02Z | true |
| G3 | 规约+契约+workpad+实现落地集 | 70d9fd5e1762 | pass | — | 1 | 2026-11-05T03:30:00Z | true |
| G4 | 实现产物+规约（审查报告对照） | 70d9fd5e1762 | pass | — | 1 | 2026-11-05T03:35:00Z | true |
| G5 | 归档目录 + sync-report | archived | pass | — | 1 | 2026-11-05T03:40:00Z | true |

### 申报（删除 / 改名）

## 进度

### Phase 0 — Align
- change: command-style-dynamic-dispatch
- phase: 0
- agent: product-manager
- ticket: —
- attempt: 1
- 状态: done
- Intent bucket: ready-to-propose
- 需求源模式: B（`prd-input.md`）
- HITL: APPROVED（用户确认共同理解）
- advisory 自检:
  - 决策均已标注来源：是
  - 「接受推荐」非 100%（Q1 接受推荐；其余多为点选推荐项字母）；已做假共识确认，用户答 A：是
  - 无 ungrillable / 无自问自答
  - 需求对抗 ≥5：见 requirements-decomposition §7，用户经共同理解确认
- 决策记录:
  - 派发形态：Command 式串行动态选专家；排除 Send 并行 / 放宽 WIP=1 — **用户明确选择**（选「1」）
  - change 名：command-style-dynamic-dispatch — **用户接受推荐**
  - 核心痛点：主 A（支援角色触发太死板）+ 次 C（跨阶段回路下一跳不够按状态选角）— **用户接受推荐**
  - V1 作用域：阶段内支援 + 跨阶段回流下一跳；阶段主责路由表保持固定 — **用户明确选择**（B）
  - 派发裁决权：仅主 Agent 可发出下一跳 Command；子专家不得自行改路由 — **用户明确选择**（A）
  - 选角依据：声明式派发表（事件/状态→专家+判据）；表外不得派 — **用户明确选择**（A）
  - 派发表落点：AGENTS 语义 + config 机器可读行 + WORKFLOW 操作 — **用户明确选择**（A）
  - V1 表行覆盖：现有按需支援迁移 + 跨阶段回流 3 类；不含全量 Routing Rules / 门禁出口全枚举 — **用户明确选择**（A）
  - 与现有「按需」表：并入派发表，单一权威，旧表删除或改链接 — **用户明确选择**（A）
  - 多行命中：priority 最高者派发；其余登记待派/并行轨道，不得静默丢弃 — **用户明确选择**（A）
  - 机械核对 V1：Command 形状 + row-id∈派发表；不做漏派语义机判 — **用户明确选择**（A）
  - V1 Non-Goals 整包：无 LangGraph 运行时；不放宽串行/WIP=1；不改阶段主责表；不发明清单外专家；不吞独立流程 — **用户明确选择**（A）
  - 成功验收：规程+verify形状+2–3书面场景；不强制外部仓实跑 — **用户明确选择**（A）
  - 共同理解确认 — **用户明确选择**（A / APPROVED）
- 产物:
  - `prd-input.md`
  - `requirements-decomposition.md`
  - `CONTEXT.md` 术语增量
  - `.openspec.yaml`

### Phase 1 — Design & Spec
- change: command-style-dynamic-dispatch
- phase: 1
- agent: engineering-software-architect
- ticket: —
- attempt: 1
- 状态: in-progress
- preflight: skills(research/codebase-design/to-spec/to-tickets) 存在；专家存在；上游 Phase0 产物非空
- reconcile G0: baseline e266ae94cc6c 对应 CONTEXT+requirements-decomposition+prd-input（提案新建后若扩 G0 集须重算——本轮以 Phase0 集为准继续）
- S1: human-ok（用户「继续」）
- S2: human-ok
- S3: human-ok（用户「继续」）
- S4: human-ok
- S5: human-ok
- 状态: done（Phase 1 设计完成；验收由 G2）
- 产物: proposal / design / specs / acceptance-samples / acceptance-scenarios / execution-contract / research-notes / ADR-0005
- 笔记: 工作区已有未提交规则草稿；verify.dispatch 尚未实现（见 research-notes.md）— 交 Phase 3 契约票调和

### Phase 1 — 微调回流（G2 attempt1）
- change: command-style-dynamic-dispatch
- phase: 1
- agent: engineering-software-architect
- ticket: —
- attempt: 2
- 状态: done
- 补丁: evidence/falsifiability.md + CSD-R9-1/R10-1 种红证据；R8-* 推迟登记；规约键名表述微调

### Phase 2 — Plan QC
- change: command-style-dynamic-dispatch
- phase: 2
- agent: project-manager-senior
- ticket: —
- attempt: 1
- 状态: return（微调回流）→ 见 attempt 2
- 报告: qc-report.md（被 attempt2 覆盖为 pass）

### Phase 2 — Plan QC (attempt 2)
- change: command-style-dynamic-dispatch
- phase: 2
- agent: project-manager-senior
- ticket: —
- attempt: 2
- 状态: done / pass
- isolation: degraded（用户已知）
- baseline-hash: af26614706ce
- verified: true（主 Agent 写入；裁判判定 pass）
- 下一步: `/opsx-apply` Phase 3（先 W0）

### Confusions

- （已解决）LangGraph「动态节点」是否等于运行时引入 → Non-Goals 明确只借 Command 语义
- （已解决）会否放宽并行 → 用户选 1 / Non-Goals 否决
- （开放）工作区未提交 diff 是否全部保留进本 change 实现票 — 建议保留并经契约调和


### Phase 3–5
- status: archived 2026-11-05
- selftest: PASS including dispatch seed case
