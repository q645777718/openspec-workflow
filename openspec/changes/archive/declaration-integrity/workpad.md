mengjialedeMacBook-Pro:/Users/mjl/.zcode/workspace/default/openspec-workflow@0b46e72cd4f7
mengjialedeMacBook-Pro:/Users/mjl/.zcode/workspace/default/openspec-workflow@eea09d9b5030
target=/Users/mjl/.zcode/workspace/default/openspec-workflow@87732905dd86
change=declaration-integrity

> **环境戳的旧值保留行**（依据台账纪律 ⑨：更新必须保留旧值一行供追溯）：本 change 开工时为 `eea09d9b5030`；本 change 改动规则层规则（规则文档 / 执行文档 / 配置清单）后，按同一聚合算法复算为 `0b46e72cd4f7`。

> **本文件 = 本 change 的唯一持久台账（workpad）**。恰好一份，**只编辑不新建**；**禁止另发总结文件**。
> 形状由台账模板固定；写入权：**门禁记录行仅主 Agent**（唯一写者）；**进度条目与 `Confusions` 段由派发中的专家追加，且限自身被派发 ticket 的区段**。
> 状态唯一性：change 的运行状态**只存在于本台账** —— 规约、契约、报告一律是**产物**，不是状态载体。

## 门禁记录

| gate-id | 被审产物集 | baseline-hash | 结论 | mode | attempt | 时间戳 |
|---------|-----------|---------------|------|------|---------|--------|
| G0 | 变更清单 + 提案 + 领域模板（`CONTEXT.md`，本次无改动）+ 本次新增决策记录 | c956ca427e7d | pass | — | 1 | 2026-09-23T10:13+0800 |
| G2 | 规约集（本 change 全部 spec）+ 契约 + 设计说明 | 3d56e7ea7dd8 | pass | — | 1 | 2026-09-23T10:13+0800 |
| G2 | 同上（**回写后重过**：T03 实现期发现 `V6-R3-1` 判据不可满足，按 SPEC 优先回写规约 ⇒ 改动被审产物集 ⇒ 本门禁作废，重过并写入新基准哈希） | 736b4aaee7fd | pass | — | 2 | 2026-09-23T10:18+0800 |
| G3 | 规约集 + 契约 + 实现产物集（契约中各 ticket 的落地文件清单去重；本 change = 9 个成员） | 28c3b59ac70d | pass | — | 1 | 2026-09-23T10:19+0800 |
| G4 | 实现产物集 + 规约集（含 `review-report.md`） | ebc72cdfb3f1 | pass | — | 1 | 2026-09-23T10:20+0800 |
| G5 | 归档目录内容清单（**不含 `workpad.md`** —— 台账是状态载体而非产物，故排除以断开"哈希覆盖自身"的循环）+ 同步结果（共享规约目录新增 `pipeline-declaration-integrity` 规约） | 4c99ca288bff | pass | — | 1 | 2026-09-23T10:20+0800 |

> G0 的被审产物集 = 变更清单（`proposal.md`）+ 提案 + 领域模板 + 本次新增决策记录（`design.md` §2）；G2 = 规约集 + 契约 + 设计说明。两处哈希均由主 Agent 写入，算法见执行文档「阶段进入协议」节。
> **同门禁多行的语义**：重过门禁 ⇒ **追加新行**（历史行保留供追溯）；**只有每个门禁的最新一行是当前生效的基准**，校验器只复算该行。G2 的两行即该形态的首个实例（attempt 1 的历史行不复算）。

## 进度

| change | phase | agent | ticket | attempt | 动作 | 时间戳 |
|--------|-------|-------|--------|---------|------|--------|
| declaration-integrity | 0 | `product-manager` | — | 0 | Phase 0 对齐：用户以 `/sdd` 指令确认「按三份评估报告整理的内容做工作流内容补全」为本次范围权威；记录范围裁决与假设（见 `design.md` §2） | 2026-09-23T10:10+0800 |
| declaration-integrity | 1 | `engineering-software-architect` | — | 0 | Phase 1：产出 `proposal.md` / `design.md` / `tasks.md` / `specs/pipeline-declaration-integrity/spec.md` / `execution-contract.md`；12 个新增验证项 + 被修改的 `V3-R6-1` 全部成对给出双向样本（13 对） | 2026-09-23T10:10+0800 |
| declaration-integrity | 2 | `project-manager-senior` | — | 1 | Phase 2 质检：五项 `fatal` 机械核对项全部 PASS；语义项逐条给出原文依据；结论 `pass`。首轮内一次自修正（DoD advisory 固定条目未逐字命中 ⇒ 就地改为合规形态，发生在裁决之前、未动 Requirement/矩阵/样本，故不构成 `return`） | 2026-09-23T10:13+0800 |
| declaration-integrity | 3 | `engineering-backend-architect` | T02 | 1 | 实现 T02：「设计说明」三重声明补齐（配置清单产物注册表 + 执行文档 Phase 1 产物段 + 架构师边界「输出」行）⇒ 关闭 G2 被审产物集含未声明路径产物的洞 | 2026-09-23T10:14+0800 |
| declaration-integrity | 3 | `engineering-backend-architect` | T03 | 1 | 实现 T03：派发载荷收口为唯一清单并删除「输出契约」幽灵引用（规则层命中数 0）；编排者改为链接引用。**实现期发现两处**：① 契约原写的"同步更新设计说明两处"落在**只读归档**，实现范围修正为仅改执行文档与编排者；② `V6-R3-1` 判据不可满足（"任务"/"方法论技能"既非资产角色名亦非契约字段）⇒ 按 SPEC 优先**回写规约**（新增"条目形态"规则 + 同步判据与 `AC3`），回写触发 G2 作废 | 2026-09-23T10:15+0800 |
| declaration-integrity | 3 | `engineering-backend-architect` | T04 | 1 | 实现 T04：评审员边界改为**显式归属句**（诊断单归 `testing-reality-checker`）；提交动作声明主辅（主责 = 实现专家）；排他声明的通道枚举收窄为已定义通道；规约集登记「正确性缺陷 / 安全漏洞无归属角色」为**已知空白**（含类别枚举 + 触发条件 + 遗留风险移交） | 2026-09-23T10:16+0800 |
| declaration-integrity | 3 | `engineering-backend-architect` | T05 | 1 | 实现 T05：契约必填字段增 `执行者`；执行文档写入切片性质判定规则（锚 = 落点文件集）+ 双栈必拆票 + 排除自由裁量 | 2026-09-23T10:16+0800 |
| declaration-integrity | 3 | `engineering-backend-architect` | T06 | 1 | 实现 T06：规则层与执行层均显式声明 **Phase 3 串行**、并行派发不被承认、文件不相交的用途收窄；四个"按需"支援角色各补 `advisory` 触发判据（规则文档专家清单节） | 2026-09-23T10:17+0800 |
| declaration-integrity | 3 | `engineering-backend-architect` | T01 | 1 | 实现 T01：执行文档声明"不承认自发声明的偏离元数据字段"+ 规则变更类 change 走完整流水线；规则层追加"门禁不存在旁路""派发是串行的""报告不成立的唯一后续动作""归属完整性"四条硬约束；规约集登记**既有偏离**（5 个归档 change 中 **4** 个声明"不启动门禁"，该字段在四处均无定义 ⇒ 判无效、不追溯改写、遗留风险移交） | 2026-09-23T10:17+0800 |
| declaration-integrity | 3 | `engineering-backend-architect` | T07 | 1 | 实现 T07：校验器新增 `workpad` 与 `reports` 两个子命令并接入全量入口；配置清单为 G0 / G2 / GB / GC 声明被审产物集文件集合（`paths`），G3 / G4 / G5 / GA **如实声明为不可复算**。**实现期发现并修复自身设计缺陷**：首版对同门禁的所有历史行复算哈希 ⇒ 重过门禁后历史行被永久误报为 drift；改为**只复算每个门禁的最新行**。该缺陷由 `workpad` 子命令在真实数据上抓出（自然发生的必失败样本） | 2026-09-23T10:18+0800 |
| declaration-integrity | 2 | `project-manager-senior` | — | 2 | **G2 重过**（drift 后）：回写后的规约集 + 契约 + 设计说明重跑机械核对（`specs` PASS / 六列齐备 / R↔V 差集为空 / 无路径无代码片段 / 双向样本成对 / DoD 三条固定项逐字命中）⇒ 结论 `pass`，写入新基准哈希 `736b4aaee7fd` | 2026-09-23T10:18+0800 |
| declaration-integrity | 3 | `engineering-backend-architect` | — | 1 | **G3 阶段出口**：全量校验器 `8/8 通过`；`selftest` 好样本全过（8 项检查）+ **17 个坏样本全部被抓**（含本次新增的 drift / 缺返工模式 / 时间戳回退 / 结论越域 / 缺被审产物集 5 例）；写入基准哈希 `28c3b59ac70d`。**未回滚的临时改动：无**（本次未做临时性验证改动） | 2026-09-23T10:19+0800 |
| declaration-integrity | 4 | `engineering-code-reviewer` | — | 1 | Phase 4 双轴审查：两轴均执行；Standards 轴 1 🟡 + 2 💭（无阻塞）；Spec 轴 7 条 Requirement 逐条符合、无遗漏、无 scope creep；**两轴各含「本轴未覆盖」段**，通道枚举只含已定义通道并显式声明正确性/安全类问题的已知空白；3 处偏差（契约指令更正 / 规约回写 / 运行时副本降级）全部留痕；结论 `pass`，写入基准哈希 `ebc72cdfb3f1` | 2026-09-23T10:20+0800 |
| declaration-integrity | 5 | `engineering-technical-writer` | — | 1 | Phase 5 归档与同步：① delta 规约同步至**共享规约目录**（`status: spec'd` → `synced`）；② change 目录归档至 `openspec/changes/archive/`，清单状态置 `archived`；③ 台账环境戳按纪律 ⑨ 更新并**保留旧值一行**（`eea09d9b5030` → `0b46e72cd4f7`）；④ 写入 G5 基准哈希 `4c99ca288bff`。**运行时副本未同步**（路径位于用户作用域且本机不存在）⇒ 按降级条件处理：本变更**在运行时不生效（死文档状态）**，作为遗留风险 L-1 移交 | 2026-09-23T10:20+0800 |

### Confusions

- **（已解决）Phase 0 的「用户确认」口径**：规则要求 G0 的"用户确认 shared understanding"必须由用户给出、agent 不得代答。本次的用户输入是一条 `/sdd` 指令 + 一句范围授权（"按以上整理出来的内容进行工作流内容补全"），未逐项拍板。处置：**按用户的显式授权把三份评估报告认定为范围权威并记录假设**，同时把"范围之外的裁决项"单独列出待用户拍板（`design.md` §3）。依据：执行文档 Phase 0 的 `blocked` 禁止条款 —— 能在**显式记录假设**的前提下继续推进时禁止声明 `blocked`。
- **（未解决）三份评估报告的定位**：它们位于规则集**之外**（`/Users/mjl/.zcode/workspace/default/openspec-workflow-优化评估*.md`），却承担了本次变更"问题陈述"的职能。若后续希望它们成为**可追溯的输入**，需裁决其是否应移入仓库（如 `docs/` 下）。当前处置：`proposal.md` 逐条复述其结论，使报告本身不必成为依赖。
- **（已解决）"测试用例"概念的引入被排除在本次范围外**：依据 `docs/glossary.md` 的 `双向样本` 条目把「测试用例」列为 `_Avoid_`，且 `V4-R5-1`（fatal）要求词汇表条目数与基线 20/20 一致 —— 新增术语会使该基线失效。故本次**不引入新术语**，相关议题（测试案例归属、人工放行门禁）列为范围外并附裁决建议。
