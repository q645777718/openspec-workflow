# OpenSpec Workflow — 完整执行流程（专家配对版）

6 阶段多 Agent Pipeline，角色由 [agency-agents-zh](https://github.com/jnMetaCode/agency-agents-zh) 精选专家担任。
每个专家的定义文件在 `.opencode/agents/`，职责边界（硬约束）附在文件末尾。

## 专家配对总览

| 阶段 | 专家 Agent（slug） | 人设 | 核心职责 |
|------|-------------------|------|---------|
| 全流程 | `agents-orchestrator` | 智能体编排者 | 只路由、只传递产物 |
| Phase 0 | `product-manager` | 产品经理 | 需求对齐 + 术语表 |
| Phase 1 | `engineering-software-architect` | 软件架构师 | Seam 设计 + 规约 |
| Phase 2 | `project-manager-senior` | 高级项目经理 | 方案质检（只审不修） |
| Phase 3 | `engineering-frontend-developer` / `engineering-backend-architect` | 前端 / 后端 | TDD 实现 |
| Phase 3 支援 | `engineering-git-workflow-master` | Git 工作流大师 | 提交规范（按需） |
| Phase 4 | `engineering-code-reviewer` | 代码审查员 | 双轴审查（只审不修） |
| Phase 4 支援 | `testing-api-tester` / `testing-performance-benchmarker` | API 测试员 / 性能基准师 | 出证据（按需，不评判） |
| Bug 诊断 | `testing-reality-checker` | 现实检验者 | 只诊断，修复回流 Phase 3 |
| Phase 5 | `engineering-technical-writer` | 技术文档工程师 | 归档 + 同步 |

**四条铁律**（修复原版职责混乱）：

1. **编排者不干活** — `agents-orchestrator` 只做路由和产物传递，不设计、不写码、不下审查结论。
2. **裁判不修理工** — Phase 2 质检和 Phase 4 审查都只出报告；发现 bug 一律回流 Phase 3 修复，裁判只验证回归。
3. **边界即法律** — 每个专家文件末尾的「🚧 职责边界」是硬约束，与其人设冲突时以边界为准。
4. **单一对外入口** — 用户只与**主 Agent** 交付。12 个专家全部 `mode: subagent`，不进入主 Agent 选择器，只能由主 Agent 按路由表调用；专家产物一律回流主 Agent 汇总汇报，专家永远不直接面向用户。

```
Phase 0        Phase 1        Phase 2        Phase 3        Phase 4        Phase 5
───────        ───────        ───────        ───────        ───────        ───────
对齐    ──►   设计+规约 ──►   方案质检 ──►   实现    ──►   审查    ──►   归档+同步
 │              │              │              │              │              │
 ▼              ▼              ▼              ▼              ▼              ▼
product-     engineering-   project-      engineering-   engineering-   engineering-
manager      software-      manager-      frontend/      code-          technical-
+            architect      senior        backend-       reviewer       writer
grill-       +              (只审不修,    developer/     (只审不修)     +
domain-      research       QC清单内嵌)   architect      +              openspec-
modeling     +                            +              diagnosing-   archive
             codebase-                     git-workflow-  bugs→回流P3    + sync
             design                        master(按需)   (reality-
             +                                            checker)
             to-spec
             +
             to-tickets
                                      ▲                            │
                                      └────── 修复回流 ←───────────┘

全流程路由：agents-orchestrator（不产出任何阶段实质产物）
单一对外入口：用户 ⇄ 主 Agent（专家均为 subagent，由主 Agent 调度）
```

---

## Phase 0: 对齐 (Alignment)

**触发**: 新变更需求到达

**Agent**: `product-manager`（路由由 `agents-orchestrator` 完成）

**Skills**: `grill-with-docs` + `domain-modeling`

### 执行步骤

```
① 加载 grill-with-docs skill
② 一次一个问题，走遍决策树
   ├─ 事实从环境找（代码、文档、配置）
   └─ 决策问用户（提供推荐答案）
③ 用户用模糊术语
   ├─ domain-modeling 介入 → 精确定义
   └─ 立即写入 CONTEXT.md（不批量处理）
④ 遇到难回退决策 → 检查 3 条件：
   ① 回退成本高？② 不读上下文看不懂？③ 有真实权衡？
   都满足 → 创建 ADR
⑤ 用具体场景压力测试概念边界
⑥ 用户确认 shared understanding
```

### 产出
- `CONTEXT.md` — 领域术语表（更新）
- `docs/adr/` — 架构决策记录（按需）
- **确认**: 用户确认已达成共同理解

### 边界（完整版见 `.opencode/agents/product-manager.md`）
- ✅ 只做需求访谈和术语定义
- ❌ 不写 spec、不做技术设计、不碰代码；用户未确认不得进入 Phase 1

### 进入下一阶段条件
- [ ] CONTEXT.md 已更新
- [ ] ADR 已记录（如需）
- [ ] 用户确认

---

## Phase 1: 设计 & 规约 (Design & Spec)

**触发**: Phase 0 完成（需求已对齐）

**Agent**: `engineering-software-architect`

**Skills**: `research` + `codebase-design` + `to-spec` + `to-tickets`

### 执行步骤

```
① research — 后台调研：需求 vs 现有代码库（对照一手来源，产出调研笔记）
② codebase-design — 模块接口设计：
   ├─ 确定 Seam（接缝位置）
   ├─ 应用删除测试（验证模块深度）
   ├─ 依赖注入（不在内部创建依赖）
   ├─ 返回结果（不产生副作用）
   └─ 小接口面积
③ to-spec — 把 Phase 0 对齐结论综合成规约文档（不做访谈）
④ to-tickets — 生成执行契约：tracer-bullet 垂直切片 tickets + 阻塞边（blocking edges）
```

### 产出
- `openspec/changes/{name}/specs/` — 规约
- `openspec/changes/{name}/execution-contract` — 契约（tickets 形式，Phase 3 按依赖序执行）

### 边界
- ✅ 只定义问题域、Seam、spec、contract；全文使用 CONTEXT.md 词汇
- ❌ 不写实现代码；spec 不含具体文件路径或代码片段；不改变 Phase 0 确认的需求范围

### 质量要求
- 使用 CONTEXT.md 词汇表
- 模块接口必须明确 seam 位置

---

## Phase 2: 方案质检 (Plan QC)

**触发**: Spec + Contract 就绪

**Agent**: `project-manager-senior`（**只审不修**）

**Skill**: 无外部技能依赖 — QC 检查清单内嵌于该专家的职责边界（上游技能库不存在 plan-qc，刻意不引用以防幻觉）

### 检查项

```
□ Spec 完整性（是否覆盖所有需求？）
□ Spec 一致性（术语前后一致？）
□ 可测试性（spec 中的功能是否可以验证？）
□ Contract 中的 seam 是否正确？
□ 范围是否合理（不多不少？）
□ 术语与 CONTEXT.md 一致？
□ 设计决策不违反现有 ADR？
```

### 产出
- 质检报告，结论只能是：`pass` / `return-to-phase-1` / `return-to-phase-0`

### 边界
- ✅ 只出质检报告
- ❌ 不重新设计、不直接修改 spec、不携带阻塞项放行

### 路由
- **通过** → Phase 3
- **需修改** → 退回 Phase 1（附 findings）
- **拒绝** → 退回 Phase 0（需求本身有问题）

---

## Phase 3: 实现 (Implementation)

**触发**: QC 通过

**Agent**: `engineering-frontend-developer`（前端切片）/ `engineering-backend-architect`（后端切片）
**支援**: `engineering-git-workflow-master`（提交规范，按需）+ `resolving-merge-conflicts`（冲突解决，按需）

**Skills**: `tdd` + `implement`

### 执行步骤

```
① 加载 tdd skill — seam-first 方法：
   ├─ 确认 seam 位置（与 Phase 1 一致）
   ├─ 先写失败测试（red）
   ├─ 写刚好够的代码让它通过（green）
   └─ 一次一个垂直切片（非水平切片）

   测试纪律：
   ├─ 禁止循环断言（expect(add(a,b)).toBe(a+b)）
   ├─ 禁止水平切片（先写所有测试再实现）
   ├─ 禁止测试私有方法
   ├─ 禁止测实现细节
   └─ 通过 seam（public interface）测试

② implement — 按 tickets 依赖序集成构建（tracer-bullet 逐张推进）
③ 定期跑 typecheck，最后跑全量测试
④ 提交到当前分支（遵循约定式提交，必要时 @engineering-git-workflow-master；遇 merge/rebase 冲突加载 resolving-merge-conflicts）
```

### 产出
- 实现代码
- 测试代码
- 提交记录

### 边界
- ✅ 只按 contract 实现；TDD red→green 不可跳步
- ❌ 不扩大 scope；不测私有方法；不做审查（那是 Phase 4 的事）

### 进入下一阶段条件
- [ ] 全部测试通过（green）
- [ ] 测试通过 seam 验证外部行为
- [ ] 无测试污染（实现耦合、循环断言、水平切片）
- [ ] 已提交

---

## Phase 4: 审查 (Code Review)

**触发**: Phase 3 提交完成

**Agent**: `engineering-code-reviewer`（**裁判，只审不修**）
**支援**: `testing-api-tester` / `testing-performance-benchmarker`（出证据，按需，不评判）

**Skills**: `code-review`

### 执行步骤

```
① 加载 code-review skill — 双轴并行审查：

   Standards 轴（sub-agent A）     Spec 轴（sub-agent B）
   ┌──────────────────────────┐   ┌──────────────────────────┐
   │ • 编码规范检查            │   │ • 规约符合度检查          │
   │ • 12 种坏味道检测：       │   │ • 遗漏功能检测            │
   │   - Mysterious Name      │   │ • Scope creep 检测        │
   │   - Feature Envy         │   │ • 实现错误检测            │
   │   - Data Clumps          │   │ └── "规约要求 X，          │
   │   - Primitive Obsession  │   │    但实现了 Y"             │
   │   - Shotgun Surgery      │   │                          │
   │   - Duplicated Code      │   │                          │
   │   - … (共 12 项)         │   │                          │
   └──────────┬───────────────┘   └──────────┬───────────────┘
              │                              │
              ▼                              ▼
     ┌──────────────────────────────────────────┐
     │          汇总报告（不合并）                │
     │  两个轴独立呈现，不取交集                  │
     └──────────────────────────────────────────┘

② 需要证据时（API 行为 / 性能对比）→ @testing-api-tester / @testing-performance-benchmarker 出证据
③ 发现 bug → @testing-reality-checker 产出诊断单：
   Phase 1: 构建反馈循环（pass/fail 信号）
   Phase 2: 复现 + 最小化
   Phase 3: 3-5 个可证伪假设
   Phase 4: 验证
   → 诊断单回流 Phase 3 修复，修复后由 code-reviewer 验证回归测试
```

### 产出
- 审查报告（双轴），结论只能是 `pass` / `return-to-phase-3`
- 如有 bug：诊断单（不是修复代码）

### 边界
- ✅ 只出报告和诊断单
- ❌ 不直接修改实现代码 —— 修复是 Phase 3 实现专家的职责

### 路由
- **通过** → Phase 5
- **需修复** → 退回 Phase 3（附诊断单）

---

## Phase 5: 归档 & 同步 (Archive & Sync)

**触发**: 审查通过

**Agent**: `engineering-technical-writer`

**Skills**: `openspec-archive-change` + `openspec-sync-specs`

### 执行步骤

```
① 加载 openspec-archive-change
   └─ change/{name}/ → changes/archive/{name}/
② 加载 openspec-sync-specs
   └─ 本地 specs/ ↔ 远端同步
③ 更新进度记录
```

### 产出
- `openspec/changes/archive/{name}/` — 只读归档
- specs/ 已同步

### 边界
- ✅ 只做归档、同步、发布产物
- ❌ 不修改实现代码；不改写已归档 spec 的语义

---

## 独立流程

### 架构健康检查

**触发**: 定期（每周/大版本前）或手动

**Agent**: `agents-orchestrator`（路由）→ 细化阶段进入 Phase 0 由 `product-manager` 接手

**Skill**: `improve-codebase-architecture`

```
① git log --oneline 扫描热点
② 有机探索（删除测试、深度评估）
③ 生成 HTML 报告（存在 $TMPDIR）
   ├─ 每个候选：文件/问题/方案/收益
   ├─ Before/After 可视化
   └─ 推荐强度（Strong/Worth/Speculative）
④ 用户选候选 → 进入 Phase 0（product-manager 做 grilling 细化）
⑤ 产出 → 新 change proposal → Phase 1
```

### 调试

**触发**: 出 bug 时（不绑定 pipeline）

**Agent**: `testing-reality-checker`（诊断）→ 修复回流 Phase 3

**Skill**: `diagnosing-bugs`

```
6 阶段循环：反馈循环 → 复现 → 假设 → 验证 → 修复 → 清理
证据驱动：没有复现不动手；每个假设可证伪
修复由 Phase 3 实现专家执行，reality-checker 负责诊断与回归验证
后事分析 → 架构问题交给 improve-codebase-architecture
```

---

## 稳定性护栏（跨阶段技能，内置于 `.opencode/skills/`）

上游：[vinvcn/mattpocock-skills-zh-CN](https://github.com/vinvcn/mattpocock-skills-zh-CN)，同步快照见 `.opencode/skills/UPSTREAM.md`。

| 技能 | 挂载点 | 稳定性收益 |
|------|--------|-----------|
| `to-tickets` | Phase 1→3 交接 | 契约 = 带阻塞边的 tickets，Phase 3 按依赖序执行，交接不再靠自由文本 |
| `resolving-merge-conflicts` | Phase 3 按需 | 冲突解决纪律：查原始意图、不发明新行为、跑 checks |
| `setup-pre-commit` | 项目初始化（一次） | Husky + lint-staged + typecheck + test 提交钩子，物理拦截坏提交 |
| `handoff` | 跨会话 | 交接文档规范，长变更跨 session 不断链 |
| `wayfinder` | 大变更预处理 | 单会话装不下的工作先拆 decision tickets，防 Phase 3 迷路 |
| `prototype` | 按需 | 一次性原型回答设计问题（wayfinder 配套） |
| `writing-for-agents` | Phase 0/1/5 | CONTEXT.md / spec / AGENTS.md 写作规范（context pointer 提升触达率） |
| `grilling` | Phase 0 依赖 | grill-with-docs 的访谈原语 |

---

## 路由规则（Routing Rules）

| 情形 | 路由到 |
|------|--------|
| 新想法 / 变更请求 | Phase 0 → `product-manager` |
| 需求已对齐 | Phase 1 → `engineering-software-architect` |
| Spec + contract 就绪 | Phase 2 → `project-manager-senior` |
| QC 通过 | Phase 3 → `engineering-frontend-developer` / `engineering-backend-architect` |
| 代码已提交 | Phase 4 → `engineering-code-reviewer` |
| 审查通过 | Phase 5 → `engineering-technical-writer` |
| 开发中发现 bug | `testing-reality-checker`（诊断）→ Phase 3（修复） |
| 架构债 | `improve-codebase-architecture` → Phase 0 |
| Spec 失同步 | 直接 `opsx-sync` |
| 阶段推进 / 产物传递 | `agents-orchestrator`（只路由） |

---

## 快速开始

### 1. 技能（已内置于 `.opencode/skills/`，中文版，无需安装）

```bash
# 19 个流水线技能已随本项目提供（快照：9fb0161，见 .opencode/skills/UPSTREAM.md）
# 如改用在线安装（与内置二选一，双装会导致技能重复）：
# npx skills@latest add vinvcn/mattpocock-skills-zh-CN
```

### 2. 安装专家 Agent（已精选 12 个，勿全量安装 268 个——会稀释命中率）

```bash
# 专家已随本项目提供在 .opencode/agents/，如需重新生成：
git clone https://github.com/jnMetaCode/agency-agents-zh.git
cd agency-agents-zh && ./scripts/convert.sh --tool opencode
# 然后按「专家配对总览」表格挑选对应的 {部门}-{专家}.md 放入 .opencode/agents/
```

### 3. 配置

```bash
# 运行一次初始化配置
/setup-matt-pocock-skills
```

### 4. 执行一次变更

```bash
# Phase 0: 对齐（@product-manager）
/grill-with-docs "我想要实现..."

# Phase 1: 设计 + 规约（@engineering-software-architect）
opsx-propose "my-change"

# Phase 2: 方案质检（@project-manager-senior 自动调用）

# Phase 3: 实现（@engineering-frontend-developer / @engineering-backend-architect）
opsx-apply "my-change"

# Phase 4: 审查（@engineering-code-reviewer，只审不修）
/code-review

# Phase 5: 归档（@engineering-technical-writer）
opsx-archive "my-change"
```

### 架构体检

```bash
# 定期执行
/improve-codebase-architecture
```
