mengjialedeMacBook-Pro:/Users/mjl/.zcode/workspace/default/openspec-workflow@1950a67d4c9a
mengjialedeMacBook-Pro:/Users/mjl/.zcode/workspace/default/openspec-workflow@0b46e72cd4f7
target=/Users/mjl/.zcode/workspace/default/openspec-workflow@87732905dd86
change=criterion-authorship

> **本文件 = 本 change 的唯一持久台账（workpad）**。恰好一份，**只编辑不新建**；**禁止另发总结文件**。
> 形状由台账模板固定；写入权：**门禁记录行仅主 Agent**；**进度条目与 `Confusions` 段由派发中的专家追加，且限自身被派发 ticket 的区段**。
> 状态唯一性：change 的运行状态**只存在于本台账**。

## 门禁记录

| gate-id | 被审产物集 | baseline-hash | 结论 | mode | attempt | 时间戳 |
|---------|-----------|---------------|------|------|---------|--------|
| G0 | 变更清单 + 提案 + 领域模板（`CONTEXT.md`，本次无改动）+ 本次新增决策记录 | f4e2cbd47840 | pass | — | 1 | 2026-09-23T10:27+0800 |
| G2 | 规约集（本 change 全部 spec：1 新增 + 4 delta）+ 契约 + 设计说明 | 2c3acfd3c877 | pass | — | 1 | 2026-09-23T10:29+0800 |
| G0 | 同上（**重过**：Phase 3 的 T03 编辑了 `design.md`（受控修订记录节）⇒ G0 的被审产物集被改动 ⇒ 本门禁作废） | 2a6680912e3c | pass | — | 2 | 2026-09-23T10:30+0800 |
| G2 | 同上（**重过**：两处原因 —— ① T02 修改了本门禁自身的**被审产物集定义**（`artifacts` 与 `paths` 新增验收样本集）② T03 编辑了作为设计说明的 `design.md`。二者都改动被审产物集 ⇒ 本门禁作废） | c1ba56b5f8ea | pass | — | 2 | 2026-09-23T10:30+0800 |
| G3 | 规约集 + 契约 + 实现产物集（契约中各 ticket 的落地文件清单去重；本 change = 14 个成员） | b1e2c6817cbf | pass | — | 1 | 2026-09-23T10:32+0800 |
| G4 | 实现产物集 + 规约集（含 `review-report.md`） | 971aafd44e94 | pass | — | 1 | 2026-09-23T10:33+0800 |
| G5 | 归档目录内容清单（**不含 `workpad.md`** —— 台账是状态载体而非产物）+ 同步结果（5 份：1 新增 + 4 更新的共享规约） | d41cd359827e | pass | — | 1 | 2026-09-23T10:34+0800 |

> **环境戳的旧值保留行**（依据台账纪律 ⑨）：本 change 开工时为 `0b46e72cd4f7`；本 change 改动规则层规则后按同一聚合算法复算为 `1950a67d4c9a`。

> **同门禁多行的语义**：重过门禁 ⇒ 追加新行（历史行保留供追溯）；**只有每个门禁的最新一行是当前生效的基准**，校验器只复算该行。
> **本次两次重过的性质不同，值得分别记明**：G0 的重过是"被审产物被改动"的**典型 drift**；G2 的重过还包含一种更少见的形态 —— **门禁修改了自己的被审产物集定义**（T02 往 `paths` 里加了新产物）⇒ 该门禁此前的通过**自动作废**。这一形态此前未被显式记录过。

> G0 已通过（Phase 0 三项待裁决全部闭合：新专家置于何处 → 裁决 D；是否进 `G2` → 裁决 E；命名与术语边界 → 裁决 F）。被审产物集由配置清单的 `G0.paths` 展开，哈希由**主 Agent** 写入、可按文复算。

## 进度

| change | phase | agent | ticket | attempt | 动作 | 时间戳 |
|--------|-------|-------|--------|---------|------|--------|
| criterion-authorship | 0 | `product-manager` | — | 0 | Phase 0 对齐（进行中）：确认系统性缺陷 = **全部验收标准的作者都是 Phase 1 架构师本人，而 Phase 2 只核对其格式与覆盖**；就"由谁保证验收标准的语义质量"提议三案 | 2026-09-23T10:22+0800 |
| criterion-authorship | 0 | `product-manager` | — | 0 | **裁决 A 已定（用户明确选择，非"接受推荐"）**：选"**新增第 13 个专家**"承担验收标准编写。已枚举其代价清单（规则层与规约层共 **13 处**判据数字须同 change 修订，其中 **3 处为 `fatal` 验证项判据**：`V2-R6-1` / `V4-R4-2` / `V3-R3-3`；另 **2 处历史陈述明确不改**：ADR-0004 与只读归档）。代价清单落在 `design.md` §2.2 | 2026-09-23T10:24+0800 |
| criterion-authorship | 0 | `product-manager` | — | 0 | 产出 Phase 0 决策记录（`design.md` §2 裁决 A/B/C）与三项待裁决项（§3.1 新专家置于何处 / §3.2 新产物类的命名与术语边界 / §3.3 是否进 `G2` 被审产物集） | 2026-09-23T10:24+0800 |
| criterion-authorship | 0 | `product-manager` | — | 0 | **裁决 D 已定（用户明确选择）**：新专家置于 **Phase 1 内协同** —— 阶段数保持 **6**，不触碰"阶段数 / 阶段名"这个七事实之一的唯一权威落点，因此 **`V4-R1-2` 的核对对象不受影响**；形态与既有先例同构（Phase 1 不单设门禁、其验收由 `G2` 承担） | 2026-09-23T10:26+0800 |
| criterion-authorship | 0 | `product-manager` | — | 0 | **裁决 E 已定（由裁决 D 机械推出，非独立偏好）**：新产物**进** `G2` 被审产物集 —— 否则该角色产出无门禁承接。连带四项要求：产物注册表（含 `required`+`path`）、执行文档 Phase 1 产物段、新专家边界「输出」行、`G2` 的机器可读 `paths` glob —— 即 `declaration-integrity` 的 R2 三重声明纪律**第二次应用**，本次须在 Phase 1 一次做对 | 2026-09-23T10:26+0800 |
| criterion-authorship | 0 | `product-manager` | — | 0 | §3 收窄为**一项**待裁决（新产物类的命名与术语边界）。**议题移交下一轮**：命名确定后 Phase 0 即可闭合，随后按已闭合的裁决机械展开 Phase 1 | 2026-09-23T10:26+0800 |
| criterion-authorship | 1 | `engineering-software-architect` + `testing-acceptance-author` | — | 0 | Phase 1：主责产出 `proposal.md` / `design.md` / `tasks.md` / `execution-contract.md` / 1 份新增 capability 规约 + **4 份 delta 规约**；**协同产出者产出本 change 的首个「验收样本集」**（`acceptance-samples.md`，覆盖 8 条判据 × 正常与异常两侧）—— 本 change 因而是它自己新引入的产物类的**第一个实例**。**Phase 1 期发现并修复一处自指判据缺陷**：`V7-R4-1` 初稿要求"检索旧形态命中数为 0"，而承载该判据的规约自身必须引用旧形态才能描述判据 ⇒ 判据必然自我失败；已修为"检索范围排除三项"（与既有"章节存在性必须行首锚定、不得全文子串搜索"是同类问题的镜像） | 2026-09-23T10:29+0800 |
| criterion-authorship | 3 | `engineering-backend-architect` | T01 | 1 | T01：新增第 13 个专家（验收样本作者）；规则文档专家清单 12→**13** 并**标注本仓库自建**（上游专家库无对应人设）；Routing Rules 的 Phase 1 行补协同专家。`verify.py experts` 报告 **13/13** 全类目命中，阶段数保持 **6** | 2026-09-23T10:29+0800 |
| criterion-authorship | 3 | `engineering-backend-architect` | T02 | 1 | T02：新产物四重声明 —— 配置清单产物注册表（`required`+`path`）、G2 的机器可读文件集合（glob）、执行文档 Phase 1 产物段、新专家边界「输出」行；并写明 Phase 3 的**消费关系**（"以验收样本集为测试的来源"）。**连带发现一种更少见的 drift 形态**：本 ticket 修改了被审门禁**自身的产品集定义** ⇒ 该门禁此前的通过自动作废 | 2026-09-23T10:29+0800 |
| criterion-authorship | 3 | `engineering-backend-architect` | T03 | 1 | T03：词汇表新增「验收样本」条目（含定义 / 实例化关系 / 与双向样本的目的差异 / 反例清单）；把「双向样本」`_Avoid_` 中的"测试用例"改为**指向**新术语（消解两条忌用规则对同一词的**相反指示** ⇒ 判据二义）；在设计说明新增 **3.5 受控修订记录**节登记授权事实与范围。计数由 24/24 变为 25/25（本仓 grep 口径），**相对基线 +1/+1** | 2026-09-23T10:30+0800 |
| criterion-authorship | 3 | `engineering-backend-architect` | T04 | 1 | T04：规则层与工具层剩余 4 处数字修订（执行文档命令表行 / 校验器 docstring / 校验器代码注释 / 不变量清单说明文字）。**只改措辞、未动类目**（遵守该文件自身的红线）。核验：规则层与工具层旧形态命中数 = **0** | 2026-09-23T10:30+0800 |
| criterion-authorship | 3 | `engineering-backend-architect` | — | 1 | **G3 阶段出口**：`python3 scripts/verify.py all` 需要 G0/G2 重过（见下）后方可全绿；`specs` 检查 **11 份规约** PASS、`experts` **13/13** 命中、`skills` 技能库字节级未改。**未回滚的临时改动：无** | 2026-09-23T10:30+0800 || criterion-authorship | 4 | `engineering-code-reviewer` | — | 1 | Phase 4 双轴审查：两轴均执行；Standards 轴 3 🟡 + 2 💭（无阻塞）；Spec 轴 5 条 Requirement 逐条符合、无遗漏、无 scope creep；两轴各含「本轴未覆盖」段并显式声明已知空白。**本轮最有价值的发现是一处工具缺陷**：`selftest` 的 5 个夹具因上一 change **归档**而路径失效 ⇒ 夹具抛异常、循环中断、**余下夹具静默不跑**（好样本仍全过、已跑的仍被抓，只是数量从 17 悄悄变为 12）；经「运行时条数 vs 源码条数」比对后发现，已修为「夹具自带合成 change」，17/17 全部被抓。结论 `pass`，基线 `971aafd44e94` | 2026-09-23T10:33+0800 |
| criterion-authorship | 5 | `engineering-technical-writer` | — | 1 | Phase 5 归档与同步：① 同步 **5 份**规约至共享规约目录（1 新增 + 4 更新，`status` → `synced`）—— 被修订的判据数字与新增的双向样本小节随之生效；② change 目录归档、清单置 `archived`；③ 环境戳按纪律 ⑨ 更新并保留旧值；④ 写入 G5 基线 `d41cd359827e`。**发现一处流程缺口**：本 change 的 `.openspec.yaml` 清单**此前未被任何 ticket 要求产出**（它不在配置清单的产物注册表中）⇒ 归档时才发现缺失，已补；该缺口本身登记为遗留项 | 2026-09-23T10:34+0800 |

### Confusions

- **（未解决）Phase 0 的"决策记录"载体与 G0 被审产物集的循环**：`G0` 的被审产物集含「本次新增决策记录」，其实际载体是 `design.md`；而 `design.md` 同时是 `G2` 的被审产物集成员（作为设计说明）。⇒ `design.md` 在 `G0` 之后不得再被修改，否则 `G0` 的基准哈希失效并级联。本 change **有意利用**该性质：把全部 Phase 0 裁决一次性写入 `design.md`，再在某次 G0 复算中定稿。同一张力已在 `declaration-integrity` 的质检报告中登记为观察项 💭-2，**本次是它的第二次出现** ⇒ 若再有第三次，宜由触及状态机语义的 change 收口（登记触发条件 = 第三次出现时）。
- **（未解决）`V4-R5-1` 与 `V6-X-1` 的词汇表计数基线是"本次基线"而非活值**：两者都写死"本次基线 20 / 20"。本次若新增术语（§3.2 的两条路径都会新增），这两条 `fatal` 验证项的基线必须同 change 修订 —— 但它们的措辞是"**本次**基线"，语义上指**该 change 的**基线。若不做修订、仅在报告中声明"基线已变"，会构成静默失效。**处置**：列入 Phase 1 的契约，作为一张必须交付的 ticket。
- **（已解决）代价清单的完备性**：初查只找到 12 处，复查时补上 `progress-observability` 的 `V3-R3-3`（第三条被数字焊死的 `fatal` 验证项）。**如何解决**：改为对"12"这一数字在整个规则层与规约层做全量检索，而非依赖记忆枚举。
