# 源材料摘录（指令 B + 共同纪律）

第 0 节 · 共同纪律（每份指令都要带上）
仓库根：/Users/amireux/Documents/project/openspec-workflow

开工先读：AGENTS.md、WORKFLOW.md、docs/glossary.md、openspec/config.yaml、scripts/invariants.json、本指令点名的模板、scripts/verify.py 里的 SUBCOMMANDS / ALL_CHECKS / ADVISORY_CHECKS / selftest / _cc_case / build_fixture。

硬约束

单一权威：AGENTS.md 只写「谁做 / 是否阻断」，WORKFLOW.md 只写「步骤 / 超时」，docs/glossary.md 只写术语定义，openspec/config.yaml 只写机器可读值。同一事实不得两处各写一半。
不改 .opencode/skills/**：上游技能是快照，verify.py skills 有树哈希基线。能力 D 只落模板 + 规则 + 校验器。
新增校验子命令八件套：① check_xxx(root, cfg, report)；② 注册 ALL_CHECKS；③ 注册 SUBCOMMANDS；④ 归入 OPENSPEC_SEGMENT 或 BUSINESS_SEGMENT；⑤ advisory 则入 ADVISORY_CHECKS；⑥ WORKFLOW.md 命令表加一行（名字只能匹配 [a-z][a-z-]*）；⑦ selftest 加「变异样本 → 该检查必须 FAIL」；⑧ 命令 + 原始输出存进本 change 的 evidence/。
判据可达性双入口：新子命令必须同时出现在 ① WORKFLOW.md 命令表 和 ② 它所指阶段的检查项段。只做 ① 视为未接线。
规则变更 DoD：至少一份规约的 Definition of Done 含「运行时副本已同步，且其派生标记的 revision 已更新」。同步必须在规则集末次写入之后：先跑 python3 scripts/verify.py revision 取当前值，再改 runtime-skills/sdd/SKILL.md 与 runtime-skills/workflow-conductor/SKILL.md 的标记；revision 与 copies 必须 PASS。不要手算 revision。
当前工作区已有这两个文件的 revision 标记未提交改动：不要回退，也不要在规则集末次写入前定稿；每个 change 收尾按 revision 的当前值重写。
产物集：proposal / clarify / assumptions / open-questions / requirements-decomposition / human-brief / design / selection-matrix / architecture / architecture-fitness / constituent-depth / acceptance-samples / equivalence-inventory / acceptance-attack-list / test-strategy / execution-contract / tasks / specs/<name>/spec.md / qc-report / review-report / workpad / evidence/**。以 verify.py presence 与 completion 为准；缺项必须在 workpad 的 ### 申报（删除 / 改名） 段申报。
范围闭包：proposal.md 必须有 ### 1.0 源材料条目清单（编号化）与 ### 1.1 全量映射表；本指令每条落点即源条目，双向差集为空。
完整流水线：Phase 0→5 全走。环境缺编排能力时可由单 agent 串演各角色，但 QC / Review 报告头必须写 isolation=degraded 并说明角色合并事实。
禁止：并行派发；自填 verified；未跑命令就写「已验证」；把路径 / 源码写进 specs；用 planned 冒充实测证据；改上游技能正文。
每个 change 收尾必绿：verify.py all、all --strict（或逐条登记 advisory 残留）、selftest、commands、workpad、specs、reports、scope。
卡住时：走 blocked 并产出三段式 brief（缺什么 / 为什么它阻塞验收 / 需要人做什么具体动作），不得伪造通过。
回传材料（每个 change 完成后原样贴回）：git status --short；python3 scripts/verify.py all 与 all --strict 的完整输出；python3 scripts/verify.py selftest 输出；python3 scripts/verify.py commands 输出；新增子命令单独运行的输出；一段「本次最不确定的三个判断」。



第 3 节 · 指令 B（第二批）
Change 名：evidence-based-selection-order

目标：默认本地优先；外查只在有缺口时发生，且每项外查必须回答「改变哪个选择」。借 BMad 的「架构记录 + 任务引用」做交接，不新增第二套选型文档。

落点

templates/selection-matrix.md 新增 §0 选型顺序（四步闸）。列：步 | 动作 | 退出条件 | 本次证据（命令 / 路径 / 链接） | 缺口与去向。固定四行：
① 明确决定因素：每条约束能回答「什么情况下该方案一定不合格」。
② 查本地实现：依赖版本 / ADR / 同类模块 / 部署配置 / 实际调用 / 既有测试；至少给「沿用现状」与「最小扩展」两候选，并判定是否满足硬约束。有依赖、有类名不等于适用。
③ 有缺口再外查：仅当 ② 不满足硬约束、本仓无可比实现、或结论取决于外部版本行为时触发；每项必须写「改变哪个选择」。
④ 最小实验定案：只验证最可能推翻推荐的假设；记录结果、接受的代价、改选条件。
非技术选型可 > N/A: 理由，但 ② 的「沿用现状」判定仍须一句话。
templates/design.md §3 增两列 证据来源（本地 / 外查 / 实验）、本地满足硬约束?（是 / 否 / 部分）；候选至少含「沿用现状」或「最小扩展」，除非 N/A。templates/architecture-fitness.md §3 加指针「外查触发依据 → selection-matrix §0 ③」，不复制。
scripts/verify.py 新增 selection-order（advisory，--strict 升 FAIL）：§0 存在且四步行齐；每行退出条件非空；③ 未触发须写理由、触发则每项含「改变」；候选含本地基线；Spike 结论未验证 ⇒ Kill criteria 非空。 既有 check_selection（fatal）加一条：非 N/A 时候选必须含「沿用 / 最小扩展」。
接线：WORKFLOW.md Phase 1 加 ①″ 与产出，Phase 2 加 advisory 核对项，命令表加 selection-order 行；AGENTS.md「结构影响面证据」段加决策句「选型顺序 = 约束 → 本地 → 外查 → 实验；默认本地优先；外查必须回答改变哪个选择」，advisory 类加 selection-order；docs/glossary.md 加 选型顺序、本地优先、外查触发。
selftest：删 §0 ⇒ FAIL；③ 外查证据无「改变」⇒ FAIL；候选全为外部中间件 ⇒ selection FAIL。
Non-Goals：不引入新选型文档体系；不要求每次外查；不替代 ADR。

DoD：B 自己的 selection-matrix 用 §0 落「先查本地状态表 → 再决定是否外查」；selection-order 绿；commands 41/41。


