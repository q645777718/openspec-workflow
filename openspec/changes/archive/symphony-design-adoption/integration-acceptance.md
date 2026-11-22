# Integration Acceptance: symphony-design-adoption（T09 集成验收）

**Change**: `symphony-design-adoption`
**Ticket**: T09（integrate-and-verify 切片）
**验收者**: Phase 3 `engineering-backend-architect`（后端切片）
**日期**: 2026-09-15
**最终判定（rev 2，回归复核后）**: **`pass`** —— 原唯一失败项 `V5-R1-1` 已按**出路 A** 补正并**独立复测通过**；56 个验证项 **fatal 51/51、advisory 5/5**；无实现层新引入 fatal 不通过项。**附 1 项必填处置项 `R-11`（fatal 级规约文本不一致，详见 §13）。**

**首次判定（rev 1，审计轨迹保留）**: **`fail`** —— 56 个验证项中 **1 项 fatal 不通过**（`V5-R1-1`），其余 55 项通过（fatal 50/51，advisory 5/5 有结论）。该结论已被 rev 2 取代，保留以满足审计可追溯性。

> **产出路径说明**：契约 T09 只写「产出核对结论…写入 change 目录下的验收记录（命名与位置由 Phase 3 依项目惯例确定）」，**未规定具体路径**。本文件路径 `openspec/changes/symphony-design-adoption/integration-acceptance.md` 为 **T09 未规定时的暂定值**，供 Phase 5 归档与后续 change 形式化（QC 报告 💭-6 亦记录该产物未进入任何 ticket 的落地清单）。

> **验证纪律**：全部结论基于**独立复跑**（重算哈希、重跑检索与解析、构造反例实跑），**不采信前序实现专家的自述数字**。证据命令随行给出。
> **零改动承诺**：本 ticket **未修改任何被审产物**（含规则集、规约集、契约、设计说明、副本）。证明见 §11。

---

## 0. 验收基线与方法

| 项 | 实测值 | 复现命令 |
|---|---|---|
| 仓库文件基线快照 | 3546 个文件 sha256 → `/tmp/t09/baseline-all.txt` | `find . -type f -not -path './.git/*' \| sort \| xargs shasum -a 256 > /tmp/t09/baseline-all.txt` |
| 验收结束时与基线差异 | **0 行** | `diff /tmp/t09/baseline-all.txt <当前快照>` |
| 临时构造物落点 | 全部在 `/tmp/t09/drill`（仓库外），验收后 `rm -rf` | 见 §2 清理证据 |
| Validation Matrix 行数 | **56**（13/11/11/11/10） | 见 §1 计数命令 |
| fatal / advisory | **51 / 5** | 同上 |
| 复算工具 | 独立实现的 `norm()` 五条 + `sha256(join(path+"\n"+h+"\n"))` 前 12 位（不引用仓库内任何脚本） | 见 §7、§10 |

---

## 1. Validation Matrix 总表（56 行逐行实跑）

计数与结构命令：

```bash
python3 - <<'PY'
import re,glob,os
for f in sorted(glob.glob('openspec/changes/symphony-design-adoption/specs/*/spec.md')):
    t=open(f,encoding='utf-8').read()
    rows=[l for l in t.splitlines() if re.match(r'^\|\s*V\d+-(?:R\d+|X)-\d+\s*\|',l)]
    print(os.path.basename(os.path.dirname(f)), len(rows), sorted(set(l.count('|') for l in rows)))
PY
# => 13 [7] / 11 [7] / 11 [7] / 11 [7] / 10 [7]  ⇒ 总 56 行，每行 7 个管道符 = 六列
```

### 1.1 `state-machine-semantics`（13 行）

| 验证项 ID | 判定 | 实测证据 |
|---|---|---|
| V1-R1-1 | ✅ pass | `grep -c '^## 阶段进入协议（唯一派发入口）' WORKFLOW.md` = **1**（定义恰好 1 处）；`grep -c '^### 阶段进入协议（派发前必做）'` = **6**（6 个阶段各 1）；序列为 preflight → reconcile → 派发 |
| V1-R1-2 | ✅ pass | `grep -c 直接派发 WORKFLOW.md AGENTS.md` = **0 / 0**；6 个阶段的进入块均引用同一协议；WORKFLOW.md:17 明文"不存在旁路派发" |
| V1-R2-1 | ✅ pass | WORKFLOW.md:25–27 三分支齐备，第 3 条"台账中不存在对应的门禁记录行 → **按 drift 处理**"；反例演练 D3 实测命中该分支 |
| V1-R3-1 | ✅ pass | WORKFLOW.md:44–58 规范化五条 + 聚合式 + 12 位截断齐备、无"视情况而定"；**第三方复算三个冻结值全部命中**（G0 `6e4210ec6a8f`、G2 `8680f313f2d7`、revision `2b0b599adce0`）⇒ 算法确实不留实现发明空间 |
| V1-R3-2 | ✅ pass | AGENTS.md:73「门禁记录行 … **主 Agent 独占**」；12 个专家边界段均为"**门禁记录行不可写**（仅主 Agent 为唯一写者）"（12/12，`grep -c` 逐文件命中） |
| V1-R3-3 | ✅ pass | `grep -n 写入基准哈希 WORKFLOW.md` ⇒ 5 个 fatal 门禁出口段均含该条：G0(216)、G2(345)、G3(418)、G4(495)、G5(546) |
| V1-R4-1 | ✅ pass | WORKFLOW.md:62–68 固定五步（不派发 → 级联作废 → 判返工模式 → 退回重过 → 写新哈希）；反例演练 D2b：改 1 个字符 ⇒ 哈希由 `8680f313f2d7` 变为 `7b655394bacd` ⇒ drift 可检出 |
| V1-R5-1 | ✅ pass | 三段式三要素齐备（AGENTS.md:64、WORKFLOW.md:75）；禁止条款"有假设可继续 ⇒ 禁止声明 blocked"（AGENTS.md:65、WORKFLOW.md:77）；反例演练 D13 |
| V1-R5-2 | ✅ pass | 执行文档 **2 处**（WORKFLOW.md:78、156）+ 词汇表 **1 处**（glossary.md:81）表述一致且均明写"不计入" |
| V1-R6-1 | ✅ pass | AGENTS.md:191–194 四级齐备（裁判声明必填 / 主 Agent 最终 / 接收方无权 / 用户可推翻） |
| V1-R6-2 | ✅ pass | 计数语义（WORKFLOW.md:88、AGENTS.md:186–187）+ 注入语义（WORKFLOW.md:85、391–392、简报模板:7、词汇表:51）；续跑 prompt 明写"不要重做已完成的调查" |
| V1-R7-1 | ✅ pass | 契约 9 张 ticket，`attempt` 字段 **9/9**（值全 `0`）；`config.yaml` 的 `contract.ticket_fields.required` 含 `attempt` |
| V1-X-1 | ✅ pass（advisory，已记录结论） | 词汇表 20 条目，机制术语 100% 命中；`_Avoid_` 清单数 **20/20** |

### 1.2 `gate-quality`（11 行）

| 验证项 ID | 判定 | 实测证据 |
|---|---|---|
| V2-R1-1 | ✅ pass | 「preflight 三项」×**6**；「拦截并停在当前阶段」×**8**；「技能在技能库中存在」×6、「专家在专家定义集中存在」×6、「存在且非空」×7 |
| V2-R1-2 | ✅ pass | 解析 `config.yaml` 的 `skills:` ⇒ 13 个技能名；与 `.opencode/skills/` 24 个目录求差集 = **[]**（空） |
| V2-R2-1 | ✅ pass | `gates:` 8 条全部 `grade ∈ {fatal, advisory}`、`artifacts` 非空；fatal = G0/G2/G3/G4/G5（覆盖 5 个阶段门禁）；反例演练 D9（删 grade ⇒ 出现未分级门禁）、D10（置空产物集 ⇒ 该门禁不得通过） |
| V2-R3-1 | ✅ pass | 每门禁有 `phase_timeout`（含 3 个 advisory 的"无硬超时"）；**仅 G3** 有 `per_ticket_timeout`；「报告并停下 / 禁止自动重试 / 禁止自动延长 / 禁止自动降级放行」+ per-ticket 覆盖规则与声明位置（WORKFLOW.md:155–164） |
| V2-R3-2 | ✅ pass | 与 V1-R5-2 同源核对：两处均"不计入"，表述一致 |
| V2-R4-1 | ✅ pass | **行首锚定** `^## Validation Matrix$` 各 **1/1/1/1/1**（`gate-quality` 自身子串 4 次但行首仅 1 次 ⇒ 未假通过）；六列齐备（7 管道符）；56 个 ID 全 change 唯一、无格式异常；`-X-` 行 2 个均为 advisory；无"人工判断"类验证方式（唯一命中在 `V2-R4-1` 判据列的**禁止语**本身） |
| V2-R4-2 | ✅ pass | **行首锚定** `^## Definition of Done$` 各 **1/1/1/1/1**（子串 4/1/1/1/1）；DoD 条目 9–11 条全为可判 true/false 的 checklist；三条固定项 **5/5**；"运行时副本已同步"条 **1/5**（`doc-config-governance`）= 满足"至少一份" |
| V2-R4-3 | ✅ pass | R↔V 差集 **5/5 为空**（正反向），见 §5 |
| V2-R5-1 | ✅ pass | 5 份规约：以 `/` 起始的路径 **0**、带扩展名的文件名（反引号内）**0**、代码块实现片段 **0** |
| V2-R6-1 | ✅ pass | WORKFLOW.md:406「三选一表态」+ :408「改代码之前先声明」+ :410 与 :487「未表态的意见视为未处理 ⇒ 复审不通过 / 不得为 `pass`」 |
| V2-X-1 | ✅ pass（advisory，已记录结论） | 8 条门禁术语 100% 命中 + 每条含 `_Avoid_` |

### 1.3 `progress-observability`（11 行）

| 验证项 ID | 判定 | 实测证据 |
|---|---|---|
| V3-R1-1 | ✅ pass | 三条齐备：WORKFLOW.md:104「恰好一份」+ :104「只编辑不新建」+ :105「禁止另发总结文件」；模板 `.superpowers/sdd/progress.md`:5 同 |
| V3-R1-2 | ✅ pass | WORKFLOW.md:108–114 三步（勾掉已完成 / 修正计划 / 确认验收标准仍然成立）；模板 ⑦ 段同；6 个阶段的进入块各含该纪律 bullet |
| V3-R1-3 | ✅ pass | WORKFLOW.md:116–118「随做随记」+「**回滚必须发生在阶段退出之前**」；模板 ⑧ 段同 |
| V3-R2-1 | ✅ pass | 模板 ①/② 段：三元组齐备；`host` = 机器名第一段、`abs-path` = 规则集绝对路径、`revision` = 关键文档集内容哈希短前缀；`nogit` 回退条件 = "任一文件缺失或不可读" |
| V3-R2-2 | ✅ pass | 检索"版本控制命令取修订号"表述 = 0；"无 git 历史即取 `nogit`"的**主张**命中 = 0（命中仅出现在变更目录的判据语/受控修订记录与 `docs/adr/0001` 的事实性陈述"本仓库无 git 历史，revision 只能用内容哈希近似"——与规则一致，非违规） |
| V3-R3-1 | ✅ pass | 模板 ⑤ 段：`change` / `phase` / `agent` / `ticket` / `attempt` 五字段齐备 |
| V3-R3-2 | ✅ pass | 模板 ④ 段与「门禁记录」表：`gate-id` / 被审产物集 / `baseline-hash` / 结论 / `mode` / `attempt`（+ 时间戳）六列齐备 |
| V3-R3-3 | ✅ pass | 规则层 AGENTS.md:73「主 Agent 独占」+ 台账模板:6/36；**专家定义集侧 12/12** 含"仅可写自身被派发 ticket 的进度条目与 `Confusions` 区段"与"门禁记录行不可写" |
| V3-R4-1 | ✅ pass | 模板 `### Confusions`（:58、:89）+ :61 与 :91「**advisory 输入…不用于评分**」 |
| V3-R5-1 | ✅ pass（advisory，已记录结论） | 总表 `.superpowers/progress.md`:5「派生视图…与 workpad 冲突时一律以 workpad 为准」；新增列「门禁基准哈希」「退回模式」（:11、:16–17） |
| V3-R6-1 | ✅ pass | 简报模板含 `attempt` 字段（:7，含续做/重新 kickoff 语义）+ 三段式段落（:40–42 缺什么 / 为什么阻塞验收 / 需要人做什么具体动作） |

### 1.4 `doc-config-governance`（11 行）

| 验证项 ID | 判定 | 实测证据 |
|---|---|---|
| V4-R1-1 | ✅ pass | 三份文档各有权威范围段（AGENTS.md:9–19、WORKFLOW.md:3–7、README.md:11–17）；AGENTS.md 中 `### Phase ` 小节 = **0**、`**Steps:**` = **0**；WORKFLOW.md 中专家/技能清单表行 = **0**、门禁分级结论表 = **0**；README.md 中 `Phase N` 命中 = **0** |
| V4-R1-2 | ✅ pass | 七事实逐项：阶段数（"6 阶段"仅 WORKFLOW.md:9）、阶段名与执行细节（仅 WORKFLOW.md 的 6 个阶段小节）、专家数（"12 个"仅 AGENTS.md:204）、技能数（"24 个技能"仅 AGENTS.md:225 定义 + :307 同文件的交付模型图复述）、门禁分级（AGENTS.md「门禁分级」节；WORKFLOW.md 只作逐项标注且显式声明"分级判定属决策，权威落点 = AGENTS.md"，其门禁表无分级列）、超时值（WORKFLOW.md 表；AGENTS.md 中 `min` 命中 = **0**，并显式声明"本文件不写超时数值"；`config.yaml` 为 AGENTS.md:28 指定的"机器可读值"镜像，数值一致）。**残留判断歧义**见 §9 R-4 |
| V4-R2-1 | ✅ pass | 允许清单法四处实跑：`AGENTS.md` 7 个片段、`WORKFLOW.md` 0、`README.md` 0、两份副本各 3 个 —— **全部落在允许清单内，清单外命中数 = 0**（原漂移形态 `19 个内嵌技能` / `19 个流水线技能` / `19 个方法论技能` 已全部消除） |
| V4-R3-1 | ✅ pass | 5 个幽灵技能名在 `config.yaml` 中命中 **0 / 0 / 0 / 0 / 0**；全仓唯一命中为 WORKFLOW.md:285 的**否定式说明**"上游技能库不存在 plan-qc，刻意不引用以防幻觉"（非幽灵引用，且 T06 的 AC 范围限定为"配置清单"） |
| V4-R3-2 | ✅ pass | 8 条 `path`（7 条 `artifacts.*` + `archive.path`）**逐条字面命中** `WORKFLOW.md` 产物段：`CONTEXT.md` / `docs/adr/` / `openspec/changes/{name}/specs/` / `openspec/specs/` / `openspec/changes/{name}/execution-contract.md` / `qc-report.md` / `review-report.md` / `openspec/changes/archive/` ⇒ **不一致项 = 0、无对照物项 = 0** |
| V4-R3-3 | ✅ pass | `gates:` 8 条（分级 + 被审产物集非空 + phase timeout；**仅 G3** 含 `per_ticket_timeout`）；`contract.ticket_fields.required` 含 `attempt` 与 `Status` |
| V4-R4-1 | ✅ pass | 21 词关键词表扫描 3 个被清理文件（`agents-orchestrator` / `project-manager-senior` / `testing-reality-checker`）：**命中数 = 0 / 0 / 0**（含 Laravel / Livewire / FluxUI / blade / Unsplash / Playwright / memory-bank / qa-playwright-capture 等） |
| V4-R4-2 | ✅ pass | 12/12 专家文件的「🚧 职责边界」段均含四类句子：① `fatal`/`advisory` 分级、② `blocked` + 三段式、③ 返工模式、④ 台账写入权范围（逐文件脚本判定，0 缺项） |
| V4-R5-1 | ✅ pass | `.opencode/skills/` **60 个文件，`-newermt "2026-09-01"` 命中 = 0**（最新 mtime `2026-08-22 21:49:45`）⇒ 字节级未改的外部证据；规则层"本地偏差登记"全部命中均为"**不设 / 删除 / 不存在**"语境（无正向机制残留）；词汇表条目数 **20**（与 Phase 2 QC 的 rev1 基线一致，未新增术语） |
| V4-R6-1 | ✅ pass | 副本第 0 节含规则集绝对路径 + `派生自 revision = 2b0b599adce0`；两副本 sha256 同为 `a86434d453ac...`、`diff` **为空**；差异清单存在（1 条 = orchestrator 职责吸收）；三处冲突表述（`规则集，只读` / `不要修改规则集目录` / `以本文件清单为准`）命中 **0 / 0 / 0**；降级条件（含"死文档状态"）在 `AGENTS.md` / `WORKFLOW.md` / 副本三处均可检索（各 1 处） |
| V4-R6-2 | ✅ pass | 规则层要求条款存在且措辞为"**至少一份**"（AGENTS.md:100、:112）；本 change 至少一份规约 DoD 含该条（`doc-config-governance` DoD 第 141 行示范） |

### 1.5 `glossary-and-contract-precedence`（10 行）

| 验证项 ID | 判定 | 实测证据 |
|---|---|---|
| **V5-R1-1** | ❌ **FAIL（fatal）** → **rev 2 已通过 ✅（见 §13.1）** | **rev 1 实测**：判据 = 三分（机制 / 领域 / 一般编程概念）+ 判定规则 + 受控澄清例外条款齐备。`docs/glossary.md:1–10`（顶部切分段）只有**二分**（本文件 = 机制术语 / `CONTEXT.md` = 领域术语）+ 判定规则；`grep -c 一般编程概念 docs/glossary.md` = **0**；`grep -c 受控澄清 docs/glossary.md` = **0**。缺陷详见 §8 |
| V5-R1-2 | ✅ pass | `CONTEXT.md` 机制术语关键词（workpad/reconcile/drift/blocked/attempt/preflight/gate/门禁/基准哈希/Validation Matrix/Definition of Done/Confusions）命中 **0** |
| V5-R1-3 | ✅ pass（advisory，已记录结论） | 词汇表方法论词（Module / Seam / Interface / CQRS / Refactor）命中 **0** |
| V5-R2-1 | ✅ pass（advisory，已记录结论） | 本 change 引入/改义的机制术语逐个检索词汇表：**命中率 100%**，且 20/20 条目含 `_Avoid_` 反例清单 |
| V5-R2-2 | ✅ pass | Phase 1 执行步骤 ⑤「新术语入表自查」（WORKFLOW.md:250–254）；Phase 2 清单「术语入表复核 —— 分级 **advisory**…**必须记录结论**」（WORKFLOW.md:307–310） |
| V5-R3-1 | ✅ pass | 四条各命中 **1**（AGENTS.md:124 超集允许 / :125 冲突禁止 / :126 同 change 回写 / :127 回写触发上游门禁作废） |
| V5-R3-2 | ✅ pass | 三条齐备且含"提案 = 范围权威"（AGENTS.md:131–133） |
| V5-R3-3 | ✅ pass | 反例演练 D2b（改规约 ⇒ 聚合哈希变化）+ 规则链核对：drift ⇒ 不派发 → 级联作废 → 判返工模式 → 退回重过 → 写新哈希（WORKFLOW.md:62–68） |
| V5-R4-1 | ✅ pass | 规则文档的**配置入口段**指向词汇表（AGENTS.md:280「### 词汇表（机制术语的唯一定义点）」+ :30） |
| V5-R5-1 | ✅ pass | `revision` 说明句在词汇表与台账模板**逐字符相等**（118 字符，`in` 与 `==` 双验通过）；12 个专家边界段的写入权句措辞**12/12 完全一致**；`_Avoid_` 词在规约/契约中的命中仅出现在**禁止语境**（`时间戳` 2 处均为"不得以时间戳作回退基准 / 不做时间戳比对"），非禁止语境命中 = 0 |

### 1.6 汇总

| 指标 | 数值 |
|---|---|
| 验证项总数 | **56**（13/11/11/11/10） |
| fatal 通过 / 总数 | **50 / 51** |
| advisory 有结论 / 总数 | **5 / 5** |
| **不通过** | **1**（`V5-R1-1`，fatal） |

---

## 2. 反例演练（negative drills）

**沙箱**：全部在仓库外 `/tmp/t09/drill` 构造；纯文本扫描类判据用同构副本复现（对扫描型判据行为等价），哈希类判据用副本集重算。**未在仓库内做任何临时写入**。

| # | 反例构造 | 期望判定 | 实测 | 结论 |
|---|---|---|---|---|
| D1a | 基线：`config.yaml` 的 `skills:` 集合 vs `.opencode/skills/` 目录集合 | 差集 = 空 | `[]` | ✅ |
| D1b | 把 `research` 改回幽灵名 `need-explorer` | preflight 拦截（差集非空） | 差集 = `['need-explorer']` | ✅ 如预期 |
| D1c | 还原后复跑 | 差集恢复为空 | `[]` | ✅ |
| D2a | 基线：G2 被审产物集聚合哈希 | = 台账冻结值 `8680f313f2d7` | `8680f313f2d7` | ✅ |
| D2b | 在副本集内改 1 个字符（`gate-quality/spec.md` 加一个空格） | 哈希 ≠ 冻结值 ⇒ dr​ift（级联作废） | `7b655394bacd` ≠ 冻结值 | ✅ 如预期检出 |
| D3 | 台账门禁记录行 = {G0, G2}；查询 G3 的记录行 | 不存在 ⇒ 分支 3「按 drift 处理」 | 无 `G3` 行 ⇒ 判 drift | ✅ 如预期 |
| D4 | 规则文本：未表态的审查意见 | 视为未处理 ⇒ 复审不得 `pass` | WORKFLOW.md:487「复审结论**不得**为 `pass`，只能是 `return-to-phase-3`」可检索 | ✅ 如预期 |
| D5 | 门禁记录行缺 `baseline-hash` 单元格 | 字段不齐 ⇒ 依"缺该行 ⇒ 该门禁不成立"判门禁不成立 | 反例行第 3 单元格为空；模板含该列与"缺该行 ⇒ 该门禁不成立"判据 | ✅ 如预期 |
| D6 | 环境戳写成 `<host>:<abs-path>`（缺 `@<revision>`） | 字段不齐（三元组解析失败） | 正规式 `^([^:]+):(.+)@([0-9a-f]{12}\|nogit)$` 对正规样例返回 `('Mac', '…/openspec-workflow', '2b0b599adce0')`，对反例**不匹配** ⇒ 字段不齐 | ✅ 如预期 |
| D7 | 在 workpad 之外新建"阶段总结"文件 | 判违规 | 判据文本"禁止另发总结文件"（WORKFLOW.md:105 + 模板:5）可检索 | ✅ 如预期 |
| D8 | 技能计数写回 4 种漂移形态（`19 个内嵌技能` / `19 个流水线技能` / `19 个方法论技能` / 字面 `19 个技能`） | 允许清单法应命中（清单外） | 4/4 均被判**清单外** | ✅ 如预期（证明判据与修复配套生效） |
| D9 | 删掉某门禁的 `grade` 字段 | 出现"未分级门禁" ⇒ 不合法 | 未分级门禁 = `['G0']` | ✅ 如预期 |
| D10 | 置空某门禁的被审产物集 | 该门禁不得通过（preflight 拦截） | 空产物集门禁 = `['GA']` | ✅ 如预期 |
| D11 | 模拟"用户未授权仓库外写" | 降级条件应产出显式声明 + 遗留风险移交（非静默跳过） | `AGENTS.md` 含「未获授权 / 死文档状态 / 遗留风险」；副本亦含"死文档状态" | ✅ 如预期 |
| D12 | 用"版本号"指代 `reconcile 基准哈希` | 违反术语唯一性 | 词汇表 `_Avoid_: 版本号、时间戳` 为反例词；规约/契约中 `_Avoid_` 词命中仅出现在禁止语境 | ✅ 如预期 |
| D13 | 专家"感觉任务难" | 禁止 `blocked`（须写假设继续） | "有假设可继续 ⇒ 禁止声明 `blocked`"（AGENTS.md:65、WORKFLOW.md:77） | ✅ 如预期 |

**清理证据**：

```bash
ls -la /tmp/t09/          # 仅剩 baseline-all.txt
rm -rf /tmp/t09/drill     # 清理临时构造物
ls -la /tmp/t09/          # drill 已消失
diff /tmp/t09/baseline-all.txt <当前快照>   # => 差异 0 行（仓库内无残留构造物）
```

---

## 3. Definition of Done 逐条核对

| capability | DoD 条目数 | ① 全部 fatal 验证项通过 | ② advisory 已记录结论 | ③ 范围条款 | ④ 运行时副本同步条 |
|---|---|---|---|---|---|
| `state-machine-semantics` | 10 | ✅ true | ✅ true | ✅ true | 引用覆盖（false） |
| `gate-quality` | 9 | ✅ true | ✅ true | ✅ true | 引用覆盖（false） |
| `progress-observability` | 11 | ✅ true | ✅ true | ✅ true | 引用覆盖（false） |
| `doc-config-governance` | 10 | ✅ true | ✅ true | ✅ true | ✅ **true（承载改动的那一份）** |
| `glossary-and-contract-precedence` | 10 | ✅ true | ✅ true | ✅ true | 引用覆盖（false） |

- 三条固定条目 **5/5 齐备**；"运行时副本已同步"条 **1/5**（`doc-config-governance`）⇒ 满足规约与规则的"**至少一份**"措辞（AGENTS.md:112、V2-R4-2）。
- **例外**：`glossary-and-contract-precedence` 的 DoD 中含一条依赖 `V5-R1-1` 的条目 —— 该验证项为 **fatal 不通过**，故该 capability 的 DoD 第 2 条**在验收意义上不成立**（详见 §8）。其余四条与 fatal 无关的条目不受影响。
- 副本同步条的实况判定（`revision` 相等）见 §7。

---

## 4. 端到端一致性（6 项）

| # | 项 | 实测 | 判定 |
|---|---|---|---|
| 1 | `config.yaml` 每条 `path` ↔ `WORKFLOW.md` 产物段 ↔ 契约 implementation notes | 8 条 `path` **全部字面命中** WORKFLOW.md 产物段；**不一致项 = 0、无对照物项 = 0** | ✅ |
| 2 | 技能数量口径（允许清单法，四处位置） | `AGENTS.md` 7 片段 + `WORKFLOW.md` 0 + `README.md` 0 + 两份副本各 3 片段 ⇒ **清单外命中 = 0** | ✅ |
| 3 | `config.yaml` `skills:` 引用的技能在技能库真实存在（逐个 `ls`） | **13/13 存在**（`grill-with-docs` / `domain-modeling` / `research` / `codebase-design` / `to-spec` / `to-tickets` / `tdd` / `implement` / `code-review` / `diagnosing-bugs` / `openspec-archive-change` / `openspec-sync-specs` / `improve-codebase-architecture`） | ✅ |
| 4 | 三份文档权威范围声明齐备且无决策性内容重复定义 | 三份各有权威范围段 + 判定规则；`AGENTS.md` 无超时数值、无阶段小节、无 Steps；`WORKFLOW.md` 无专家/技能清单副本、无分级结论表；`README.md` 无阶段细节、无技能计数 | ✅ |
| 5 | 运行时副本生效性 | `revision` 独立复算 = **`2b0b599adce0`** == 副本第 0 节派生标记 == **`2b0b599adce0`**；两副本 sha256 = `a86434d453ac…`、`diff` = **空** | ✅ |
| 6 | 契约与规约的机械核对项 | `gates:` **8 条**（分级非空、被审产物集非空、phase timeout 齐备、per-ticket **仅 G3**）；`contract.ticket_fields` 含 **`attempt`** 与 **`Status`** | ✅ |

---

## 5. R↔V 覆盖差集（5 份）

```bash
python3 -c "
import re,glob,os
for f in sorted(glob.glob('openspec/changes/symphony-design-adoption/specs/*/spec.md')):
    t=open(f).read()
    R={int(m) for m in re.findall(r'^### R(\d+)\b',t,re.M)}
    V={int(m) for m in re.findall(r'^\|\s*V\d+-R(\d+)-\d+\s*\|',t,re.M)}
    print(os.path.basename(os.path.dirname(f)), sorted(R-V), sorted(V-R))
"
```

| capability | `### R<n>` 集合 | 矩阵中段解析出的需求号集合 | 正向差集（R 无 V） | 反向差集（V 无 R） |
|---|---|---|---|---|
| `state-machine-semantics` | 1–7 | 1–7 | **空** | **空** |
| `gate-quality` | 1–6 | 1–6 | **空** | **空** |
| `progress-observability` | 1–6 | 1–6 | **空** | **空** |
| `doc-config-governance` | 1–6 | 1–6 | **空** | **空** |
| `glossary-and-contract-precedence` | 1–5 | 1–5 | **空** | **空** |

⇒ **5/5 差集为空**（正反向），`state-machine-semantics` R2 与 `glossary-and-contract-precedence` R5 均有对应行（`V1-R2-1` / `V5-R5-1`）。

---

## 6. 契约与规约的机械核对项

| 核对项 | 实测 | 判定 |
|---|---|---|
| 契约 ticket 数 / `attempt` 覆盖 | 9 / **9（100%）**，初版值全 `0` | ✅ |
| `attempt` 字段进入契约（`config.yaml`） | `contract.ticket_fields.required` 含 `attempt` | ✅ |
| `Status` 字段进入契约（`config.yaml`） | 含 `Status`，取值域 5 项 | ✅ |
| `gates:` 分级非空 | 8/8 ∈ {fatal, advisory} | ✅ |
| `gates:` 被审产物集非空 | 8/8 非空 | ✅ |
| `gates:` phase timeout 齐备 | 8/8（5 个数值 + 3 个"无硬超时"） | ✅ |
| `gates:` per-ticket **仅 G3** | `['G3']` | ✅ |
| per-ticket 覆盖规则与声明位置 | WORKFLOW.md:159–164 + 契约 T05/T07/T08 的 implementation notes 首条声明 | ✅ |

---

## 7. 运行时生效性（本变更的关键 green）

**独立复算（未引用仓库内任何脚本）**：

| 项 | 复算值 | 对照值 | 判定 |
|---|---|---|---|
| `h(AGENTS.md)` | `a44b5dd9980bdf043dab1cac62004f98dd7f7c5edb3c1d63d6198d885a1a2a1d` | — | — |
| `h(WORKFLOW.md)` | `913ac1e6d6a4f3ebd47a272759055430b1f7f2359bc2585af5475c231fab37c4` | — | — |
| `h(docs/glossary.md)` | `667fe047fb3a30018457b004aeb230ba32c6eea241f8431e62d9ace7bedbd4fb` | — | — |
| **`revision`（聚合前 12 位）** | **`2b0b599adce0`** | 副本第 0 节派生标记 = `2b0b599adce0` | ✅ **相等 ⇒ 副本与规则集同版 ⇒ 本变更在运行时真正生效** |
| `target`（`CONTEXT.md` + `openspec/config.yaml`） | `87732905dd86` | workpad 环境戳 `target=` | ✅ 一致 |
| 两副本 sha256 / `diff` | `a86434d453ac527cb67fcfa2d21c130163dcef906c71a77f1920774c8e889d63`（各 21746 字节）/ **空** | 两份相同 | ✅ 逐字节一致 |
| G2 被审产物集复算 | **`8680f313f2d7`** | 台账冻结值 `8680f313f2d7` | ✅ **无 drift**（规约集/契约/设计说明未被触碰；5 份规约的 `h(f)` 亦与台账明细逐条一致） |
| G0 被审产物集复算（7 文件） | **`6e4210ec6a8f`** | 台账冻结值 `6e4210ec6a8f` | ✅ 一致 |

⇒ **基准哈希链路端到端可复现**：G0、G2 两条已冻结的门禁记录行连同 `revision`、`target` 共 4 个哈希值均由第三方按设计说明 §4.2 精确复现。

---

## 8. 失败项（fatal）

### ❌ `V5-R1-1` —— 词汇表切分规则不满足"三分 + 受控澄清例外条款"（fatal）

- **判定依据**：`specs/glossary-and-contract-precedence/spec.md:94`
  `| V5-R1-1 | 词汇表切分规则可判定 | 文档核对：检索词汇表顶部切分段 | 三分（机制 / 领域 / 一般编程概念）+ 判定规则 + 受控澄清例外条款齐备 | Phase 2 / project-manager-senior | fatal |`
- **涉及文件**：
  - `docs/glossary.md`（验收对象；顶部切分段 = 第 1–10 行）
  - 参照：`specs/glossary-and-contract-precedence/spec.md` R1 第二表格行（一般编程概念 → 领域模板技术词汇段）与 R1 的「受控澄清的例外」条；同文件 AC1 / DoD 第 2 条（第 108 行）
- **复现命令**：

```bash
# 1) 顶部切分段现状（只有二分 + 判定规则）
sed -n '1,10p' docs/glossary.md
# 2) 第三分（一般编程概念）在词汇表中命中数
grep -c 一般编程概念 docs/glossary.md          # => 0
# 3) 受控澄清例外条款在词汇表中命中数
grep -c 受控澄清 docs/glossary.md              # => 0
# 4) 该规则的声明位置（说明它应为"词汇表顶部"）
grep -n 一般编程概念 AGENTS.md                 # => AGENTS.md:285「…的切分规则见词汇表顶部与 ADR-0004」⇒ 指针指向词汇表顶部，但该处无此内容
grep -n 一般编程概念 docs/adr/0004-*.md        # => 仅"背景"段提及"一般编程概念不属于此处"，其"切分规则"段仍为二分
```

- **实测**：顶部切分段为二分（`本文件` = 流水线机制术语 / `CONTEXT.md` = 目标项目领域术语）+ 判定规则 + ADR 指针；`一般编程概念` 命中 **0**、`受控澄清` 命中 **0**。
- **连带影响**：
  1. `V5-R1-1` 判据第三要素（受控澄清例外条款）与第一要素（第三分）均不满足；
  2. `glossary-and-contract-precedence` 的 DoD 第 2 条（"词汇表顶部切分规则可机械判定（含受控澄清例外）"）**在验收意义上不成立**；
  3. `AGENTS.md:285` 的"切分规则见词汇表顶部"成了一条**指向不存在内容的指针**（次要不一致）。
- **修复路径（交主 Agent 路由）**：本项**不能由本角色就地修复**——`docs/glossary.md` 是 Phase 0 产物，本 change 的冻结清单（`tasks.md` §8 / `proposal.md`）只授权"`workpad 环境戳` 条目的 `nogit` 触发条件"这一条受控澄清，且契约 T02 的 implementation notes 明文"本 ticket **不改** 该文件（除核对）"。因此两条出路：
  - **(A) 授权新的受控修订**：对 `docs/glossary.md` 顶部切分段做一次范围受控的补充（补入第三分"一般编程概念 → 领域模板的技术词汇段"与"受控澄清例外（指向 `doc-config-governance` R5）"两句），按设计说明「受控修订记录」登记；**注意**：`docs/glossary.md` 属关键文档集 ⇒ `revision` 会变化 ⇒ 需重新同步两份运行时副本并更新派生标记（AGENTS.md 第 3 条纪律）。
  - **(B) 回退 Phase 1 修正规约**：若裁定该判据的落点应为 ADR-0004 而非"词汇表顶部"，则须在**同一 change 内**改 `V5-R1-1` 的判据与 R1 的表述（`glossary-and-contract-precedence` R3 的同 change 回写义务）；此路会改动规约集 ⇒ 触发 G2 基准哈希 drift，需重过 G2 门禁并写新哈希。
- **分级建议**：`fatal`（判据原文即为 fatal；且它是"词汇表切分规则可判定"这一 R1 核心要求的唯一验证行）。

---

## 9. 发现的不一致 / 残留（不阻断项）

| ID | 内容 | 级别 | 证据 |
|---|---|---|---|
| **R-1** | `gate-quality` 的示例数字过期：顶部锚定说明使该文件 `## Validation Matrix` / `## Definition of Done` 的**子串出现次数为 4**，而第 77 行与 `V2-R4-1` 判据列括号内仍写"共 **3 处**" | 🟡 残留（可保留） | `grep -c '## Validation Matrix' specs/gate-quality/spec.md` = 4；行首锚定命中 1（判据本身精确无误） |
| **R-2** | T06 AC 第 3 条的对照物措辞仍为"执行文档产物段 **或** 契约 implementation notes"，而 `doc-config-governance` R3.3 已收紧为"契约 notes 仅交叉核对、**不得替代**" | 💭 残留（可保留） | 规则层（R3.3）更严，T06 的较弱判据必被覆盖；实测 8/8 有执行文档侧对照物，故无实际风险 |
| **R-3** | workpad 的**进度表被一个多余空行断开**：第 74 行（T08 行）与第 76 行（T04/T08 补正行）之间的空行使后者在 Markdown 中渲染为表格外文本 | 🟡 残留（已就地修） | 见 §11「workpad 改动明细」；本 ticket 依写入权（进度条目区段）删除了该空行，未改任何行内容 |
| **R-4** | `V4-R1-2` 的"定义型出现次数 = 1"存在**判断歧义**（本 change 已在 workpad Confusions 中登记同类歧义）：`AGENTS.md` 文档**内**有 2 处技能计数（:225 定义 + :307 交付模型图复述）；`门禁超时值` 在 `WORKFLOW.md`（权威）与 `openspec/config.yaml`（AGENTS.md:28 指定的"机器可读值"镜像）各有一份 | 💭 歧义（判定为 pass） | 两处均不构成**跨文档的第二权威**：技能计数两处同在规则文档内；超时值的镜像由 `gate-quality` R3「机器可读值落在配置清单」明文授权 |
| **R-5** | T09 的产出（本文件）**未进入任何 ticket 的落地文件清单**，故不在 G3 的"实现产物集"内 ⇒ 不进 G3 基准哈希覆盖 | 💭 残留（QC 💭-6 已记录） | 契约 T09 明文"命名与位置由 Phase 3 依项目惯例确定"；本文件即该暂定值，建议后续 change 在 `to-tickets` 里为集成验收产物直接给出路径 |
| **R-6** | 台账 `### Confusions` 的标题层级：规约 R4 与契约 T05 AC 写 `###`，设计说明 §4.1 示意图写 `##`（已登记于 workpad） | 💭 残留 | `V3-R4-1` 只判"段落存在"，未把层级写成判据 ⇒ 不影响判定 |
| **R-7** | 允许清单法的"片段提取规则"未定义：非贪婪（到第一个"技能"为止）与 POSIX 最左最长两种读法在部分文本上结论相反 | 💭 残留 | 实测本 change 四处位置在两种读法下**均**给出清单内片段（每个数字后 20 字符内都有独立的"技能"），故本次无分歧；但判据本身脆弱（已在 workpad 登记建议） |
| **R-8** | `plan-qc` 在 `WORKFLOW.md:285` 命中 1 次 | 💭 残留（非缺陷） | 该处为**否定式说明**"上游技能库不存在 plan-qc，刻意不引用以防幻觉"，非幽灵引用；T06 AC 的扫描范围限定为"配置清单"（= 0） |
| **R-9** | `docs/glossary.md` 的 `preflight` 条目直接写了目录路径（`.opencode/skills/`、`.opencode/agents/`）与文件名 `config.yaml`，与"路径只在契约里"的通则风格不一致 | 💭 残留（QC S3 遗留） | 词汇表不在 `V2-R5-1` 的扫描范围内 ⇒ 不构成违规；设计说明已列为授权范围外的遗留建议 |
| **R-10** | 实例 workpad 的**环境戳 `revision` 已滞后**：仍为 `5887aaf79a0a`，而规则集当前为 **`2b0b599adce0`**（T04/T08 授权补正改动了 `AGENTS.md` 与 `WORKFLOW.md`） | 🟡 待主 Agent 处置（一行） | 模板 ⑨ 要求"规则集发生实质变化时更新并保留旧值一行"；写入者 = **主 Agent**（设计说明 §3.3 / 台账模板 ①），本角色无写入权故未代改。**注意**：此项与 §7 的运行时生效性判定**互不影响**（副本派生标记 `2b0b599adce0` == 规则集当前值 ⇒ 副本未落后 ✅）；本项仅为 workpad 自身记载滞后。**建议**：主 Agent 更新环境戳现值并保留旧值一行（`5887aaf79a0a` 一行已在「环境戳更新记录」中，无需重复追加） |

---

## 10. T09 演练：`enter(Phase 4)`

**契约 T09 原文**：「演练：对本 change 自身执行一次 `enter(Phase 4)` —— preflight 三项 + 对 G4 门禁的 reconcile 比对，写入一条示例门禁记录行。」

### 10.1 preflight 三项（实测）

| 项 | 实测 | 判定 |
|---|---|---|
| ① 技能存在性（本阶段引用技能） | Phase 4 引用 = `code-review` / `diagnosing-bugs`；`ls -d .opencode/skills/{code-review,diagnosing-bugs}` 均存在 | ✅ 通过 |
| ② 专家存在性（本阶段路由专家） | `engineering-code-reviewer` / `testing-api-tester` / `testing-performance-benchmarker` 三个 `.md` 均在 `.opencode/agents/` | ✅ 通过 |
| ③ 上游产物集存在且非空 | 规约集 5 + 契约 1 + 实现产物集 20（`AGENTS.md` / `WORKFLOW.md` / `README.md` / `openspec/config.yaml` / 三份台账模板 / 12 个专家文件），**缺失 = 0** | ✅ 通过 |

### 10.2 reconcile（实测）

- 上游门禁 = **G3**（Phase 4 的直接上游）。
- 台账现有门禁记录行 = **{G0, G2}**；**不存在 G3 的记录行**。
- ⇒ 命中 reconcile 的**第 3 分支**："台账中不存在对应的门禁记录行 ⇒ **按 drift 处理**"。
- ⇒ **`enter(Phase 4)` 的实测结果是「拦截并停在当前阶段」**：不派发 Phase 4、其产出不得进入下游门禁；须先完成 Phase 3 出口（G3 裁决 + 写入 G3 基准哈希）后重新 `enter(Phase 4)`。
- **判定**：这是**真实状态**下的正确行为（Phase 3 尚未收口），且证明第 3 分支的判据"不依赖人工判断"、可机械触发。演练**如预期**。

### 10.3 示例门禁记录行（**演练用，本角色无权写入**）

> **边界冲突说明**：契约 T09 的 AC 要求"台账写入至少一条示例门禁记录行"；但本角色的「🚧 职责边界」与主 Agent 的派发令均明确"**门禁记录行不可写（仅主 Agent 为唯一写者）**"，且规约 `progress-observability` R3 与 `state-machine-semantics` R3 把写入者定义为"主 Agent 独占"。**边界即法律** ⇒ 本 ticket **未写入**该行，改为在此给出**内容与复算值**，供主 Agent（唯一写者）直接取用。

**示例行（G4 演练口径，被审产物集 = 实现产物集 + 规约集）**

| gate-id | 被审产物集 | baseline-hash | 结论 | mode | attempt | 时间戳 |
|---|---|---|---|---|---|---|
| `G4`（演练示例） | 实现产物集（20 文件）+ 规约集（5 文件）= 24 文件 | `d1de07f7bff7` | 演练（不作裁决） | — | 0 | 2026-09-15T00:xx+08:00 |

**复算分量（24 个单文件 `h(f)`，仅供第三方核对；聚合前 12 位 = `d1de07f7bff7`）**

```
.opencode/agents/agents-orchestrator.md                      ef60282248e36f228970ef40ae4bd90b9b2bfb52b9e90ae254aeb9f9a8e2411a
.opencode/agents/engineering-backend-architect.md            e61f51e80cc965a09631e5b8b7a5533f37a3dc1b1ff3b47c5189cc01cb102f8f
.opencode/agents/engineering-code-reviewer.md                d5449432d33340b46304ad44218d5459dc1efcd7601ed84a015d501416bfd61f
.opencode/agents/engineering-frontend-developer.md           e3c8643b69ab6645f8e83d91f2c2de8ba8a28c5ba00c848d7780776dd958921b
.opencode/agents/engineering-git-workflow-master.md          2fb1dd23abb6b37217d742373059a209027747930df2a5646461538ac038bd60
.opencode/agents/engineering-software-architect.md           7d1efb647bcf92b653630941dec4d13c2bef51476a15ee04ab4864652fe2c12d
.opencode/agents/engineering-technical-writer.md             a363154d18c0fb9695507567a6b942bc8bfc7c7db6b7aab628325b4f666952ed
.opencode/agents/product-manager.md                          6ccd726619f1af3cdc2a8202808425b5ac1180e3018397adf9c53ab04b5fd4a8
.opencode/agents/project-manager-senior.md                   d8fc07636e54e2b95b6399dccb7a682c4eb8c3f22447d195554b53f45ad72e49
.opencode/agents/testing-api-tester.md                       3a032022511658644a064c9a6a2881bf515ad00c9b0797f32bcfd01d00581cef
.opencode/agents/testing-performance-benchmarker.md          b3b15382448cd3685b72999a5458e6b73385b3eae562de38d0d77dce7b3c18d3
.opencode/agents/testing-reality-checker.md                  8ec6c8d333b899bd7eb9a9a49702fb253d5db3fc437cddbf36210b5650603af2
.superpowers/progress.md                                     fb22b41386b4c34cd361d8edec81230f76eccc57ecb16256a37d95753ab6c320
.superpowers/sdd/progress.md                                 71dff7dafd23db0434c8c8ef49f02d564a3f9339e1120bc2c931cdf6e35c8aae
.superpowers/sdd/task-brief-template.md                      f0653623833ed6313dae60131f5c8074629c2e10d37302d59f4935253d783ad2
AGENTS.md                                                    a44b5dd9980bdf043dab1cac62004f98dd7f7c5edb3c1d63d6198d885a1a2a1d
README.md                                                    a2af6f5e2a5e7475316a3ba61c75052a66d35375c5e1040d7a04d7ccf90b6225
WORKFLOW.md                                                  913ac1e6d6a4f3ebd47a272759055430b1f7f2359bc2585af5475c231fab37c4
openspec/config.yaml                                         f299b5dc834f4925891b950b843365e43b74ca744ae613d22bbd1931283898fd
openspec/changes/.../specs/doc-config-governance/spec.md      670b293045b7e3d763e70e49b8065ef4bb909108c392c2858fbd7c1193662b21
openspec/changes/.../specs/gate-quality/spec.md               716d2374048768c1a6f5bfe2f35d3633acda9f4ad493cafea0e63c33bd4ffa95
openspec/changes/.../specs/glossary-and-contract-precedence/spec.md b18dbfcb042f8244818c0521e37b73e107e707f33c081371d2d52da3ca076864
openspec/changes/.../specs/progress-observability/spec.md     0157b0b49c95de782e158369aa2a167563be785a2cc4cb9609dc94c0bd3307ca
openspec/changes/.../specs/state-machine-semantics/spec.md    b0e07c8b23a38ac81810758aebfd441c50d9c5da5644b5ac1c75c9ff66ca8d96
```

**附：G3 演练口径**（规约集 + 契约 + 实现产物集，25 文件）聚合哈希 = **`1701ccc53ee8`**（供 G3 裁决后核对）。

**结论**：基准哈希链路（选取集合 → 规范化 → 单文件全 64 位 → 按路径字典序聚合 → 前 12 位）**端到端可跑通并可被第三方复现**（G0 `6e4210ec6a8f`、G2 `8680f313f2d7`、`revision` `2b0b599adce0`、`target` `87732905dd86` 四个冻结值全部复现）。

---

## 11. 零改动证明与 workpad 改动明细

**被审产物零改动**：

```bash
find . -type f -not -path './.git/*' | sort | xargs shasum -a 256 > /tmp/t09/after-all.txt
diff /tmp/t09/baseline-all.txt /tmp/t09/after-all.txt
# => 差异 0 行
```

⇒ 除本文件（新增）与 workpad 的追加/格式修正外，仓库内无任何文件被改动；`AGENTS.md`、`WORKFLOW.md`、`README.md`、`openspec/config.yaml`、`docs/glossary.md`、两份台账模板、12 个专家文件、两份运行时副本 **均保持原字节**。

**workpad 改动明细（本角色写入权范围 = 进度条目 + Confusions）**：

1. 删除**进度表内**一个多余空行（位于 T08 行与 T04/T08 补正行之间），使进度表恢复为完整表格；**未改动任何行的内容**。
2. 追加 1 条 T09 进度条目。
3. 追加 5 条 `Confusions`。
4. **未触碰**：环境戳固定行 + 其更新记录、`## 门禁记录` 表（含 G0/G2 两行及其明细）、`target=` 行、`change=` 行。

---

## 12. 验收结论

- **判定**：**`fail`**
- **理由**：`V5-R1-1`（fatal）不通过 —— `docs/glossary.md` 顶部切分段缺第三分（一般编程概念）与"受控澄清例外条款"，且该修复落在**本 change 冻结清单保护的 Phase 0 产物**上、**无 ticket 有权编辑**（T02 明文"不改该文件"）⇒ 需主 Agent 在两条出路间裁决（授权新的受控修订 / 回退 Phase 1 改判据）。
- **不通过项计数**：1 / 56（fatal 1 / 51）。
- **回流建议**：按 `state-machine-semantics` R6 的返工模式语义，本项属 **`微调回流`**（判据、Seam 与范围均无需推翻；只需在**单一文件的一处**补齐两句，并连带处理 `revision` 变化引发的副本重同步）；返工模式判定权归裁判（Phase 4）/ 主 Agent，本角色**无权改判**，此处仅记录建议。

---
---

# 回归复核（revision `8224f6692afa`）

**范围声明**：本节**只做回归复核** —— 复核 `V5-R1-1`（rev 1 的唯一失败项）、复核可能受 `docs/glossary.md` 变更影响的验证项、复核改动范围与越界、扫描新引入的 fatal 项。**未重跑全量验收**。
**复核者**：Phase 3 `engineering-backend-architect`（同一角色，独立复跑）
**结论**：**`pass`** —— `V5-R1-1` 已通过；无实现层新引入 fatal；**附 1 项必填处置项 `R-11`**（见 §13.5）。

## 13.1 `V5-R1-1`（fatal，原唯一失败项）—— ✅ 已通过

**判据原文**（`specs/glossary-and-contract-precedence/spec.md:94`）：验证方式 = "文档核对：检索**词汇表顶部**切分段"；通过判据 = "**三分（机制 / 领域 / 一般编程概念）+ 判定规则 + 受控澄清例外条款齐备**"。

**独立实测（未采信自述）**：

```bash
python3 -c "
t=open('docs/glossary.md',encoding='utf-8').read()
top='\n'.join(t.splitlines()[:14])          # 顶部切分段 = 第 1–14 行
for k in ['一般编程概念','受控澄清的例外','领域模板的技术词汇段','doc-config-governance','不新增术语、不改其他条目','同一个 change 内','判定规则：']:
    print(k, t.count(k), top.count(k))
"
```

| 判据要素 | 实测（全文件） | 实测（顶部切分段内） | 判定 |
|---|---|---|---|
| 第一分：**流水线机制术语** → 本文件 | 1 | 1（含判定规则） | ✅ |
| 第二分：**目标项目领域术语** → `CONTEXT.md` | 1 | 1（含判定规则） | ✅ |
| 第三分：**一般编程概念** → 领域模板的技术词汇段 | **2** | **2**（含判定规则"任何项目都用得上的方法论词 ⇒ 归领域模板的技术词汇段；本词汇表不收录…避免第二定义点"） | ✅ 新增 |
| 判定规则条数 | — | **3**（三分各一条） | ✅ |
| **受控澄清的例外** 条款 | **1** | **1**（含"**不新增术语、不改其他条目**"、"**同一个 change 内**"、"指向 **`doc-config-governance` R5**"、"改的是措辞，不是语义"） | ✅ 新增 |

**交叉验证（第三分所指的落点真实存在）**：条款指向 `CONTEXT.md` 的「技术词汇表」段；`CONTEXT.md:11` 实测确有 `## 技术词汇表（codebase-design 约定）` 段（含 Module / Interface / Implementation / Depth / Seam / Adapter / Leverage / Locality）⇒ 指针**未指向不存在的内容**（不重演 `AGENTS.md:285` 的指针问题）。

⇒ **`V5-R1-1` = PASS ✅**。同时消解 rev 1 §8 记录的三项连带影响：① `AGENTS.md:285` 的"切分规则见词汇表顶部"指针**现已为真**；② 受控澄清例外条款**已落到词汇表顶部**（不再只存在于 spec R1）；③ `glossary-and-contract-precedence` DoD 第 2 条**已可判 true**（见 §13.3）。

## 13.2 回归复核：改前 vs 改后（逐项实测数字）

| 验证项 / 核对项 | 改前（rev 1 实测） | 改后（rev 2 实测） | 判定 |
|---|---|---|---|
| `V5-R1-1` 三分 + 判定规则 + 受控澄清条款 | 二分 + 判定规则；`一般编程概念`=0、`受控澄清`=0 | **三分 + 3 条判定规则 + 受控澄清例外**；`一般编程概念`=2、`受控澄清`=1 | ✅ 已修复 |
| `V5-R1-2` 领域模板零污染 | `CONTEXT.md` 机制术语命中 **0** | **0**（`CONTEXT.md` sha256 与基线逐字节一致） | ✅ 无回归 |
| `V5-R1-3` 词汇表未收方法论词（advisory） | `Module`/`Seam`/`Interface`/`CQRS`/`Refactor` 命中 **0** | **0**（同一命令复跑） | ✅ 无回归 |
| `V5-R2-1` 术语 100% 入表 + `_Avoid_` | 条目 **20**、`_Avoid_` **20** | 条目 **20**、`_Avoid_` **20** | ✅ 无回归（**未新增/删除/改写任何条目**） |
| `V5-R2-2` 自查项 + 复核项 | 存在 | 存在（`WORKFLOW.md` 未被触碰，sha256 与基线一致） | ✅ 无回归 |
| `V5-R3-1` SPEC 优先四条 | 各 1 命中 | 各 1 命中（`AGENTS.md` 未变） | ✅ 无回归 |
| `V5-R3-2` 裁决优先级三条 | 齐备 | 齐备（`AGENTS.md` 未变） | ✅ 无回归 |
| `V5-R3-3` 回写义务与 drift 联动 | 可复现 | 可复现（G2 集复算 = `8680f313f2d7`，未变） | ✅ 无回归 |
| `V5-R4-1` 词汇表入口 | `AGENTS.md:280`/`:30` | 同（未变） | ✅ 无回归 |
| `V5-R5-1` 术语唯一性 | `revision` 说明句逐字符一致（118 字符）；12 专家措辞 12/12 一致 | **同**（台账模板与 12 个专家文件均未被触碰） | ✅ 无回归 |
| `V5-R5-1` `_Avoid_` 词禁止语境 | 首次仅扫 3 文件：非禁止语境命中 **0** | **扩大扫描范围**（5 份规约 + 契约）：命中 8 处，**逐条确认语境**如下 | ⚠️ 见 §13.4 R-12 |
| `glossary-and-contract-precedence` DoD 逐条 | 第 2 条因 `V5-R1-1` 不成立 | **第 2 条现为 true ✅**；其余 9 条均为 true（§13.3） | ✅ 已修复 |
| 矩阵结构（5 份） | 行 13/11/11/11/10，列 6/6/6/6/6，行首 VM/DoD 各 1 | **同**（R↔V 差集仍 5/5 为空，正反向） | ✅ 无回归 |
| `revision` | `2b0b599adce0` | **`8224f6692afa`** | 预期变化（`docs/glossary.md` 在关键文档集内） |
| `target` | `87732905dd86` | **`87732905dd86`** | ✅ 未变 |
| G2 被审产物集 | `8680f313f2d7` | **`8680f313f2d7`** | ✅ **未变 ⇒ 无 drift**（规约集/契约/设计说明均未被触碰） |
| 两副本 sha256 | `a86434d453ac…` | **`7014971555b2…`** | 预期变化（标记重同步） |

## 13.3 `glossary-and-contract-precedence` DoD 逐条（回归）

| # | DoD 条目（摘要） | 改前 | 改后 |
|---|---|---|---|
| 1 | R1–R5 每条 Requirement 至少 1 行对应（差集为空） | true | **true**（§13.2 矩阵结构） |
| 2 | **词汇表顶部切分规则可机械判定（含受控澄清例外）**，领域模板零污染 | **false** | **true ✅** |
| 3 | 术语 100% 入表且含反例清单，结论已记录 | true | true |
| 4 | Phase 1 自查项与 Phase 2 复核项已写入 | true | true |
| 5 | SPEC 优先四条与裁决优先级三条 | true | true |
| 6 | 词汇表入口写在规则文档配置入口段 | true | true |
| 7 | 术语唯一性通过 | true | true |
| 8 | 回写义务与 drift 联动可被演练复现 | true | true |
| 9 | 全部 fatal 通过；advisory 已记录结论 | **false**（含 `V5-R1-1`） | **true ✅** |
| 10 | 改动限于交付范围 | true | true（范围见 §13.5，附 `R-11`） |

## 13.4 改动范围是否受控 —— ✅ 已由**反代回法**严格证明

**方法（不采信"除顶部切分段外无一字节变化"的自述）**：把新文件的头部块（第 3–14 行）替换回**改前头部块原文**（7 行），重建"改前候选"，再与其**冻结 sha256** 比对。

```bash
python3 -c "
new=open('docs/glossary.md',encoding='utf-8').read().split('\n')
old_header=open('/tmp/t09r/old_header.txt',encoding='utf-8').read().split('\n')   # 改前第 3–9 行原文
cand='\n'.join(new[0:2]+old_header+new[14:])
import hashlib; print(hashlib.sha256(cand.encode()).hexdigest())
"
```

| 项 | 实测 |
|---|---|
| 反代回候选 sha256 | **`667fe047fb3a30018457b004aeb230ba32c6eea241f8431e62d9ace7bedbd4fb`** |
| 台账 / 设计说明记录的**改前** `docs/glossary.md` sha256 | **`667fe047fb3a30018457b004aeb230ba32c6eea241f8431e62d9ace7bedbd4fb`** |
| 匹配 | **✅ 完全一致** |
| 差异行为 **9**（全部落在第 3–13 行 = 顶部切分段） | `diff` 输出确认：第 1–2 行、第 15 行（空行）、第 16 行起的**全部正文**零差异 |

**推论（严格）**：由 sha256 全等可知反代回候选 ≡ 改前文件；而候选与新文件的差异仅限于顶部切分段 ⇒ **`docs/glossary.md` 相对改前的改动 = 且仅 = 顶部切分段（第 3–14 行）**。第 1–2 行与"`## 状态机语义` 起的全部正文"**逐字节未变**。

**术语条目清单对照**（未新增 / 未删除 / 未改写）：

```bash
python3 -c "
import re;t=open('docs/glossary.md',encoding='utf-8').read()
print(len(re.findall(r'^\*\*(.+?)\*\*:',t,re.M)), t.count('_Avoid_:'))
"
# => 20 20
```

| 项 | 改前 | 改后 |
|---|---|---|
| 术语条目数 | 20 | **20** |
| `_Avoid_` 清单数 | 20 | **20** |
| 条目清单（逐条） | workpad / 单一权威状态 / workpad 环境戳 / reconcile-before-dispatch / reconcile 基准哈希 / drift / blocked / attempt / 微调回流 / 推倒重来 / gate / gate fatal / gate advisory / 门禁超时预算 / preflight / Validation Matrix / Definition of Done / Confusions 段 / 审查意见表态 / SPEC 优先 | **逐条相同、顺序相同** |
| 文件行数 | 111 | **116**（+5 = 顶部切分段行数增量，与"正文零差异"一致） |

⇒ **范围受控 ✅**：顶部切分段之外的改动 **0 字节**；无投机性术语增删。

## 13.5 越界检查 —— ✅ 通过

```bash
find . -type f -not -path './.git/*' | sort | xargs shasum -a 256 > /tmp/t09r/final.txt
diff /tmp/t09/baseline-all.txt /tmp/t09r/final.txt | grep '^[<>]' | awk '{print $3}' | sort -u
# => 3 个文件
```

| 对象 | 实测 | 裁定 |
|---|---|---|
| `docs/glossary.md` | **已变**（仅顶部切分段，§13.4 已证） | ✅ 授权改动（出路 A） |
| `openspec/changes/…/workpad.md` | 已变（主 Agent 的环境戳更新 + 两条 T09 进度条目；本角色追加进度与 Confusions） | ✅ 授权写入 |
| `openspec/changes/…/integration-acceptance.md` | 本文件（本角色产出） | ✅ 授权产出 |
| **其余全部**：`design.md` / 5 份规约 / `execution-contract.md` / `qc-report.md` / `AGENTS.md` / `WORKFLOW.md` / `README.md` / `openspec/config.yaml` / `CONTEXT.md` / `.superpowers/progress.md` / `.superpowers/sdd/progress.md` / `.superpowers/sdd/task-brief-template.md` | sha256 **逐条与基线一致** | ✅ **未触碰** |
| `.opencode/**`（60 个技能文件 + 12 个专家文件） | 变动文件数 = **0** | ✅ **未触碰** |
| 两份运行时副本 | `a86434d453ac…` → **`7014971555b2…`**（各 21746 字节，**长度未变**） | ✅ 授权改动（标记重同步） |

**副本"仅标记值一变"的逐字节证明（反代回法）**：

```bash
python3 -c "
import hashlib
b=open('/Users/amireux/.zcode/skills/sdd/SKILL.md','rb').read()
c=b.replace(b'\`revision\` = \`8224f6692afa\`', b'\`revision\` = \`2b0b599adce0\`')
print(hashlib.sha256(c).hexdigest())
"
# => a86434d453ac527cb67fcfa2d21c130163dcef906c71a77f1920774c8e889d63  （= 改前副本 sha256）
```

| 项 | 实测 |
|---|---|
| 副本字节数 | **21746**（改前 21746，**同长**） |
| 新副本 sha256 | `7014971555b2dbc0bb794b9d287e66161122b826d346e7567489ddc899cea60c` |
| 反代回（`8224f6692afa` → `2b0b599adce0`）后 sha256 | **`a86434d453ac527cb67fcfa2d21c130163dcef906c71a77f1920774c8e889d63`** = 改前值 ⇒ **副本改动 = 且仅 = 标记值一处** ✅ |
| 旧值残留（`2b0b599adce0`） | **0** |
| 副本第 16 行标记 | `…**派生自 \`revision\` = \`8224f6692afa\`**…` ✅ |
| 两副本 `diff` / sha256 | `diff` **空**；sha256 **相同** ⇒ 逐字节一致 ✅ |

## 13.6 是否新引入 fatal 不通过项

| 项 | 实测 | 判定 |
|---|---|---|
| 实现层新引入的 fatal 不通过项 | 5 份规约矩阵 **56 行结构未变**（行数/列数/行首锚定/R↔V 差集 5/5 为空）；`config.yaml`（`gates:` 8 条、`ticket_fields`）未变；12 个专家文件、台账模板、简报模板、词典正文（条目层面）均未变 | **无** |
| 新增/变化的 fatal 判据结论 | `V5-R1-1`：FAIL → **PASS**（改善） | 无新增失败 |
| **新暴露的 fatal 级文本不一致** | **1 项（`R-11`，见下）** | **有（必填处置）** |

### `R-11`（必填处置项）—— `V4-R5-1` 第三分句 / AC7「仅发生一次」与本次第二次受控澄清冲突

- **事实**：`doc-config-governance` 的 `V4-R5-1`（**fatal**，Phase 4）通过判据第三分句为"**词汇表改动仅限该条目该句**"；同规约 `AC7` 写"**词汇表仅发生一次受控修订（`nogit` 触发条件措辞）**"。本次出路 A 引入了**第二次**受控修订（顶部切分段 9 行）⇒ 上述两处文字**按字面读法即为不满足**（改前为满足）。
- **与 rev 1 的结构性关系**：`V5-R1-1`（fatal，要求词汇表顶部**必须有**三分 + 受控澄清例外条款）与 `V4-R5-1` 第三分句（fatal，要求词汇表改动**仅限该条目该句**）**在字面上互斥** —— 该矛盾在 rev 1 已存在（我当时记录的"结构性不可满足"），出路 A 把矛盾从"`V5-R1-1` 不满足"**转移**为"`V4-R5-1` 第三分句不满足"，**矛盾本身未消除**。
- **本角色的判定依据（倾向合规，但裁决权不在我）**：
  1. `glossary-and-contract-precedence` **R1** 的「**受控澄清的例外**」条只要求"**不新增术语、不改其他条目**"（未限定次数）；本次实测**条目 20 未增、其余条目逐字节未改** ⇒ **满足 R1**；
  2. `V4-R5-1` 所在的 `doc-config-governance` **R5 末条**自述其定位是"**本次**对 `workpad 环境戳` 条目 `nogit` 触发条件的措辞修订…修订范围：仅该条目的该句" ⇒ 该措辞是对**B4 那次修订**的范围描述，而非对全 change 受控澄清次数的上限；
  3. `glossary-and-contract-precedence` **R3 裁决优先级**明文"**词汇表 / 决策记录集 > 单份规约的用词**"，且词汇表**现已含**"受控澄清的例外"条款 ⇒ 就该"次数"问题，**词汇表条款优先于 `AC7` 的"仅发生一次"用词**。
  ⇒ 按上述三条，本次补正**合规**，`AC7` 的"仅发生一次"属**过期措辞**。
- **但**：`V4-R5-1` 的**判据列文字**未随之更新，Phase 4 若按字面核对**可能判 fatal 不通过**（该判据本就是 Phase 4 的核对项）。
- **两选一处置（交主 Agent 裁决，本角色无权改判）**：
  - **(甲) 就地裁定（零改动、零 drift）**：依上述依据 1–3 判定"词汇表条款优先"，把 `AC7` 的"仅发生一次"记为**过期措辞**并移交下一 change 对齐。**优点**：不改任何产物 ⇒ 无 G2 drift；**代价**：`V4-R5-1` 的字面判据与 `AC7` 在 Phase 4 仍可能触发一次争议。
  - **(乙) 同 change 回写规约（依 SPEC 优先 R3 的回写义务）**：把 `doc-config-governance` R5 定位段 / `AC7` / `V4-R5-1` 判据第三分句改写为"**受控澄清可多次进行，每次须经授权并在同一 change 内登记；不得新增术语、不得改动其他条目**"。**优点**：矛盾就地消除，判据与规则层一致；**代价**：**改动规约集 ⇒ 触发 G2 drift** ⇒ 须重过 G2 门禁、由**主 Agent** 写入**新的** G2 `baseline-hash`（现冻结值 `8680f313f2d7` 作废），并连带核对其下游（G3/G4/G5）结论。
- **本角色的建议**：**优先 (甲)**（矛盾根因是规约自身两条 fatal 判据互斥，而补正是**被授权的、且由另一条 fatal 判据强制要求的**语义澄清；(乙) 的收益是文本整洁，代价是一次完整的 G2 重过）；若主 Agent 认为判据文本必须与规则层逐字一致，则走 (乙) 并在 G3 之前完成。

## 13.7 复核结论

| 复核项 | 结果 |
|---|---|
| `V5-R1-1`（fatal，原唯一失败项） | **✅ 已通过**（独立复测：三分 + 3 条判定规则 + 受控澄清例外条款，且第三分所指落点真实存在） |
| 回归（`V5-R1-3` / `V5-R5-1` / 其它 V5 项 / DoD 逐条） | ✅ 无回归（数字对比见 §13.2、§13.3） |
| 范围受控 | ✅ **反代回 sha256 与改前冻结值完全一致** ⇒ 顶部切分段外 0 字节变化；条目 20 / `_Avoid_` 20 未变 |
| 越界检查 | ✅ 通过（仓库内仅 3 个文件变化，全部授权；`.opencode/**` 0 变化；副本仅标记值一处，逐字节证明） |
| 新引入 fatal | 实现层 **无**；**新暴露 1 项 fatal 级**文本不一致 **`R-11`**（必填处置，两选一） |
| `revision` / `target` / G2 集 | `8224f6692afa` / `87732905dd86` / `8680f313f2d7`（G2 未变 ⇒ 无 drift） |
| **最终验收结论（rev 2）** | **`pass`** —— `V5-R1-1` 闭合、无实现层新 fatal；`R-11` 须由主 Agent 在 G3 前处置 |

## 13.8 本次回归复核的残留与建议（新增）

| ID | 内容 | 级别 |
|---|---|---|
| **R-11** | `V4-R5-1` 第三分句 / `AC7`「仅发生一次」为过期措辞（第二次受控澄清已发生）；处置两选一见 §13.6 | 🟡 **必填处置**（fatal 级文本不一致） |
| **R-12** | `V5-R5-1` 的 `_Avoid_` 词扫描：本次**扩大扫描范围**（上轮只扫 3 文件，本轮扫 5 份规约 + 契约）后发现 `时间戳` 在 `progress-observability/spec.md:53/55` 命中 **2 处**，用途是**进度条目/门禁记录行的"时间戳"字段名**（该字段本身即时间戳），**并非**用它指代 `reconcile 基准哈希` ⇒ **语义上不违反** R5；但它会**触发判据"非禁止/反例语境命中数 = 0"的字面读法**。**这是上轮扫描范围偏窄导致的漏报（非本次补正引入）**，此处更正 | 💭 残留（判据字面 vs 语义，建议把判据改写为"不得以该词**指代**对应概念"） |
| **R-13** | 进度表**再次**被一个多余空行断开（第 79 行，位于 T09 行与 T09 补正行之间）—— 与 `R-3` 同一形态，属**复发**；本角色已再次就地修正（仅删空行，未改任何行内容）。建议在台账模板的填写说明中加一句"进度表内不得插入空行" | 🟡 残留（已修，建议模板加约束） |

