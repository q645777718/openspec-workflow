# OpenSpec Workflow — 专家配对版多 Agent Pipeline

本项目使用**增强版 OpenSpec 工作流**：流程骨架来自 OpenSpec + Matt Pocock 工程技能，
角色由 [agency-agents-zh](https://github.com/jnMetaCode/agency-agents-zh) 精选专家担任。
专家定义在 `.opencode/agents/`（`mode: subagent`，通过 `@slug` 调用），每个文件末尾附有**职责边界硬约束**。

---

## Pipeline Overview

```
┌──────────────────────────────────────────────────────────────────────────┐
│                      Enhanced Multi-Agent Pipeline                       │
│                                                                          │
│  Phase 0: Alignment                                                      │
│  Agent: product-manager (产品经理)                                       │
│  Skills: grill-with-docs + domain-modeling                               │
│  Output: CONTEXT.md + ADRs                                               │
│  ↓                                                                       │
│  Phase 1: Design & Spec                                                  │
│  Agent: engineering-software-architect (软件架构师)                       │
│  Skills: research + codebase-design + to-spec + to-tickets               │
│  Output: openspec/changes/{name}/specs/ + execution-contract             │
│  ↓                                                                       │
│  Phase 2: Plan QC (review-only)                                          │
│  Agent: project-manager-senior (高级项目经理)                             │
│  Skills: —（QC 清单内嵌于专家边界，无外部技能）                            │
│  Output: QC report (pass / return-to-phase-1 / return-to-phase-0)        │
│  ↓                                                                       │
│  Phase 3: Implementation                                                 │
│  Agent: engineering-frontend-developer / engineering-backend-architect   │
│  Support: engineering-git-workflow-master + resolving-merge-conflicts    │
│  Skills: tdd + implement                                                 │
│  Output: implementation code + tests                                     │
│  ↓                                                                       │
│  Phase 4: Code Review (review-only)                                      │
│  Agent: engineering-code-reviewer (代码审查员)                            │
│  Support: testing-api-tester / testing-performance-benchmarker (证据)    │
│  Skills: code-review                                                     │
│  Output: dual-axis report (pass / return-to-phase-3)                     │
│  ↓                                                                       │
│  Phase 5: Archive & Sync                                                 │
│  Agent: engineering-technical-writer (技术文档工程师)                     │
│  Skills: openspec-archive-change + openspec-sync-specs                   │
│  Output: change moved to archive/, specs synced                          │
└──────────────────────────────────────────────────────────────────────────┘

Cross-cutting:
  agents-orchestrator (智能体编排者) → 路由与阶段推进，不产出实质产物
  testing-reality-checker (现实检验者) → Bug 诊断（只诊断，修复回流 Phase 3）
  improve-codebase-architecture → 定期架构体检（产出进入 Phase 0）
```

### 四条铁律

1. **编排者不干活** — `agents-orchestrator` 只路由、只传递产物。
2. **裁判不修理工** — Phase 2 / Phase 4 只出报告；bug 一律回流 Phase 3 修复，裁判只验证回归。
3. **边界即法律** — 专家文件末尾「🚧 职责边界」与其人设冲突时，以边界为准。
4. **单一对外入口** — 用户只与主 Agent 交互。全部专家 `mode: subagent`，由主 Agent 按本文件路由表调度，产物回流主 Agent 汇总；专家不直接面向用户。

---

## Phase Details

### Phase 0: Alignment

**Agent:** `product-manager`

**边界:** 只做需求访谈与术语定义；不写 spec、不做技术设计、不碰代码；用户未确认 shared understanding 不得进入下一阶段。

**Steps:**
1. Load `grill-with-docs` skill
2. Interview user one question at a time (grilling protocol)
3. Sharpen fuzzy terms → update `CONTEXT.md` inline
4. Identify hard-to-reverse decisions → offer ADR in `docs/adr/`
5. Run `domain-modeling` to stress-test terminology with concrete scenarios
6. Confirm user has reached shared understanding before proceeding

**Exit criteria:**
- [ ] CONTEXT.md updated with new/resolved terms
- [ ] ADRs written for hard-to-reverse decisions (if any)
- [ ] User confirmed shared understanding

---

### Phase 1: Design & Spec

**Agent:** `engineering-software-architect`

**边界:** 只定义问题域、Seam、spec、contract；不写实现代码；spec 不含具体文件路径/代码片段；不改变 Phase 0 确认的范围。

**Steps:**
1. `research` — investigate requirements against existing codebase (primary sources, background notes)
2. `codebase-design` — design module interfaces:
   - Determine seams (where interface lives)
   - Apply deletion test (verify module depth)
   - Design for testability (accept deps, return results, small surface)
   - Record design decisions in spec
3. `to-spec` — synthesize aligned requirements into spec in `openspec/changes/{name}/specs/`
4. `to-tickets` — produce execution contract as tracer-bullet tickets with blocking edges

**Exit criteria:**
- [ ] Spec written to `openspec/changes/{name}/specs/`
- [ ] Module interfaces designed (seams identified)
- [ ] Execution contract produced (tickets + blocking edges)
- [ ] Uses CONTEXT.md vocabulary throughout

---

### Phase 2: Plan QC

**Agent:** `project-manager-senior` — **review-only**

**边界:** 只出质检报告（pass / return-to-phase-1 / return-to-phase-0）；不重新设计、不直接修改 spec、不携带阻塞项放行。

**Steps:**
1. 按专家边界内嵌的 QC 清单执行（无外部技能依赖——上游技能库不存在 plan-qc，防幻觉引用）
2. Review spec quality (completeness, consistency, testability)
3. Review contract quality (seams correct, scope appropriate)
4. Verify spec vocabulary matches CONTEXT.md
5. Verify design decisions don't contradict existing ADRs

**Routing:** pass → Phase 3 / fail → Phase 1 with findings / reject → Phase 0

---

### Phase 3: Implementation

**Agent:** `engineering-frontend-developer`（前端切片）or `engineering-backend-architect`（后端切片）
**Support:** `engineering-git-workflow-master`（提交规范，按需）+ `resolving-merge-conflicts`（冲突解决，按需）

**边界:** 只按 contract 实现；TDD red→green 不可跳步；不扩大 scope；不测私有方法。

**Steps:**
1. Load `tdd` skill — seam-first approach:
   - Confirm seam location (as designed in Phase 1)
   - Write failing test first (red)
   - Write minimal code to pass (green)
   - One vertical slice at a time (NOT horizontal slicing)
   - No circular assertions (expect(add(a,b)).toBe(a+b))
   - Test through the seam (public interface), not internals
2. `implement` — integrate and build ticket by ticket (tracer-bullet, dependency order)
3. Run typechecking regularly, full test suite at end
4. Commit to current branch (conventional commits; @engineering-git-workflow-master if needed; load `resolving-merge-conflicts` on merge/rebase conflicts)

**Exit criteria:**
- [ ] All tests pass (green)
- [ ] Tests verify external behavior through the seam
- [ ] No test pollution (implementation-coupled, tautological, horizontal)
- [ ] Code committed

---

### Phase 4: Code Review

**Agent:** `engineering-code-reviewer` — **裁判，review-only**
**Support:** `testing-api-tester` / `testing-performance-benchmarker`（出证据，不评判 pass/fail）

**边界:** 只出双轴报告与诊断单；不直接修改实现代码；发现 bug 时产出诊断单（复现步骤 + 最小化用例 + 假设列表），修复回流 Phase 3，本角色仅验证回归测试。

**Steps:**
1. Load `code-review` skill — dual-axis parallel review:
   - **Standards axis** (sub-agent): coding standards + 12 Fowler smell baseline
   - **Spec axis** (sub-agent): spec compliance, scope creep, wrong implementations
   - Present both reports side by side — do NOT merge axes
2. Need evidence? → `@testing-api-tester` / `@testing-performance-benchmarker` produce evidence
3. Bugs found → `@testing-reality-checker` produces a diagnostic memo (6-phase cycle: feedback loop → reproduce → hypothesise → instrument) → memo routes back to Phase 3 for the fix

**Routing:** pass → Phase 5 / fail → Phase 3 with diagnostic memo

---

### Phase 5: Archive & Sync

**Agent:** `engineering-technical-writer`

**边界:** 只做归档、同步、发布产物；不修改实现代码；不改写已归档 spec 的语义。

**Steps:**
1. Load `openspec-archive-change` skill — move change from `changes/{name}/` to `changes/archive/{name}/`
2. Load `openspec-sync-specs` skill — sync local specs with remote

**Exit criteria:**
- [ ] Change archived to `changes/archive/`
- [ ] Specs synced with remote

---

## Cross-Cutting & Independent

### Orchestrator（全流程）

**Agent:** `agents-orchestrator` — 只做路由与阶段推进、产物传递。禁止设计/写码/下审查结论。

### Bug 诊断（按需，不绑定阶段）

**Agent:** `testing-reality-checker` — 只诊断（复现、最小化、3-5 个可证伪假设、验证），修复回流 Phase 3，本角色负责回归验证。

### Architecture Health Check（定期）

**Skill:** `improve-codebase-architecture` — 扫描热点、生成 HTML 报告；用户选定候选后进入 Phase 0 由 `product-manager` 细化。

---

## Routing Rules

| Situation | Route to |
|-----------|----------|
| New idea / change request | Phase 0 → `product-manager` |
| Aligned requirements | Phase 1 → `engineering-software-architect` |
| Spec + contract ready | Phase 2 → `project-manager-senior` |
| QC approved | Phase 3 → `engineering-frontend-developer` / `engineering-backend-architect` |
| Code committed | Phase 4 → `engineering-code-reviewer` |
| Review passed | Phase 5 → `engineering-technical-writer` |
| Bug during dev | `testing-reality-checker`（诊断）→ Phase 3（修复） |
| Architecture debt | `improve-codebase-architecture` → Phase 0 |
| Spec out of sync | `opsx-sync` directly |
| Phase routing / handoff | `agents-orchestrator`（只路由） |

---

## Agent & Skills Reference

### 专家 Agent（`.opencode/agents/`，来自 agency-agents-zh 精选 12 个）

| Slug | 人设 | 流水线角色 |
|------|------|-----------|
| `agents-orchestrator` | 智能体编排者 | 全流程路由（不干活） |
| `product-manager` | 产品经理 | Phase 0 对齐 |
| `engineering-software-architect` | 软件架构师 | Phase 1 设计 & 规约 |
| `project-manager-senior` | 高级项目经理 | Phase 2 方案质检（只审） |
| `engineering-frontend-developer` | 前端开发者 | Phase 3 实现（前端） |
| `engineering-backend-architect` | 后端架构师 | Phase 3 实现（后端） |
| `engineering-git-workflow-master` | Git 工作流大师 | Phase 3 支援（按需） |
| `engineering-code-reviewer` | 代码审查员 | Phase 4 审查（只审） |
| `testing-api-tester` | API 测试员 | Phase 4 证据支援（按需） |
| `testing-performance-benchmarker` | 性能基准师 | Phase 4 证据支援（按需） |
| `testing-reality-checker` | 现实检验者 | Bug 诊断（只诊断） |
| `engineering-technical-writer` | 技术文档工程师 | Phase 5 归档 & 同步 |

> ⚠️ 只安装这 12 个。不要全量安装 268 个专家 —— 会稀释 Agent 匹配命中率。

### Matt Pocock Skills（方法论，内置于 `.opencode/skills/`，中文版）

上游 [vinvcn/mattpocock-skills-zh-CN](https://github.com/vinvcn/mattpocock-skills-zh-CN)，快照 `9fb0161`，清单见 `.opencode/skills/UPSTREAM.md`。

**流水线主技能**（替换了原版的幽灵引用 need-explorer / spec-writer / contract-builder / plan-qc / build-executor）：

| Skill | Type | Used by |
|-------|------|---------|
| `grill-with-docs` | User-invoked | `product-manager`（Phase 0） |
| `domain-modeling` | Model-invoked | `product-manager`（Phase 0） |
| `research` | Model-invoked | `engineering-software-architect`（Phase 1） |
| `codebase-design` | Model-invoked | `engineering-software-architect`（Phase 1） |
| `to-spec` | User-invoked | `engineering-software-architect`（Phase 1） |
| `to-tickets` | User-invoked | `engineering-software-architect`（Phase 1→3 契约） |
| `tdd` | Model-invoked | 实现专家（Phase 3） |
| `implement` | User-invoked | 实现专家（Phase 3） |
| `code-review` | User-invoked | `engineering-code-reviewer`（Phase 4） |
| `diagnosing-bugs` | Model-invoked | `testing-reality-checker`（Bug 诊断） |
| `improve-codebase-architecture` | User-invoked | 架构体检（独立流程） |

**稳定性护栏**（跨阶段）：

| Skill | 挂载点 |
|-------|--------|
| `resolving-merge-conflicts` | Phase 3 按需 |
| `setup-pre-commit` | 项目初始化（一次） |
| `handoff` | 跨会话交接 |
| `wayfinder` | 大变更预处理 |
| `prototype` | 按需（wayfinder 配套） |
| `writing-for-agents` | Phase 0/1/5 文档规范 |
| `grilling` | Phase 0 依赖（访谈原语） |
| `setup-matt-pocock-skills` | 初始化 tracker / labels |

> 专家回答「我是谁」，skill 回答「我怎么干活」—— 两层互补，不冲突。
> ⚠️ 技能已内嵌，勿再运行 `npx skills add`（双装会导致技能重复）。

### OpenSpec Commands

| Command | Purpose |
|---------|---------|
| `opsx-explore` | Explore existing specs |
| `opsx-propose` | Propose spec change |
| `opsx-apply` | Apply approved change |
| `opsx-archive` | Archive completed/rejected change |
| `opsx-sync` | Sync specs with remote |

---

## Configuration

### Issue tracker

GitHub Issues. See `docs/agents/issue-tracker.md`.

### Domain docs

Single-context. `CONTEXT.md` at root. See `docs/agents/domain.md`.

### Setup

Run `/setup-matt-pocock-skills` to reconfigure tracker or labels.

### 单一对外入口（交付模型）

```
用户 ⇄ 主 Agent（唯一对外接口）
         │  按 Routing Rules 调度
         ├── @agents-orchestrator（路由顾问）
         ├── @product-manager … @engineering-technical-writer（12 个 subagent 专家）
         └── .opencode/skills/*（19 个内嵌技能）
         │
         └── 所有产物回流主 Agent，由主 Agent 统一汇总交付
```

用户永远不需要切换 Agent 或直接与专家对话；`@slug` 直呼仅用于调试目的。
