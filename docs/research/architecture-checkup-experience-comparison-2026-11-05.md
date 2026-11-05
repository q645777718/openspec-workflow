# 架构体检体验对比报告（旧规则 vs 新规则）

> **日期**：2026-11-05  
> **权威源**：Gitee `openspec-workflow` @ `e897a95`（change `matt-onramp-hardening`）  
> **对照基线**：上一提交 `a646bab` 的 WORKFLOW / AGENTS / config  
> **实测仓库**：本规则集仓库（热点范围，非全库）  
> **HTML 产物**（temp，不进仓）：`/var/folders/zr/2y3pdftn5_sbgzwg_qv2rds00000gn/T/architecture-review-20261105-102835.html`

---

## 0. 一句话结论

旧规则下，架构体检是 **「扫热点 → HTML → 丢进 Phase 0」五步捷径**；新规则把它扩成 **①–⑦ 可执行加深链**：范围纪律、deletion test、ADR callout、grilling/CONTEXT/ADR 闭环、DESIGN-IT-TWICE、DEEPENING 四类依赖、W0/QC 不可跳过。  

**体检前端（探索+HTML）体验几乎不变**；**可感知提升集中在人选之后**——建议从「看起来合理」变成「能按依赖类别设计、可测、可进契约」。

本次实测按**新规则**跑完探索+HTML，并对照旧规则做了「若停在旧出口会缺什么」的差距表。

---

## 1. 规则层 diff（体验相关）

### 1.1 WORKFLOW「架构健康检查」

| 维度 | 旧（`a646bab`） | 新（`e897a95`） |
|------|-----------------|-----------------|
| 标题 | 架构健康检查 | 架构健康检查（**重点**） |
| 范围 | 未写死；步骤写「git log 热点」 | **显式 YAGNI**：默认热点/点名；**禁止默认全库** |
| 步骤数 | ①–⑤ | ①–⑦ |
| 人选后 | 「进 Phase 0 grilling」一笔 | **⑤ 强制闭环**：CONTEXT 即时更新、拒绝→ADR、ADR conflict 阈值、DESIGN-IT-TWICE 触发 |
| Phase 1 | 「新 change → Phase 1」 | **⑥ 强制 DEEPENING brief**：四类依赖、假/真 seam、replace-don't-layer、跨 seam→W0 L3 |
| 完成语义 | 未强调 | **⑦ HTML/候选 ≠ 完成证据，不得跳 QC** |
| 技能依赖 | 仅 `improve-codebase-architecture` | 显式挂 `grilling` / `domain-modeling` / `codebase-design`（DEEPENING + DESIGN-IT-TWICE） |
| Agent | orchestrator → PM | orchestrator → PM → **architect（加深设计）** |

### 1.2 AGENTS / 路由 / 入口

| 项 | 旧 | 新 |
|----|----|----|
| Architecture Health 段 | 扫描+HTML → Phase 0 | 补 DEEPENING / design-it-twice / 禁止默认全库；指向 WORKFLOW 专节 |
| 路由 `Architecture debt` | → Phase 0 | → Phase 0（**含 DEEPENING 纪律**） |
| `/sdd` 类型 C | 架构体检 | 架构体检 + **默认热点/禁止全库** |
| `/sdd` 旁路说明 | 一句话 | 选中后强制 DEEPENING / design-it-twice |
| config `skills.independent` | 仅 `improve-codebase-architecture` | + wayfinder / triage / wizard（体检旁路生态） |

### 1.3 技能正文

`improve-codebase-architecture` **SKILL.md 未改**（仍含 Explore / HTML / Grilling loop）。  
变化在于：**流水线操作层以前没强制执行 skill §3 与 DEEPENING**；现在 WORKFLOW ⑤⑥ 把它们写成阶段义务。

---

## 2. 体验剧本对比（同一用户意图）

用户说：`/sdd` → 类型 C 架构体检。

### 2.1 旧体验路径

```text
划热点 → 探索 → HTML → 「选哪个？」→ Phase 0 普通 grill
  → proposal/tickets →（可能）直接谈 interface
```

**用户感受**：

- 很快拿到可视化候选（好）。  
- 选完后像普通需求访谈；**不一定**被要求标依赖类别或双方案。  
- 容易把 HTML 里的 Solution 误当成可施工设计。  
- 全库扫没有明文禁止，agent 可能「好心」扩范围。

### 2.2 新体验路径

```text
① 强制问范围（点名 / 热点；拒绝默默全库）
② 探索 + deletion test 用语钉死
③ HTML（+ ADR callout 槽位）
④ 人选；仍禁止最终 interface
⑤ Phase 0：CONTEXT/ADR/拒绝归档/DESIGN-IT-TWICE（条件触发）
⑥ Phase 1 brief：DEEPENING 四类 + seam 纪律 + replace-don't-layer + W0?
⑦ 进 QC…… HTML 不能当完成证明
```

**用户感受**：

- 前端仍快（HTML 形态同 skill）。  
- 人选后问题更「架构」：依赖落哪类、要不要第二个 adapter、测放在哪条 interface。  
- Strong 且形状不清时会多一轮双方案，变慢但少赌错 seam。  
- 明确知道：体检结束 ≠ change 完成。

---

## 3. 实测（新规则 · 本仓库热点）

### 3.1 范围选择（新①）

| 输入 | 处置 |
|------|------|
| 用户未点名子系统 | 用 `git log` 热点：`WORKFLOW.md` / `AGENTS.md` / `scripts/verify.py` / `invariants.json` / skills 挂载 |
| 全库？ | **未做**（遵守新规则禁止默认全库） |

### 3.2 探索产物（新②–③）

生成 HTML（已 `open`）：

`/var/folders/zr/2y3pdftn5_sbgzwg_qv2rds00000gn/T/architecture-review-20261105-102835.html`

| # | 候选 | 强度 | DEEPENING 初判 | deletion test | ADR |
|---|------|------|----------------|---------------|-----|
| 1 | Unify skill inventory（AGENTS / dirs / config mounts / verify） | **Strong** | in-process（FS local-substitutable） | concentrates | 软冲突 ADR-0003：保持 AGENTS 权威，勿另立第二定义点 |
| 2 | Mechanize preflight → `verify.py preflight` | **Strong** | local-substitutable | concentrates | 无 |
| 3 | verify = criterion runner + adapters | Worth exploring | in-process | 仅当真缩小外部 interface | 无 |
| 4 | 折叠 WORKFLOW 阶段进入协议重复段 | Worth exploring | in-process（文档 module） | concentrates | 无 |

**Top recommendation**：Candidate 1，紧接 Candidate 2。  
理由：`matt-onramp` / delivery-chain 反复改技能计数；experts 已有 count↔files 深 seam，skills 仍 phrase+hash；config mounts(~19) vs 技能目录(29) 是可证 friction。

### 3.3 旧规则下同一次实测会少什么

若仍按旧 ①–⑤ 收尾，本次 HTML **仍可生成**（前端同分）。但出口清单会停在：

| 新规则要求 | 旧规则是否覆盖 | 实测缺口 |
|------------|----------------|----------|
| 禁止默认全库 | 否（仅习惯） | 无硬约束 |
| 人选后禁止最终 interface | skill 有、WORKFLOW 未钉 | 易在 Phase 0 直接画 API |
| CONTEXT/ADR 即时闭环 | 否 | 拒绝理由可能丢失 |
| DESIGN-IT-TWICE 触发 | 否 | Candidate 1 有 ≥2 形状（inventory 权威放哪）时不会强制双方案 |
| DEEPENING 四类标注 | 否 | 表中「初判」列在旧流程**不是义务** |
| replace-don't-layer | 否 | 可能叠加测而非替换 |
| HTML ≠ QC 完成 | 未写明 | 有「报告已出≈做完」风险 |

**体验分（主观，10 分制）**：

| 环节 | 旧 | 新 | 说明 |
|------|----|----|------|
| 发现短缺（热点内） | 6 | 6 | 同一 skill 探索引擎 |
| 建议可视化 | 7 | 7–8 | HTML 同构；新规则多 ADR callout 槽 |
| 建议可落地性 | 4 | **7** | DEEPENING + 双方案 + W0 |
| 与门禁衔接 | 5 | **8** | ⑦ 明示不得跳 QC |
| 防范围膨胀 | 4 | **8** | 禁止默认全库 |
| **综合（架构体检全链路）** | **~5** | **~7.5** | 增益在后半段 |

---

## 4. 「架构体验」前后对照（产品语言）

### 以前像什么

- 一次 **架构灵感看板**：好看、可讨论。  
- 落地靠 Phase 0/1 **自觉**；纪律在 skill 正文里，流水线不检查。  
- 成功标准模糊：「出了报告」。

### 现在像什么

- 同一块看板，加上 **加深施工许可证检查表**：  
  范围合法 → 人选 → grill/ADR →（必要）双方案 → DEEPENING 分类 → 契约/W0 → QC。  
- 成功标准清晰：「候选进入可测的加深设计，且仍过门禁」。

### 没有变成什么

- 不是全库自动审计器。  
- 不是一键重构。  
- 不是跳过 OpenSpec QC 的绿色通道。

---

## 5. 建议你怎么「试用」后半段（未在本次执行）

本次在 ④ 停下（符合 skill：先问 Which to explore）。若续测完整新体验，推荐：

1. 选 **Candidate 1**（Strong）。  
2. Phase 0：问 inventory 权威是否仍仅 AGENTS（ADR-0003）；若出现「YAML 第二真相」选项 → **DESIGN-IT-TWICE**。  
3. Phase 1 brief：标注 **in-process + FS local-substitutable**；测试策略 replace-don't-layer。  
4. 评估是否跨 seam → 本候选偏规则/脚本，W0 可能 N/A + 理由。  
5. 照常 QC——用新⑦核对「没有只交 HTML」。

---

## 6. 附件与复算

| 产物 | 路径 |
|------|------|
| 本报告 | `docs/research/architecture-checkup-experience-comparison-2026-11-05.md` |
| 实测 HTML | `$TMPDIR/architecture-review-20261105-102835.html` |
| 规则旧版 | `git show a646bab:WORKFLOW.md`（独立流程·架构健康检查） |
| 规则新版 | `WORKFLOW.md` L770–799（①–⑦） |
| 调研前情 | `docs/research/matt-pocock-skills-pipeline-adoption.md` |

---

## 7. 总结表

| 问题 | 答案 |
|------|------|
| 新规则有没有改「架构体验」？ | **有，主要改人选之后的加深体验** |
| 探索+HTML 变强了吗？ | **基本持平**（同一 skill） |
| 最大体感差 | 范围纪律 + DEEPENING/双方案/ADR 闭环 + 禁止把报告当完工 |
| 本次实测证明了什么？ | 新①–③可跑通；候选可带依赖初判与 ADR 警告；旧流程会在这些点上「合法地省略」 |
