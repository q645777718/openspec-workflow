# OpenSpec Workflow

**简体中文** | [English](README.en.md)

**面向存量工程的 AI-Native SDD 研发工作流｜项目认知 · 需求共识 · 复用优先 · 多专家协作 · 人机决策 · 程序化门禁**

OpenSpec Workflow 将 Spec-Driven Development（SDD）、OpenSpec 规约体系、Matt Pocock 工程技能与 agency-agents-zh 专家角色结合，通过统一控制面协调需求、设计、实现、验证与归档。用户只需与一个主 Agent 交互；专家依据职责协作，核心业务和技术决策由用户掌控，工程质量由可执行检查和真实证据保障。

> **文档状态（2026-11-30）**：本文描述最新综合改造的目标架构，并保留可核对的现有使用入口。源码参考为已上传 master 快照 `36f16ea8e9ac0105393a58796d96f6cf0b60b166`，并非重新验证的远端最新提交。统一宿主实时审批、CodeGraph 默认生命周期、项目认知、复用门禁及强化需求访谈属于待落实或待复验的改造能力，不应据此宣称已经全部交付。本文不替代冻结契约、AGENTS.md 或 WORKFLOW.md。

## 目录

- [设计原则](#设计原则)
- [总体架构](#总体架构)
- [六阶段研发流程](#六阶段研发流程)
- [项目认知与代码复用](#项目认知与代码复用)
- [SDD 需求深度对齐](#sdd-需求深度对齐)
- [全宿主人机协作](#全宿主人机协作)
- [多专家协作与上下文治理](#多专家协作与上下文治理)
- [执行面与工程治理](#执行面与工程治理)
- [质量门禁与证据](#质量门禁与证据)
- [快速开始](#快速开始)
- [目录与权威文档](#目录与权威文档)
- [验收与能力状态](#验收与能力状态)

## 设计原则

| 原则 | 工程含义 |
|---|---|
| Codebase-Aware | 先了解已有业务、代码和模块，再分析需求及方案 |
| Requirement-Aware | 先与用户形成真实需求共识，再进入正式设计 |
| Architecture-Aware | 继承项目及模块的实际架构、规范和约束 |
| Reuse-First | 先检索、验证现有能力，再决定复用、扩展、重构或新增 |
| Human-in-the-Loop | 重大业务、架构、预算和发布决策由用户掌控 |
| Multi-Agent | 专家分工、结构化交接、有条件并行及独立审查 |
| Gate-Driven | 通过程序化检查和证据控制推进，不只依赖提示词 |
| Evidence-Driven | 决策、需求、代码、测试、审批及版本均可追溯 |

## 总体架构

![OpenSpec Workflow 总体架构](docs/architecture/architecture.png)

[SVG 矢量图](docs/architecture/architecture.svg) · [Draw.io 可编辑源文件](docs/architecture/architecture.drawio)

图为目标逻辑架构，模块名称表示职责，不代表必须新增同名文件。控制面负责状态、授权、任务和门禁；执行面负责受控模型及工具调用、候选产出。项目知识和人工决策是贯穿六阶段的共享能力，门禁在各关键入口执行，而非只在末尾执行一次。

| 架构域 | 核心职责 | 实现原则 |
|---|---|---|
| Host SPI | 宿主识别、能力探测、用户交互 | 宿主差异留在适配器 |
| Controller | 路由、阶段状态、DAG、恢复 | workpad 为权威状态源，派生证据不替代状态 |
| Human Decision | 问题分类、请求持久化、真实授权、恢复 | 用户未回答时依赖任务阻塞 |
| Project Knowledge | 索引、架构、规范、资产与复用 | 有源码依据、增量更新、按需加载 |
| Expert & Context | 角色分工、规则包、结构化交接 | 合法知识共享，私有会话隔离 |
| Runtime | SDK、模型、工具、候选代码及隔离 | 候选成功不等于门禁通过 |
| Quality | G0–G5、测试、评审、证据校验 | 按原契约定义执行，失败关闭 |
| Governance | 预算、审计、权限、故障恢复 | 全链路一致、可复盘 |

## 六阶段研发流程

阶段名称沿用现有 WORKFLOW.md：Phase 0 对齐、Phase 1 设计与规约、Phase 2 方案质检、Phase 3 实现、Phase 4 审查、Phase 5 归档与同步。下表为目标职责摘要，不重新定义原有门禁编号、审批权限和出口条件。

![六阶段研发流程](docs/architecture/workflow-phases.png)

[SVG 矢量图](docs/architecture/workflow-phases.svg)

| 阶段 | 主要活动 | 典型产物与控制点 |
|---|---|---|
| 初始化（非新增阶段） | 宿主探测、项目探索、索引健康检查 | 项目画像、索引清单、工程规范、资产地图 |
| Phase 0 | 需求意图、现有业务检索、动态访谈、独立需求对抗 | 需求拆解、假设台账、共同理解、真实确认、G0 |
| Phase 1 | 约束分析、本地调研优先、必要外部调研与实验、架构选型和复用分析 | proposal/design/specs、ADR、复用依据、可执行质量属性 |
| Phase 2 | 独立方案质检、验收等价类与攻击样本、任务规划和冲突检查 | QC、验收样本、任务契约、DAG、测试策略 |
| Phase 3 | 开发前检索、隔离执行、候选应用、测试与业务闭环取证 | 候选代码、运行日志、测试、handoff、集成及合并证据 |
| Phase 4 | 独立代码与规约审查、架构一致性、回归及缺陷回流 | review-report、需求追溯、评审及发布验证证据 |
| Phase 5 | 按授权归档、同步共享规约、必要发布确认及知识刷新 | 归档 Change、最终证据、更新后的项目画像和索引 |

重大决策可在任一阶段产生，通过统一决策中心暂停依赖任务。修复回流到责任阶段；重大需求变更回到必要的 Phase 0 对齐范围，而非无条件重跑全流程。

## 项目认知与代码复用

![项目认知与代码复用](docs/architecture/codegraph-reuse.png)

[SVG 矢量图](docs/architecture/codegraph-reuse.svg)

### 自动初始化与索引生命周期

正常 SDD 启动应自动准备有效索引，无需用户传入 `--codegraph` 或提前执行 `codegraph init`。已有索引应复用；工作区身份、分支、未提交文件、增删改名、依赖配置及工具版本变化应纳入有效性判断。不同项目、不同 Worktree 的候选内容必须隔离，合并后刷新相关知识。

CodeGraph 不可用时，根据实际能力使用 AST、LSP、符号/全文检索与依赖分析降级，并记录范围；关键证据不足则阻塞。原契约明确要求真实 CodeGraph 的场景不得以降级冒充通过。自动安装或外部源码传输必须处于已有授权范围内。

### 架构及工程规范画像

| 画像 | 内容 |
|---|---|
| 项目画像 | 语言、构建工具、模块、依赖、运行入口、技术栈 |
| 架构画像 | MVC、DDD、六边形、事件驱动等特征及实际依赖方向；允许混合和未知 |
| 工程规范 | 命名、分层、DTO、异常、日志、事务、缓存、测试、权限及部署惯例 |
| 业务能力地图 | 业务实体、状态、入口、上下游联动与相关测试 |
| 代码资产地图 | 公共组件、接口、方法、调用方、适用范围及限制 |

根据源码、依赖关系及职责判断架构，不能仅凭目录命名。记录已证实事实、推断、正式规则及例外；历史违规不自动成为规范。Java/Spring/Maven/Gradle 优先深度支持，其他语言按实际支持矩阵披露。

### 复用决策与验证

例如需求为设备告警增加幂等，专家应先搜索已有幂等执行器、锁及告警去重服务，再读取接口、实现、调用和测试，判断是否满足业务语义、线程安全、性能及模块边界。适合则复用；部分适合则扩展；合理时重构；确实不适用才新增。一次搜索无结果不足以证明需要新增核心能力。

复用分析须记录真实查询、源码引用、候选评估、结论和影响面。重大公共组件替换、新框架、大规模重构等进入人工决策。开发结束检查实际调用关系，而不是只审查报告中的复用声明。

## SDD 需求深度对齐

需求专家优先复用 `grill-with-docs`、`domain-modeling`、`cross-capability-probe` 及现有 G0，不再建设重复的需求体系。

![需求访谈状态机](docs/architecture/requirement-interview.png)

[SVG 矢量图](docs/architecture/requirement-interview.svg)

访谈不是固定问卷。先查已有业务、代码、配置和测试，主动识别真实目标、范围、角色、状态、异常、跨业务联动、权限、数据一致性、非功能要求及验收条件。可由事实查明的内容自行探索；低风险技术细节自主决定；关键业务规则及重大取舍向用户确认。保留原契约要求的最低需求对抗样本数，不能用数量替代质量。

**示例（预期行为，不是实测记录）**：用户提出“增加设备告警智能诊断”。专家先发现项目已有告警收敛及诊断服务，再询问哪些告警触发、是否合并同一设备的诊断、证据不足是否拒答、人工处理如何衔接。用户回答后动态更新需求及验收标准。独立需求对抗检查遗漏，最终展示共同理解摘要，由用户确认后通过 G0。

需求台账应区分用户原始输入、真实回答、明确决策、工程事实、专家推断及未验证假设。未解决阻塞问题、伪造用户确认、跨 Change 或旧版本确认，必须阻止相关流程。详细需求文档不自动等于已经达成共识；合法且仍有效的确认可复用。需求重大变更时重新计算受影响需求、设计、任务、候选、测试与门禁，不必无意义地重跑无关步骤。

## 全宿主人机协作

![人工决策交互时序](docs/architecture/human-decision-sequence.png)

[SVG 矢量图](docs/architecture/human-decision-sequence.svg)

| 决策级别 | 示例 | 行为 |
|---|---|---|
| L1 自主 | 局部实现、命名、低风险测试 | 专家自主处理 |
| L2 条件人工 | 核心方案分歧、需求歧义、超出授权 | 达到条件时向用户交互 |
| L3 强制人工 | 冻结契约规定审批、重大范围/架构变更、风险授权、发布 | 必须取得有效用户决策 |

目标适配范围：P0 为 ZCode、Cursor、Claude Code、OpenAI Codex、Cline；P1 为 Roo Code、Windsurf、GitHub Copilot、Gemini CLI、OpenCode；支持通用终端及扩展适配器。这是目标范围，不是各宿主均已验收的声明。

| 能力级别 | 实际交互 |
|---|---|
| H3 | 宿主原生结构化弹窗 |
| H2 | 宿主原生问答/确认控件 |
| H1 | 明确告知降级后的真实聊天或终端交互 |
| H0 | 无可信人工通道，阻塞必须人工决策的任务 |

宿主接口需要真实探测。若原生工具只能由宿主模型调用，控制器发出结构化事件，由宿主执行交互，不虚构 Python 到 UI 的接口。决策记录绑定用户来源、decision/run/change/task、选项、需求及门禁哈希；超时不视为同意。多个专家的相同请求去重、相关请求协调，重启后恢复。人工决策不能豁免不可豁免的质量门禁。

## 多专家协作与上下文治理

![多专家协作与上下文治理](docs/architecture/expert-collaboration.png)

[SVG 矢量图](docs/architecture/expert-collaboration.svg)

专家回答“我是谁”，Skill 回答“我怎么干活”。用户只与主 Agent 交付，专家任务按原有路由及职责边界执行。采用串行、只读并行、隔离并行三种协作方式；依赖任务等待合法上游产物，冲突写集不得盲目并行；集成与权威状态更新受控串行或等价的确定性协调。

| 上下文层 | 内容 |
|---|---|
| L0 | 全局规则与阶段规则包 |
| L1 | 项目架构及工程规范 |
| L2 | 模块、业务能力及代码资产 |
| L3 | Change/任务需求、相关源码、决策、测试与结构化交接 |
| L4 | 专家私有会话及执行过程 |

| 策略 | 语义 |
|---|---|
| ARTIFACT_ONLY | 跨专家默认传递合法结构化产物，而不是完整会话 |
| SESSION_RESUME | 同专家同任务在身份、输入、门禁及版本匹配时恢复 |
| SELECTIVE_CONTEXT | 按授权来源选择必要上下文 |
| FRESH_CONTEXT | 独立评审不继承开发专家私有会话；可读取合法证据 |

强制隔离规则优先于任务自行声明的策略。按职责检索：需求专家看业务流程，架构专家看依赖与规范，开发专家看相关实现和复用候选，测试专家看影响面与测试，评审专家看独立证据。项目知识缓存可共享，私有会话不得串用；不得把全项目索引无差别注入模型。

## 执行面与工程治理

现有 Python 控制面与 Node Cline SDK 执行面应继续复用；其他 Runtime、Model、Tool 的 SPI 是扩展目标，不代表所有适配器已实现。宿主、Runtime、模型是独立概念，例如可由 Cursor 承载用户交互、Cline 承载任务执行、DeepSeek 提供推理（须以实际集成能力为准）。

- **权限与隔离**：真实 OS 沙箱、Worktree、文件和工具白名单各自承担不同责任；Worktree 不等于安全沙箱。强隔离任务不得静默降级。排除密钥、无关构建产物及未授权目录。
- **成本**：模型价格/保守上限、Token 与金额预算、并发预留、Usage 结算、失败调用计费、幂等去重。金额超限与缺失账本不得通过校验。
- **恢复**：任务租约、有界重试、候选持久化、输入及门禁指纹。处理模型调用、候选写入、Apply、Commit、Merge 等中断边界；不重复提交或计费，不复用失效候选。供应商不支持幂等且调用结果未知时，应明确待确认成本与恢复限制。
- **性能**：大型项目分层探索、缓存、增量索引、按需检索、有界并发与上下文预算。已确认问题不重复问；低风险需求不机械执行全量访谈。
- **审计**：运行元数据、日志链、证据索引、成本账本、审批事件和候选版本关联。哈希校验不等于证据完整性或真实用户授权；缺少必需证据必须拒绝最终通过。

## 质量门禁与证据

原有 G0–G5 及其实际定义、适用性、Fatal/Advisory 规则以冻结契约、AGENTS.md、WORKFLOW.md、配置及校验源码为准。新增检查嵌入适用门禁，不另建可绕过的平行流程。

| 检查 | 主要验证内容 | 责任方 |
|---|---|---|
| Project Discovery | 项目及相关模块认知真实、版本匹配 | 项目认知组件 / 需求专家 |
| Index Freshness | 索引身份、新鲜度及降级依据 | 生命周期管理器 |
| Requirement Readiness | 阻塞问题关闭、对抗完成、真实需求确认 | 需求专家 / 用户 / G0 |
| Reuse First | 实际查询、候选评估、新增必要性 | 架构及开发专家 |
| Architecture Consistency | 模块边界、规范及新增违规 | 独立评审 / 确定性校验 |
| Decision Integrity | 真实用户来源、权限、版本及哈希 | Decision Broker / 门禁 |
| Evidence Integrity | 必需文件、索引、日志链、账本及完成状态 | 验证器 / 独立验收 |

每项遵循五项闭环：**产物 + 可执行校验 + 主流程门禁位置 + 正反向样本 + 责任角色**。确定性规则由程序验证，业务语义及架构合理性由专家结合源码评审。需求追溯链为 `需求 ID → 用户决策 → 设计/规约 → 任务 → 代码 → 测试 → 证据 → 门禁`。

## 快速开始

以下命令来自已上传快照的 README 及入口；不是新增目标能力已落地的证明。在目标业务仓使用前应检查版本、权限及环境。

### 1. 环境与安装

- Git、Python 3；Cline Runtime 另需 Node.js ≥ 22、npm 及合法模型凭据。
- CodeGraph 依据实际版本安装；强隔离测试需要 Docker 或契约认可的等价机制。
- 现有宿主安装脚本主要挂载 Cursor/ZCode；其他宿主以实际可用入口为准。

```bash
git clone https://gitee.com/October123123/openspec-workflow.git
cd openspec-workflow
./scripts/install-agent-runtime.sh
python3 scripts/verify.py pinned-skills
```

固定斜杠：`/sdd`、`/workflow-conductor`、`/cross-capability-probe`、`/business-closed-loop-check`。OpenCode 可按原文使用 `/setup-matt-pocock-skills` 初始化配置及 `opsx-*` 命令。

### 2. 安装到目标业务仓

```bash
# 先检查变更范围，再正式安装
python3 scripts/targetctl.py init --target /abs/repo --dry-run
python3 scripts/targetctl.py init --target /abs/repo
python3 scripts/targetctl.py check --target /abs/repo
python3 scripts/targetctl.py doctor --target /abs/repo
```

已有安装可用 `targetctl.py upgrade --target /abs/repo --dry-run` 检查；默认冲突策略为 abort。安装不应覆盖业务仓已有本地修改。SDK 依赖需按锁文件安装（安装脚本不分发 node_modules）。

### 3. 启动 SDD

在已正确挂载规则及技能的宿主中输入 `/sdd`，随后描述需求。目标体验为自动探索项目、主动需求访谈、核心决策交互、需求共识及六阶段执行。当前快照的 CodeGraph 默认自动加载与原生交互尚待改造验收，不能将上述目标体验作为现版使用保证。

### 4. Cline Runtime（现有入口）

```bash
(cd runtime/cline && npm ci --ignore-scripts && npm test && npm run probe)
python3 scripts/workflow_ctl.py doctor --from-zcode deepseek
# 在真实前置门禁与任务契约已满足时执行 Phase 3
python3 scripts/workflow_ctl.py run --target /abs/repo \
  --change-dir /abs/repo/openspec/changes/CHANGE_NAME \
  --phase 3 --from-zcode deepseek --run-dir /abs/outside/run --sandbox docker
python3 scripts/workflow_ctl.py verify --run-dir /abs/outside/run
```

`--from-zcode deepseek` 是快照已有模型配置读取方式，不代表 Cline 必须以 ZCode 作为宿主。其他配置选项以 `--help` 和 [Cline 接入文档](docs/ext/cline-runtime.md) 为准。现有 `--codegraph` 是显式开关；目标改造完成后才应默认自动准备及使用。运行目录使用授权的工作区外路径；真实调用会产生费用。`workflow_run.py` 返回成功只说明候选产出，不代表正式验收通过。

### 5. 校验与回归

```bash
python3 scripts/verify.py selftest
python3 scripts/verify.py all
python3 -m pytest -q tests/ --tb=short
(cd runtime/cline && npm test)
```

`verify.py all`：退出 0 为适用分组通过，1 为失败，2 为至少一组 NOT EVALUATED（例如无活动 Change）。具体子命令见 `--help`、WORKFLOW.md。上述命令是复跑方式，本 README 生成过程未重新执行测试。

> 全量回归请用 `git clone` 得到的完整工作区。源码 ZIP / 无 `.git` 时，worktree 与 Java impact 测试会显式 skip 并标记 `NOT_EVALUATED`（例如缺少 `54a890f` 历史），这不是源码缺陷；macOS 上 sandbox-exec 的真实 enforcement 探测未达 `VERIFIED` 时，隔离测试同样 skip 而非硬判失败。

## 目录与权威文档

```text
.
├── README.md                 # 架构总览及上手指南
├── AGENTS.md                 # 专家路由、职责与硬约束（权威）
├── WORKFLOW.md               # 阶段步骤、出口、门禁和预算（权威）
├── CONTEXT.md                # 领域术语
├── runtime-skills/           # SDD / conductor 等宿主技能
├── runtime/cline/            # Node SDK Worker / 协议 / 依赖锁
├── scripts/
│   ├── targetctl.py          # 目标仓安装与检查
│   ├── workflow_ctl.py       # 控制面入口
│   ├── workflow_run.py       # 单任务候选执行
│   ├── flow_gate.py          # 阶段门禁
│   ├── verify.py             # 工程校验
│   └── wf/                   # DAG / context / session / audit / recovery 等
├── templates/                # 规约、契约、验收与交接模板
├── .opencode/                # OpenCode 专家、命令、内嵌技能
├── .opencode/agents/         # 专家定义（8 常驻 + 9 按需 archive/）
├── openspec/
│   ├── config.yaml           # 配置及门禁声明
│   ├── specs/                # 共享规约
│   └── changes/              # 活动变更及 archive
└── docs/                     # ADR、扩展说明、术语及测试证据
```

新增目标模块应先审计并复用现有源码；上图和本文的逻辑组件名称不是新增目录承诺。项目知识与 Change 证据分开存放，按项目/工作区/版本引用，而非复制整份索引。

权威入口：[AGENTS.md](AGENTS.md) · [WORKFLOW.md](WORKFLOW.md) · [术语表](docs/glossary.md) · [ADR](docs/adr/) · [扩展说明](docs/ext/README.md) · [固定技能](runtime-skills/PINNED.md) · [Cline 证据](docs/testing/evidence/cline-runtime/) · [历史 Change](openspec/changes/archive/)。本 README 是导航和架构视图，不另行定义阶段硬约束；若与冻结契约冲突，以冻结契约为准并完成正式变更评审。

## 验收与能力状态

| 能力 | 已知源码快照状态 / 目标 |
|---|---|
| 六阶段、原门禁、任务调度、Cline Runtime | 已有实现与部分运行证据；不等于整套独立验收完成 |
| 专家上下文治理 | 已有四策略基础；强制隔离及主流程反向测试仍需核实 |
| CodeGraph | 已有显式查询与测试证据；默认生命周期及全面项目认知为改造目标 |
| 需求访谈 | 已有 Skill 与 G0 机制；动态状态机、真实确认、防绕过须增强或复验 |
| 宿主交互 | 已有部分挂载及审批规则；全宿主真实交互闭环待验证 |
| 成本与审计 | 既有基础；此前发现的金额及空证据校验缺陷须确认修复 |
| 独立验收与发布 | 不宣称通过；以最终候选源码及实际测试证据判定 |

### 验收编号与追溯

原冻结 A 系列以原文为准（已提供交接契约定义 A01–A12；若另有正式 A13 则按原文执行）。新增 CB 与 RA 编号不覆盖原契约。统一人工决策体系沿用其独立验收矩阵，各宿主分别验证真实交互能力。

| 编号 | 项目认知及复用验收 | 编号 | 需求对齐验收 |
|---|---|---|---|
| CB01 | 项目自动探索 | RA01 | SDD 正常入口及需求访谈 |
| CB02 | CodeGraph 自动生命周期 | RA02 | 基于项目知识的需求分析 |
| CB03 | 架构识别准确性 | RA03 | 真实意图识别 |
| CB04 | 工程规范识别 | RA04 | 隐含需求及跨业务联动 |
| CB05 | 代码资产发现 | RA05 | 问题分类及访谈效率 |
| CB06 | 复用优先决策 | RA06 | 多轮需求访谈状态机 |
| CB07 | 六阶段主流程接入 | RA07 | 需求来源及假设治理 |
| CB08 | 专家按需上下文 | RA08 | 独立需求对抗 |
| CB09 | 程序化门禁 | RA09 | 真实用户交互 |
| CB10 | 索引新鲜度及增量更新 | RA10 | 需求共同理解确认 |
| CB11 | 故障恢复及降级 | RA11 | G0 需求就绪门禁 |
| CB12 | 成本及性能治理 | RA12 | 需求变更重新对齐 |
| CB13 | 重大人工决策 | RA13 | 专家需求上下文继承 |
| CB14 | 真实业务 E2E | RA14 | 防止绕过及虚假审批 |
| CB15 | 独立验收及原功能回归 | RA15 | 完整需求到代码工程闭环 |

必须验证：无索引首次启动、有效索引复用、MVC/DDD/混合及误导目录识别、正确复用及错误复用反例、模糊与完整需求、跨业务联动、用户拒绝/未答/修改、伪造审批、直接入口绕过、Worktree 隔离、并行部分失败、成本超限、空审计证据及完整存量业务 E2E。真实宿主交互、真实模型、真实隔离和模拟测试分别标识。A/B 在相同任务、模型和可比预算下衡量需求遗漏、复用、架构违规、质量、耗时及 Token；不得编造效果。

验收产物记录 Git SHA、源码位置、主流程调用链、命令、退出码、正反向证据、原始日志、证据哈希及缺陷等级。已有证据经版本及覆盖复核后可复用；独立验收者不继承开发私有会话、不修改被验收代码。判定为 PASS / FAIL / NOT_EVALUATED，缺环境不得冒充通过。所有适用的强制条款及发布条件满足，且阻断缺陷关闭后方可宣称整体通过。

## License

MIT（沿用原 README 声明）。
