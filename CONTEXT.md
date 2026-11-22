# Domain Glossary

> **这是一个活文档。** 术语在 grilling 会话（`/grill-with-docs`）和领域建模（`/domain-modeling`）中添加和精炼。不包含实现细节和规约——仅有领域词汇。

## 领域术语

| 术语 | 定义 |
|------|------|
| 交付链 Agent 补齐 | 在现有六阶段 OpenSpec 流水线上，对照「需求拆解→架构契约→FE/BE→测试一体化→联调诊断→发布校验」补齐专家职责与强制产物；不新增编排 Phase，不引入 ACP/Codex/LangGraph |
| 专家清单策略 A | 扩写现有 PM/架构/FE/BE 边界；仅新建缺口专家：`testing-integration`（测试一体化）、`integration-diagnosis`（联调诊断）、`release-verification`（发布校验）；`testing-acceptance-author` 仍只产验收样本集 |
| 测试一体化 | Phase 3 内、实现票之后的质量角色：接收 FE/BE 产出，生成并执行 L2/L3（接口/边界/适用时 UI）用例，产出测试报告与缺陷清单、识别联调阻塞点；**不得**自填 `verified` / 自称 G3 `pass`；L1 单测仍归实现者 TDD |
| 联调诊断 | 分析 L2/L3 失败日志，定位契约错配/参数错误，产出问题清单与修复建议并回流 FE/BE；服从联调回修环迭代上限 |
| 发布校验 | 条件触发：静态检查摘要、变更风险评估、发版前检查清单、冒烟；产出发布检查报告与冒烟结果；不声明发版则 N/A |
| Phase1 契约条件强制 | 跨 FE·BE / HTTP·MQ·事件 → design 必须含接口契约（OpenAPI 或等价）；触及持久化模型 → 必须含 DDL/迁移草案；单模块无跨端可 N/A+理由。G2 对适用项缺失判 fatal |
| 需求拆解流水线 | Phase 0：`product-manager` 须读取 PRD（或等价需求源）+ 项目知识库，产出独立「需求拆解文档」（含业务点拆解、接口清单、业务约束、风险点）；缺则不得进 Phase 1 |
| 需求源多模输入 | Phase 0 需求源可任选或组合：**A** 仓库路径（如 `docs/prd/` 或用户指定）**B** 本轮聊天/issue 归档为 `prd-input.md` **C** 外部系统（飞书/Notion 等）拉取（须已配置/授权）。知识库默认索引：`CONTEXT.md` + `openspec/specs/` + `docs/adr/` +（若有）`docs/architecture/`；外部知识库为可选扩展。对齐记录须声明本轮采用的输入模式 |
| UI 脚本条件强制 | 测试一体化：契约/拆解声明含 UI 变更 → 必须生成并执行 UI 脚本（工具不可用则 `blocked`）；纯后端/库 change → N/A+理由 |
| 发布校验声明触发 | 仅当 change/拆解/契约显式声明「需要上线/发版」时派发 `release-verification` 末票；否则 N/A |
| 诊断分流 | L2/L3 联调失败 → `integration-diagnosis`（回流 FE/BE，计入联调迭代）；已实现行为缺陷/回归 → `testing-reality-checker`（诊断单 → Phase3 修） |
| 交付链补齐 Non-Goals | V1 不做：LangGraph/ACP/Codex 运行时；不内置飞书/Notion SDK（C 模=规程+配置钩子）；不重写业务仓测试框架；Phase4 code-review 不改为测试执行角色 |
| 交付链机械门禁 | V1 **额外做**：本仓库 `verify`/`sdd-verify` 增加对需求拆解产物、契约条件声明、联调迭代槽等的机械检查（失败含 ERROR/WHY/FIX） |
| L1 单测归属 | 实现者 TDD 写主路径 L1；`testing-integration` 可增补/评审缺口单测；其主责仍为 L2/L3 生成·执行·报告·缺陷清单（不得自填 `verified`） |
| Command 式动态派发 | 机制术语 → 见 [`docs/glossary.md`](docs/glossary.md)；领域摘要：规则层动态选支援/回流专家，非外部图运行时 |
| 派发表 | 机制术语 → 见词汇表；配置清单一行一行机器可读 |
| 下一跳 Command | 机制术语 → 见词汇表；仅主 Agent 可写台账 |
| Command 派发 V1 范围 | 支援角色 + 跨阶段回流；主责路由表固定；旧按需表并入派发表 |
| Command 派发 Non-Goals | 无 LangGraph/ACP/Codex 运行时；不放宽串行/WIP=1；不发明清单外专家；不吞独立流程；V1 不做漏派语义机判 |
| 结构影响面证据 | 机制术语 → 见 [`docs/glossary.md`](docs/glossary.md)；领域摘要：架构/跨 seam 改动须有 CodeGraph 可复跑影响面记录 |
| CodeGraph 迁移契约 | 机制术语 → 见词汇表；钉版本 + bootstrap + 可再生索引，不 vendor |
| CodeGraph 索引同步 | 机制术语 → 见词汇表；init 全量，日常增量 |
| CodeGraph 接入 V1 范围 | Phase 1 + 架构体检；三触发强制；G2 advisory；openspec-init 默认接线 |
| CodeGraph 接入 Non-Goals | 不 vendor 引擎；不新造 fatal 门禁；不改 P3/P4；图谱非状态源；不引入第二套图谱产品 |
| 意图自适应摄入 | Phase 0 需求画像+REQ 追溯；`verify.py intake`/`trace`（advisory+`--strict`）；已归档 `2026-11-22-intent-adaptive-intake`（attempt=2）；规则集 revision=`54d77f713788`；运行时副本已同步 |
| 业务闭环检测 | Phase 3 跨 seam hop 表 WIRED/BROKEN + CodeGraph；技能 `business-closed-loop-check`；`verify.py closed-loop`；已归档 `2026-11-16-business-closed-loop-check` |
| 跨能力业务交互探测 | Phase 0 需求拆解强制 WHEN→THEN（或合法无联动声明），堵住「两能力并列无触发」；技能 `cross-capability-probe`；已归档 `2026-11-16-cross-capability-interaction-probe` |
| 验收完备度反偷懒 | 目标：堵住「每边界类 1 条即过门」的合法偷懒，逼近真人 QA 完备度；**不**采用「一律 ≥100 条」KPI；已归档 `2026-11-12-acceptance-coverage-anti-lazy`；revision=`e067b4839a01` |
| 验收完备度 Non-Goals | ①无一律≥100 KPI ②无混沌/变异/压测运行时依赖 ③P4 不改为测试执行 ④不新增阶段（仍 6）⑤活库不绑云服务、只要仓内可版本管理（**用户明确选择** Q8=A） |
| 清单作者纪律 | 等价类/组合清单由样本作者起草；对抗者可增补维度且须回写清单（**用户明确选择** Q7=C） |
| 等价类/组合清单先行 | Phase 1 在写验收样本前须产出维度清单（角色×状态×错误码×环境等），样本须映射回清单行；未覆盖行须推迟+触发条件 |
| 验收对抗第二意见 | 样本作者之外的第二角色只攻击「缺什么」；与清单一并作为 Phase 2 fatal（用户选择 C：二者都 fatal） |
| 验收对抗者（拟定） | Phase 1 协同、本仓库自建专家：只产「缺口攻击清单」，不改样本、不写实现、不裁决 pass/fail；与 `testing-acceptance-author` Maker≠Checker（**用户明确选择** B） |
| 样本密度下限（advisory） | 复杂度派生期望条数（如 2×判据 + 适用边界类 + 对外错误码）；G2 须记录结论，不足**不**单独 fatal（**用户明确选择** Q3=B） |
| 对抗缺口关闭规则 | 高严重度攻击项须补样本或改上游判据；低严重度允许推迟登记；**未分级或未处理 = fatal**（**用户明确选择** Q4=C） |
| 漏测探针活库（V1 fatal） | 业务仓须维护「曾漏测/探针」活库；新 change 的清单或对抗须勾选相关条目或 N/A+理由，缺勾选纪律 = G2 fatal（**用户明确选择** Q5=A） |
| （待定）活库落点 | 路径/文件名属 Phase 1 设计；Phase 0 只钉「必须有 + 勾选 fatal」 |
| 对抗严重度规则（hard） | high 触发条件写死在规约（例：资金/权限/数据丢失/跨租户/对外 API 契约）；其余默认 low；分级对错不作二审 fatal（**用户明确选择** Q6=B） |
| 人读层（human-brief） | change 级 Markdown 扫读视图：问题→决策→不做→验收一句话→任务依赖概览；**非**行为权威（权威仍在 spec/tasks）；Phase 1 与 design 同轮出口；形状 G2 fatal、文笔不 fatal |
| 模板扫读节 | proposal/design/tasks 模板开头的轻量摘要/决策/不做节，使人在打开权威稿时也能基本读懂 |
| 人读层 Non-Goals | 不产 HTML；不追溯归档；不替换 spec/tasks；不把「写得好不好」设为 fatal；不新增斜杠技能；不改写 writing-for-agents 为人读技能 |
| 构成深度裁决 | 进实现前强制声明能力**构成层**的 `deep \| shallow \| N/A+触发`，堵住「只验已声明接线、漏掉该深做却未声明的层」；活动 change：`implementation-depth-adjudication` |
| 构成深度表 | Phase 1 产物 `constituent-depth.md`（权威）；design 固定节摘要并链接；架构师主笔；对抗者可攻漏层/错标 shallow（并入验收攻击清单） |
| 构成层深度取值 | `deep`：本 change 必须做成并可证伪（映射 VM/DoD + G3 证据落点）；`shallow`：必须写 `upgrade:` 触发；层级 `N/A+触发`：本 change 该层不适用 |
| 构成深度整表 N/A | 仅纯文档/措辞/词汇表同步，或仅改门禁接线且不引入新可执行行为/产物语义；须理由+触发条件；禁止静默跳过 |
| 构成深度 vs DEEPENING | **正交**：本表管能力构成（业务交付完整度）；模块接口加深仍走 `DEEPENING` / design-it-twice；刻意不把架构加深并进本表 fatal |
| 构成深度 Non-Goals | 不新阶段；不换 Spec Kit/蜂群底座；不装人设库门禁；不追溯历史 change；不做全仓语义/AST 空心扫；不新增专家 |
| 构成深度种子层 | 模板种子：对外契约、领域/业务逻辑、持久化、身份/立场（LLM 角色时）、可观测/运维、评价/样本；可增列；种子不适用须逐行 N/A+理由，不得删行 |
| 业务落地主路径 | 强制：业务结果↔方案机制↔可证伪验收成文，且选型/架构按触发探深，才允许实现；与构成深度表正交；**禁止**互相冒充；活动 change：`constituent-depth-exploration-loop`（推倒重来） |
| 业务落地映射 | 拆解表 + design「机制如何支撑」；`verify.py business-landing` |
| 业务落地 Non-Goals | 不新阶段；不废构成深度表；不另造第三套架构方法论；不核文笔；不追溯 |
| TDD 可读性硬化 | 规则层覆盖上游 `tdd` 的「loop 内不做 Refactor」；每实现 slice 必做 RGR 之 Refactor；companion=`tdd-readability`；活动 change：`tdd-readability-hardening` |
| Refactor 收口行 | 台账进度：实现 ticket done 前须 `refactor: done(<自述>)` 或 `N/A(<理由>)`；G3 fatal 形状；空 done 非法 |
| TDD 可读性 Non-Goals | 不改上游 tdd 字节；不 pinned `tdd-readability`；构造/Builder 非 fatal；不回溯；不新阶段；不强制 DI 框架 |
| 校验结果三分计 | `verify.py` 汇总必须分列 PASS / FAIL / SKIP；SKIP 不得计入「通过」；仅 FAIL 使退出码非 0（领域摘要；机制细节见活动 change） |
| G3 核验绑定集 | 机制术语 → 见 [`docs/glossary.md`](docs/glossary.md)；领域摘要：G3 baseline = 规约+契约+实现+证据角色；不含整份 workpad |
| change 作用域隔离 | 机制术语 → 见词汇表；领域摘要：`--change` 只查该活动 change |
| 双结论出口 | 机制术语 → 见词汇表；领域摘要：同一次 verify 两段结论；任 FAIL 非 0 |
| 校验诚实性 Non-Goals | 本轮不重钉 G4/G5 paths；不做 workpad 半文件哈希；不隐式扫依赖 change；不新增 gate-id；不追溯归档台账 |

## 技术词汇表（codebase-design 约定）

| 术语 | 定义 |
|------|------|
| Module | 有接口+实现的任何东西——函数、类、包或切片 |
| Interface | 调用者必须知道的所有信息（签名、不变量、顺序约束、错误模式、配置、性能特征） |
| Implementation | 模块内部——接口之外的代码体 |
| Depth | 接口的杠杆效应：调用者（或测试）每学习一个单位接口所能执行的单位行为 |
| Seam | 模块接口所在的位置（Michael Feathers） |
| Adapter | 满足接口的具体实现 |
| Leverage | 调用者从深度获得的好处：更多的能力/接口学习的单位 |
| Locality | 维护者从深度获得的好处：变化、bug、知识和验证集中在同一处 |

> 不要用 "component"、"service"、"API"、"boundary" 替换以上术语。

## 约定

- `docs/adr/` — 架构决策记录（仅对难回退的决策创建）
- `openspec/specs/` — 共享规约（由 OpenSpec 管理）
- `openspec/changes/` — 变更提案（由 OpenSpec 管理）
- `docs/agents/` — Agent 技能配置（由 `/setup-matt-pocock-skills` 管理）
