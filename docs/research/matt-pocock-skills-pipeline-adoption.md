# Matt Pocock Skills → OpenSpec SDD 流水线引入调研

> **定位**：一手来源对照调研。回答「Matt 整套 skill / 流程里有什么」「我们已经吸收了什么」「还缺什么、建议怎么引入」。本文是研究笔记，**不**修改 `openspec-workflow` 规则层；后续若落地须另开 OpenSpec change。
>
> **范围**：全量对照（用户选择 A+2）——含架构重组链、旁路、上游新技能、有意排除项。
>
> **基线日期**：2026-11-05。

---

## 0. 一句话结论

你们的 OpenSpec SDD **已经吃掉 Matt 主流程**（grill → design/tickets → implement/tdd → review），并在其上加了 **Phase 2 QC、Phase 5 archive、三轴审查、Pass-state / WIP=1 / Maker≠Checker** 等更强交付 harness。  
真正值得引入的不是「再装一堆 skill」，而是：

1. **硬化已内嵌但 WORKFLOW 偏薄的旁路**（尤其 `wayfinder`、`handoff` vs 干净交接、`phase-boundaries` 会话卫生）；
2. **补齐上游增量技能的选型**（`retro` / `implement-spec` / `pr` —— 当前未进本地；`software-factory` 仍是 in-progress）；
3. **按需解禁**曾有意排除的 `triage` / `wizard`（本地 Cursor skills 已有，openspec 内嵌清单仍排除）。

**不要**为了对齐 Matt 而削弱：Phase 2 QC、Maker≠Checker、三轴分列、W0=L3。

---

## 1. 一手来源与版本差

| 来源 | 用途 | 状态 |
|------|------|------|
| [mattpocock/skills](https://github.com/mattpocock/skills) `main` tip ~`4ae2317`（2026-10-31） | 权威上游工程/生产力技能 | 含 `retro`、`implement-spec`、`pr`、`ask-matt` 全流程图、`software-factory`（in-progress） |
| [vinvcn/mattpocock-skills-zh-CN](https://github.com/vinvcn/mattpocock-skills-zh-CN) tip ~`5b57718`（2026-10-28） | 中文本地化 fork | 比 openspec 内嵌快照新 |
| `~/.cursor/openspec-workflow/.opencode/skills/UPSTREAM.md` | 流水线内嵌技能快照 | **commit `9fb0161`，同步日 2026-08-22** —— 相对上游约 **2+ 个月**滞后 |
| `~/.cursor/openspec-workflow/{WORKFLOW,AGENTS}.md` | 本流水线操作/决策权威 | 已接线主路径 + 独立流程（架构体检、调试） |
| 本仓 `openspec/config.yaml` `skills:` | preflight 技能成员 | `independent` **仅** `improve-codebase-architecture` |
| `~/.cursor/skills/` | Cursor 全局技能 | 比 openspec 内嵌多：`ask-matt`、`triage`、`wizard`、`grill-me`、以及本仓自研/包装（`sdd`、`opsx-*`、`codegraph`…） |

**Claim**：流水线内嵌技能库与 Matt `main` 存在可测量滞后；全局 Cursor skills 部分领先于内嵌清单，但不等于已写入 WORKFLOW 操作步骤。  
**Source**：`UPSTREAM.md`；GitHub commits API；`ls` 对照。

---

## 2. Matt 操作系统 vs OpenSpec 映射

Matt 自己的路由图在 `ask-matt`（上游 + 本地 `~/.cursor/skills/ask-matt/SKILL.md`）：

```text
Main flow:  grill-with-docs → [prototype?] → to-spec → to-tickets
            → implement(+tdd) / implement-spec → code-review → [pr] → retro

On-ramps:   triage | diagnosing-bugs | wayfinder
Health:     improve-codebase-architecture  →  生成 idea  →  回主流程
Vocab:      domain-modeling | codebase-design(+DEEPENING/DESIGN-IT-TWICE)
```

OpenSpec 重映射：

| Matt | OpenSpec SDD |
|------|----------------|
| grill-with-docs | Phase 0（增强：Intent Pre-Pass、QAS、专家边界） |
| to-spec / to-tickets | Phase 1（包进 `/opsx-propose`；契约=`execution-contract.md`） |
| （无） | **Phase 2 QC**（OpenSpec 独有硬门禁） |
| implement + tdd | Phase 3（+ Pass-state / WIP=1 / 三层 DoD / W0 L3） |
| code-review（双轴） | Phase 4（**三轴** + 测试质量显式处置） |
| （弱/无） | **Phase 5 archive + sync** |
| improve-codebase-architecture | **独立流程**（已接线）→ 选候选后 Phase 0→1 |
| diagnosing-bugs | **独立流程**（已接线）→ 修回流 Phase 3 |
| wayfinder | 稳定性护栏「挂载」+ sdd 口头建议；**无独立流程专节** |
| ask-matt | 被 `/sdd` / `/workflow-conductor` 替代（有意） |

```mermaid
flowchart TB
  subgraph mattMain [Matt_main_flow]
    G[grill_with_docs]
    P[prototype_optional]
    S[to_spec]
    T[to_tickets]
    I[implement_or_implement_spec]
    R[code_review]
    PR[pr_body]
    Retro[retro]
    G --> P --> S --> T --> I --> R --> PR --> Retro
  end

  subgraph openspec [OpenSpec_SDD]
    P0[Phase0_Align]
    P1[Phase1_Propose]
    P2[Phase2_QC]
    P3[Phase3_Apply]
    P4[Phase4_Review]
    P5[Phase5_Archive]
    P0 --> P1 --> P2 --> P3 --> P4 --> P5
  end

  subgraph health [Codebase_health]
    ICA[improve_codebase_architecture]
    ICA --> P0
  end

  subgraph thin [Thin_or_missing_in_WORKFLOW]
    WF[wayfinder]
    HO[handoff_vs_workpad]
    PB[phase_boundaries]
    WF -.-> P0
    WF -.-> P1
  end
```

---

## 3. 全量技能矩阵

图例：**直接引入** = 几乎可原样挂进 WORKFLOW；**改编引入** = 要改接线/语义；**参考不引入** = 读思想即可；**跳过** = 与现有机制冲突或价值低；**已接线** = 保持。

### 3.1 主流程（已吸收）

| 技能 | 内嵌? | WORKFLOW/sdd? | 建议 | 说明 |
|------|-------|---------------|------|------|
| grill-with-docs | 是 | Phase 0 | **已接线** | 本仓版含 Intent Pre-Pass，强于上游裸 grill |
| domain-modeling | 是 | Phase 0 | **已接线** | 词表=CONTEXT.md（上游 GLOSSARY.md） |
| research | 是 | Phase 1 | **已接线** | |
| codebase-design | 是 | Phase 1 | **已接线** | 含 DEEPENING / DESIGN-IT-TWICE；WORKFLOW 正文未点名 companion 文件 |
| to-spec | 是 | Phase 1 | **已接线** | 经 opsx-propose 包装 |
| to-tickets | 是 | Phase 1 | **已接线** | 输出契约票 + blocking；已含 W0 纪律（本仓增强） |
| tdd | 是 | Phase 3 | **已接线** | |
| implement | 是 | Phase 3 | **已接线 / 勿回退** | Matt 版末尾自跑 code-review+commit；OpenSpec **必须**拆到 Phase 4 + 用户显式 commit |
| code-review | 是 | Phase 4 | **已接线 / 勿回退** | 已升三轴；勿退回双轴 |
| grilling | 是 | 间接 | **已接线** | 原语；勿单独当用户入口 |

### 3.2 独立流程 / 健康

| 技能 | 内嵌? | WORKFLOW/sdd? | 建议 | 说明 |
|------|-------|---------------|------|------|
| improve-codebase-architecture | 是 | 独立流程 + sdd 类型 C + config.independent | **已接线；可加深** | 见 §4 |
| diagnosing-bugs | 是 | 独立流程 + Phase 4 | **已接线** | 后事分析→架构体检已写明 |
| prototype | 是 | Phase 0 ungrillable；config **未**列入 skills | **改编引入** | 补进 `config.yaml` skills（alignment 或 independent），避免 preflight 盲区 |
| wayfinder | 是 | AGENTS 挂载 + grill/sdd「建议」；无独立流程专节 | **改编引入（高优先）** | 见 §5.1 |
| handoff | 是 | AGENTS「跨会话交接」；与「干净交接」易混 | **改编引入（高优先）** | 见 §5.2 |

### 3.3 上游有、流水线内嵌/本地缺失或未接线

| 技能/概念 | 上游 | 本地 Cursor | openspec 内嵌 | 建议 | 说明 |
|-----------|------|-------------|---------------|------|------|
| **retro** | engineering/ | 无 | 无 | **改编引入** | 改 agent **环境**（导航指针、自动检查、CODING_STANDARDS、工具经济），不是改业务代码。可挂 Phase 5 后或失败 session 的 advisory 步骤；与你们「Review→检查晋升」习惯同向 |
| **implement-spec** | engineering/ | 无 | 无 | **参考 / 有条件引入** | 整 spec 一张 integration branch + 并行 implementer worktree + frontier。与 WIP=1 / Maker≠Checker 张力大；若引入须降级为「可选并行编排模式」且 **禁止** implementer 自签 verified |
| **pr** | engineering/ | 无 | 无 | **直接引入（轻）** | PR body 模板：Summary 可视化 / Evidence before-after / Merge Danger（one-way vs two-way + blast radius）。可挂 Phase 4 出口或用户要求开 PR 时；不替代 triage |
| ask-matt + PHASE-BOUNDARIES | engineering/ | 有 ask-matt | 无（有意） | **参考：引入 phase-boundaries 思想** | 路由继续由 sdd 承担；把 Continue→clear→handoff→subagent→compact 决策树写进 WORKFLOW/sdd 会话卫生（文档，不必新 skill 目录） |
| software-factory | in-progress | 无 | 无 | **参考不引入** | 设计「工厂」词汇（Task/Run/Runner/Orchestrator）；对本仓蜂群/控制面有启发，但 skill 未稳定，且与产品域重叠需另研 |
| teach / wait-what / to-questionnaire | productivity | 无（wait-what 等） | 无 | **跳过**（wait-what 可选用） | wait-what=重述上一句；价值低。to-questionnaire=问别人填表，非本仓主路径 |

### 3.4 有意排除、但本地 Cursor 已有

| 技能 | UPSTREAM 态度 | Cursor skills | 建议 | 说明 |
|------|---------------|---------------|------|------|
| triage | 未内嵌 | **有** | **按需解禁** | 外来 bug/PR → agent-ready brief。本仓若主要用 OpenSpec change 而非 GitHub Issues 队列，优先级中低；一旦外部 PR/issue 变多，应写入独立流程并配置 labels |
| wizard | 未内嵌 | **有** | **改编引入到 blocked** | 人类才能做的密钥/控制台步骤；与 WORKFLOW `blocked` 三段式 brief 天然契合：缺凭证时生成 wizard 而非空转 |
| grill-me | 未内嵌 | **有** | **跳过（仓内）** | 无工作目录才用；仓内一律 grill-with-docs |
| ask-matt | 未内嵌 | **有** | **跳过接线** | 与 sdd 功能重叠；可保留给人查阅「Matt 地图」 |

### 3.5 本仓 / Cursor 自研（非 Matt，列全以免混淆）

`sdd`、`workflow-conductor`、`openspec-*`、`opsx-*`、`plan-qc`、`codegraph`、`rea`、`zhi` 等 —— **不属于 Matt 引入范围**；它们是流水线外壳。

---

## 4. 架构重组链（improve-codebase-architecture）深挖

### 4.1 已有接线（做得对）

**Source**：`WORKFLOW.md`「独立流程 · 架构健康检查」；`AGENTS.md` GA；`openspec/config.yaml` `skills.independent`；`sdd` 类型 C。

```text
① hot spot / 用户指定
② 有机探索 + deletion test
③ HTML 报告（$TMPDIR）
④ 用户选候选 → Phase 0 grilling
⑤ 新 change → Phase 1 …
```

这与 Matt ask-matt「Codebase health」定位一致：**体检生成 idea，不直接改代码**。

### 4.2 相对 Matt skill 正文仍薄的点

| Matt skill 要求 | 流水线现状 | 引入建议 |
|-----------------|------------|----------|
| 选中后跑 `/grilling` + `/domain-modeling`；拒绝可写 ADR | WORKFLOW 写「Phase 0 product-manager 细化」——等价但未点名 ADR offer / CONTEXT 即时更新纪律 | **改编**：在独立流程步骤 ④ 显式引用 improve-codebase-architecture §3 grilling loop |
| 多接口探索 → codebase-design **DESIGN-IT-TWICE** | 技能内有文件；架构路径未点名 | **改编**：候选为 Strong 且 seam 形状不清时强制 design-it-twice |
| 加深时按 **DEEPENING** 四类依赖分类 + replace-don't-layer | Phase 1 可用 codebase-design，但架构路径未强制打开 DEEPENING | **改编**：Phase 0/1 架构类 change 的 task brief 必读 DEEPENING.md |
| HTML 报告不进仓 | 已遵循 | 保持；若要留档，另存 `docs/architecture-reviews/`（可选，非必须） |
| Recommendation strength + Top recommendation | HTML-REPORT 已有 | 保持 |
| 与 ADR 冲突仅在摩擦够大时 reopen | skill 有；WORKFLOW 未写 | **改编**：独立流程加一句 ADR conflict 规则 |

### 4.3 与 OpenSpec 硬门禁的衔接（必须保留）

架构加深若跨 seam / 新基础设施：

- Phase 1 契约须有 **W0 且 DoD=L3**（已有）；
- 不得用「HTML 报告 Strong」绕过 Phase 2 QC；
- 实现者不得因「自己跑过 deepen」自填 `verified`。

**Claim**：架构体检产出应视为 **Phase 0 输入**，不是 Phase 3 许可证。  
**Source**：`AGENTS.md` 硬门禁；improve-codebase-architecture SKILL「Do NOT propose interfaces yet」。

---

## 5. 高价值缺口（建议优先引入的「内容」，非立刻改代码）

### 5.1 wayfinder → 独立流程专节（改编 · P0）

**问题**：技能已内嵌，但只有「建议 wayfinder」，没有像架构体检那样的操作专节；大雾变更容易被硬塞进 Phase 0 单 session grill。

**可引入内容**（来自 wayfinder SKILL）：

- Destination / Decisions so far / Not yet specified / Out of scope；
- ticket 类型：research / prototype / grilling / task；
- **fog of war** 纪律：说不清的不预先切票；
- 路清后 **handoff 到 to-spec / Phase 1**，禁止 map 直跳 implement。

**落地形状（未来 change）**：`WORKFLOW.md` 新增「独立流程 · Wayfinding」；`config.yaml` `skills.independent` 增加 `wayfinder`；sdd 类型表可加「F. 大雾规划」。

### 5.2 handoff vs 干净交接（改编 · P0）

| 机制 | 载体 | 适用 |
|------|------|------|
| OpenSpec **干净交接** | change `workpad.md`（resume / 证据 / 风险 / 下一步） | 同一流水线内 ticket/attempt 续跑 |
| Matt **`/handoff`** | `$TMPDIR` 便携 markdown + suggested skills | 换 harness、换目录、交给同事、prototype 旁路、mid-phase fork |

**可引入内容**：在 WORKFLOW「稳定性护栏」写清二分法，避免 agent 把 workpad 丢进 temp 或把 handoff 当唯一台账。

### 5.3 phase-boundaries 决策树（参考 → 文档引入 · P0）

**Source**：`ask-matt/PHASE-BOUNDARIES.md`（本地已有）。

五选项有序：Continue → clear → handoff → subagent → compact（compact 是默认落点不是首选）。  
与 smart zone（~150k）配合。

OpenSpec 已有阶段进入协议与预算，但**缺「会话内阶段边界」**这棵树。建议未来写入 `WORKFLOW.md` 或 `sdd` 的「Context hygiene」小节，**不必**新建 skill。

### 5.4 retro（改编 · P1）

**可引入内容**：

- 改环境不改业务：Navigation pointer、Automated checks、Coding standards（机械→lint；判断→CODING_STANDARDS）、Tool economy、No-ops、Information access；
- Implementation vs Review 的 context pressure 分工（标准应由 reviewer 侧施加）。

与本仓「Phase 4 同类问题≥2 → 晋升可执行检查」**同向**；retro 可提供 **session 级触发** 的操作手册。  
注意：本仓审查标准散落在 AGENTS/门禁脚本，引入时要对齐落点，避免再造平行 CODING_STANDARDS 而不接线。

### 5.5 pr 模板（直接 · P1）

Summary 用最小可视化；Evidence before/after；Merge Danger（one-way/two-way + blast radius）。  
对「难回退决策须候选+可逆性」文化是自然语言补强，适合 PR 出口，不进门禁 fatal。

### 5.6 implement-spec（参考 / 谨慎 · P2）

并行 worktree + frontier 对大 change 有吞吐吸引力，但与：

- WIP=1（同 change 至多一票 in-progress）；
- Maker≠Checker；
- 证据进 workpad  

冲突。若引入，建议约束为：**单 integration branch 编排器** + 每个 worktree 仍遵守 pass-state；`verified` 仍仅 QC/Review 可写。短期更稳妥是保持 `/opsx-apply` 串行 WIP=1。

### 5.7 triage / wizard（按需 · P2）

- **triage**：外部 issue/PR 量大时解禁；AGENT-BRIEF + `.out-of-scope/` KB 可参考。
- **wizard**：`blocked` 出口缺人机步骤时生成 `template.sh` 式向导；与三段式 brief 联动。

### 5.8 software-factory（仅参考）

Task / Trigger / Run / Runner / Ticket tracker / Orchestrator 词汇，对设计「多 agent 交付工厂」有用；对本仓产品蜂群是另一条研究线，**不要**塞进 SDD 六阶段。

---

## 6. 明确不要引入或不要回退的点

| 项 | 原因 |
|----|------|
| 用 ask-matt 替换 sdd | 路由已由专家配对 + 阶段门禁承担 |
| 让 implement 结束时自跑 code-review 并 commit | 破坏裁判不修 / 用户显式 commit |
| 把 code-review 退回双轴 | 丢失 Architecture & Risk |
| 跳过 Phase 2 以「Matt 没有 QC」为由 | OpenSpec 核心差异化 |
| 全量同步技能正文到规则层乱改 | UPSTREAM 纪律：技能库保持上游快照；规则写在 WORKFLOW/AGENTS |
| teach / to-questionnaire 作默认入口 | 偏离交付主路径 |
| 把 HTML 架构报告当完成证据 | 无 L3 / 无 pass-state |

---

## 7. 推荐引入优先级（仍属调研建议，非已排期 change）

| 优先级 | 项 | 形态 | 预期收益 |
|--------|----|------|----------|
| P0 | wayfinder 独立流程专节 + config.independent | 改 WORKFLOW/AGENTS/config | 大雾变更不再误塞单次 grill |
| P0 | handoff vs workpad 二分法 | 改 WORKFLOW 稳定性护栏 | 消除交接双源 |
| P0 | phase-boundaries 会话卫生树 | 文档并入 WORKFLOW/sdd | 降低 smart-zone 误 compact |
| P0 | 架构路径强制 DEEPENING + DESIGN-IT-TWICE 触发条件 | 改独立流程步骤 | 加深候选可执行、可测 |
| P1 | 同步评估内嵌技能库（08-22 → 新 zh-CN/上游） | UPSTREAM 刷新 change | 减少技能正文漂移 |
| P1 | retro 作为 Phase 5/失败后 advisory | 新 skill 内嵌 + 挂载点 | 环境复利，对齐检查晋升 |
| P1 | pr body 模板 | 轻量 skill 或写作规范节 | PR 质量与门禁叙事一致 |
| P1 | prototype 写入 config.skills | config | preflight 完整 |
| P2 | wizard ↔ blocked | 挂载说明 | 人机阻塞可操作 |
| P2 | triage（若外部队列变主表面） | 独立流程 | inbox → agent-ready |
| P2 | implement-spec 可选模式 | 高冲突，需专 change | 吞吐 vs harness |
| — | software-factory | 另开产品/平台研究 | 非 SDD 流水线项 |

---

## 8. 若下一步开 change，建议切片（预告，本次不执行）

1. **docs-only 已完成**：本文。  
2. 未来 `sdd-matt-onramp-hardening`（示意名）：只动规则层挂载（wayfinder 专节、handoff 二分、phase-boundaries、架构 DEEPENING 触发、config.skills）——**不**改业务代码。  
3. 可选 `sdd-matt-skill-sync`：按 UPSTREAM 流程刷新内嵌 19 + 评估加入 retro/pr。  
4. 可选 `sdd-matt-parallel-implement`：仅当明确要挑战 WIP=1 时再提案 implement-spec 适配。

---

## 9. 来源索引（claims 可回查）

1. `https://github.com/mattpocock/skills` — engineering README、ask-matt、improve-codebase-architecture、wayfinder、retro、implement-spec、pr、triage、wizard、software-factory、DEEPENING  
2. `~/.cursor/openspec-workflow/WORKFLOW.md` — 阶段进入协议、独立流程（架构/调试）、稳定性护栏  
3. `~/.cursor/openspec-workflow/AGENTS.md` — 技能清单、GA、路由  
4. `~/.cursor/openspec-workflow/.opencode/skills/UPSTREAM.md` — 内嵌快照 `9fb0161` @ 2026-08-22、未内嵌列表  
5. 本仓 `openspec/config.yaml` — `skills.independent: [improve-codebase-architecture]`  
6. `~/.cursor/skills/sdd/SKILL.md` — 类型 C 架构体检、wayfinder 建议  
7. `~/.cursor/skills/ask-matt/PHASE-BOUNDARIES.md` — 五选项决策树  
8. GitHub commits：mattpocock/skills tip 2026-10-31；vinvcn fork tip 2026-10-28  

---

## 10. 阶段结果（SDD 汇报槽）

- **完成**：调研交付（用户选择 A+2），无流水线规则修改  
- **产物路径**：`docs/research/matt-pocock-skills-pipeline-adoption.md`  
- **裁决**：N/A（非 QC/Review 门禁）  
- **建议下一命令**：若要落地 P0 —— `/sdd` 开类型 A change（规则层 hardening）；若只要消化报告 —— 暂停  
