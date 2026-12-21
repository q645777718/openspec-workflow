# OpenSpec Workflow · 个人开发 Harness

**简体中文** | [English](README.en.md)

**面向存量工程的 AI-Native SDD 研发工作流 —— 项目认知 · 需求共识 · 多专家协作 · 人机决策 · 程序化门禁 · 证据驱动验收。**

一个让开发者驾驭 agent 干活、而「完成」由证据说话的个人研发工具链。
五循环全部可执行、可复算：**认知 → 计划 → 执行 → 验证 → 记忆**。
你只在三类点介入：**需求签字、阶段 L3 裁决（HITL 门禁）、验收抽查**；其余由 `osw` 命令面与 agent 完成。

> 本仓库由组织级多专家流水线（legacy 版）收敛而来：保留了它的定位、原则与架构域，
> 把「纪律」从文档约定升级为**机器强制**。旧版完整文档见
> [docs/legacy-README.md](docs/legacy-README.md)（含 License）。

## 这个 skill 的优势

以下每条都是**已交付且可复核**的机制，不是规划用语：

| 原则（沿用 legacy 版） | 现状：落地为 | 可复核方式 |
|---|---|---|
| **Gate-Driven 门禁驱动** | S0→S6 阶段状态机**不可跳步**；verify.py 44 项检查；退出码只认 FAIL（SKIP/N/A 有诚实语义） | `python3 scripts/verify.py all` |
| **Human-in-the-Loop 人机决策** | L1/L2/L3 决策矩阵（21 类），阶段必需决策 **fail-closed**：未配置/缺决策/篡改记录一律阻断；`--force` 只跳阶段序、不豁免决策 | `python3 scripts/decision_ctl.py status --change-dir <change>` |
| **Evidence-Driven 证据驱动** | 每条检查结论带 cmd/rc/sha256；MANIFEST 冻结产物哈希；改决策记录不改哈希即判 invalid | `.harness/` + `osw state verify` |
| **Codebase-Aware 项目认知** | CodeGraph 钉版本索引 + 项目/架构画像；结构影响面进方案证据 | `python3 scripts/verify.py project-discovery` |
| **Multi-Agent 多专家协作** | 8 常驻专家（`.opencode/agents/`）+ 9 按需；**内置机械评审可独立 FAIL**（冲突标记/调试残留/密钥/测试净删除） | `python3 scripts/verify.py experts` |
| **Requirement-Aware 需求共识** | issue → plan（Given/When/Then DoD 表 + 反向用例）→ design（候选 A/B + 取舍）逐级对齐，Phase 0 出口门禁 G0 守基准哈希 | `WORKFLOW.md` §G0 |
| **Reuse-First 复用优先** | 复用检索与门槛机制就绪；未启用时如实记 **N/A**，不冒充已评估 | `python3 scripts/verify.py reuse-first` |
| **Memory 记忆循环** | `osw learn` 把 defect / 发布经验回流后续 change 的 brief | `python3 scripts/verify.py closed-loop` |

**与上游 [OpenSpec](https://github.com/Fission-AI/OpenSpec) 的关系**：目录约定（`openspec/specs/` + `openspec/changes/`）、变更生命周期与提案产物**对标**；在其「轻流程、靠人审」之上**加机器强制**——硬状态机、决策门禁、冷上下文验收、机械评审、**归档自动合并**。方言共存：增量层用上游 ADDED/MODIFIED/REMOVED 操作头（机器可判增改删），主 spec 保持本地 R + V-ID 方言（逐条覆盖核对），ship 时自动翻译合并。

## 总体架构

控制面 / 执行面 / 事实源三层，一条「绿才放行」的主链路：

```mermaid
flowchart TB
    YOU["你<br/>需求签字 · L3 裁决 · 验收抽查"]
    AGENT["主 Agent（/sdd）<br/>只看当前阶段 brief"]

    subgraph CTRL["控制面 —— osw 命令面"]
        GATE["HITL 决策门禁<br/>fail-closed · L1/L2/L3 矩阵"]
        STATE["osw state<br/>S0→S6 状态机 · 不可跳步"]
        CHECK["osw check<br/>fast / core / full 自检"]
        REVIEW["osw review<br/>机械评审 · 可 FAIL"]
        VERIFY["osw verify<br/>冷上下文验收<br/>隔离 worktree"]
        SHIP["osw ship<br/>MANIFEST · 冻结 · 记忆"]
    end

    subgraph SPEC["事实源 —— openspec/"]
        MAIN["specs/ 主规约<br/>本地 R + V-ID 方言"]
        DELTA["changes/*/specs/<br/>操作头增量"]
        INDEX["specs/INDEX.md 台账"]
    end

    YOU -->|"① 需求与 L3 裁决"| GATE
    AGENT -->|"② 按产出任务干活的产物"| ART["变更产物<br/>issue / plan / design / 代码"]
    ART --> CHECK
    CHECK -->|"绿：放行"| STATE
    CHECK -->|"红：defect 回流"| AGENT
    GATE -->|"必需决策全获批才放行"| STATE
    STATE -->|"S3"| REVIEW
    STATE -->|"S5"| VERIFY
    VERIFY -->|"verdict=pass"| SHIP
    DELTA -->|"ADDED / MODIFIED / REMOVED"| SHIP
    SHIP -->|"自动翻译合并落号"| MAIN
    SHIP -->|"登记"| INDEX
```

阶段与人工介入点：

| 阶段 | 产物 | 谁干 | 你的介入 |
|---|---|---|---|
| S0 接需求 | issue.md | 你 + agent | 需求签字（范围/验收/风险 3 条 L3） |
| S1 需求对齐 | plan.md | agent | 技术路线等 L3 裁决 |
| S2 架构调研 | design.md | agent | 工程决策裁决 |
| S3 开发评审 | review.md | 机械评审（可外部） | — |
| S4 实现 | checks.json | agent（osw check 门禁） | — |
| S5 测试验收 | verdict.json | osw verify（冷上下文） | 发布 L3 授权 |
| S6 归档 | MANIFEST.json | osw ship（自动合并增量） | — |

域级逻辑架构（Host SPI / Controller / Human Decision / Project Knowledge / Expert & Context /
Runtime / Quality / Governance 八域）沿用 legacy 版图示：
[architecture.svg](docs/architecture/architecture.svg)（[PNG](docs/architecture/architecture.png)），
配套：[workflow-phases](docs/architecture/workflow-phases.svg) ·
[human-decision-sequence](docs/architecture/human-decision-sequence.svg) ·
[expert-collaboration](docs/architecture/expert-collaboration.svg) ·
[codegraph-reuse](docs/architecture/codegraph-reuse.svg)。

## 一屏上手：5 条命令

| 命令 | 干什么 | 人工介入 |
|---|---|---|
| `osw new` | 3 文件脚手架（issue / plan / design）+ 初始化阶段状态机 + 自动初始化决策门禁 | 填 plan.md 的 DoD |
| `osw next` | 告诉 agent **现在只该看什么**（不给未来阶段） | — |
| `osw run` | brief → 执行 → collect：绿自动进 S4，红写 defect 回流 | 收口前看 diff |
| `osw check` / `osw verify` | 工作树自检（fast/core/full）/ 冷上下文验收（隔离 worktree） | — |
| `osw ship` | MANIFEST + S6 + 冻结 + 记忆；**自动合并规格增量回主 spec** | — |

阶段推进与发布的**前置**是决策门禁：补记录用
`python3 scripts/decision_ctl.py request / respond / status`（宿主原生通道裁决）。

## 3 分钟开始

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
export PATH="$HOME/.npm-global/bin:$PATH"        # codegraph 所在（可选，缺失记 SKIP 并给 bootstrap 提示）
python3 scripts/verify.py bootstrap              # 生成 .openspec 画像 / 架构画像 / 索引时间戳
python3 scripts/osw.py new --name my-change --title "一句话需求"
python3 scripts/osw.py next --change my-change   # 交给 agent，只给当前阶段上下文
# …实现后：
python3 scripts/osw.py check --profile core --out openspec/changes/my-change/checks.json
python3 scripts/osw.py verify --change my-change --out openspec/changes/my-change/verdict.json
python3 scripts/osw.py ship --change my-change   # S6：合并增量 + MANIFEST + 冻结
```

## 完整命令面（9 个）

```text
osw new     轻量 change 脚手架 + 决策门禁自动初始化
osw state   阶段状态机（init / advance / verify / show / freeze）
osw next    阶段上下文供给（agent 只看当前阶段）
osw run     执行循环（brief / collect / auto）
osw check   目标仓 core 检查（快）        osw verify  冷上下文验收（隔离 worktree）
osw review  冷评审协议（packet / check）  osw ship    发布收口（合并增量 + MANIFEST + S6）
osw plan    目标驱动规划器（A* + 重规划；只读）   osw learn   记忆循环（跨 change 经验）
```

定位解析：`--repo` > `$OSW_REPO` > 当前目录向上找到的 `openspec/` 仓。
不在任何 openspec 仓内会直接报错，**不会**悄悄改去检查工具仓。

## 为什么可信

| 机制 | 挡住什么 |
|---|---|
| 退出码三态 | `0` 真过 / `1` FAIL / `2` 未达成（SKIP、not_evaluated、干净 clone 缺索引）——**exit 2 永不当成功** |
| 状态机不可跳步 | 阶段序 + 产物哈希 + 声明漂移一起核；`osw state verify` 跨 clone 可复算 |
| **HITL 决策门禁（fail-closed）** | 未配置、缺决策、篡改记录、`--force` 都拦在 advance / run / ship 三入口；决策记录 challenge 回显 + 哈希绑定 |
| 机械评审（可 FAIL） | 冲突标记 / 调试残留 / 密钥 / 测试净删除——不是每条 PR 都要外部 LLM |
| 冷上下文验收 | 隔离 worktree 重跑全部检查；每条结论带 cmd/rc/sha256 |
| 发布即同步 | 操作头增量（ADDED/MODIFIED/REMOVED）在 MANIFEST 之前自动合并回主 spec + INDEX 登记；被拒不留半成品 |
| 干净 clone 复算 | 「全绿」可在新 clone 重现；复现不了如实红 |

> 验收时不要只信 agent 的总结：exit code + `verdict.json` + `MANIFEST.json` 三件套对得上才算完成。
> 存量仓语义由 `--repo` / `$OSW_REPO` 控制；`verify.py all` 应全通过（0 FAIL）——
> 不要依赖具体检查条数，随能力演进而增。

## 评审默认值

- `verify` 内置**机械评审**，无需外部 LLM；接外部评审方：`--reviewer-cmd "python3 your_reviewer.py"`。
- 无评审方的冷验收会记 **not_evaluated**；发布需要 `osw ship --allow-unreviewed`，
  MANIFEST 里如实记 `reviewed=false`——**从未声称「有人审过」**。
- 两个评审都把「主输出无 DoD」当失败：没有可验收的完成定义，就没有完成。

## SKIP 与 N/A：诚实的「没测」

- `SKIP` = 该能力**未生成**（如缺 codegraph 索引）：跑 `verify.py bootstrap` 可消除；
  消不掉时整套验证退出码 2，不会伪装成全绿。
- `N/A` = 该能力**设计性不适用**，必须给出理由；`--strict` 可把 N/A 缺口升为 FAIL。
- 目标仓解释器缺 pytest 时：`test` 记 **not_evaluated**（exit 2、附安装命令），
  不会被记成「你的测试没过」；`--python <解释器>` 可指定已装依赖的那个。

## 给 agent 的入口

- 主入口技能：[runtime-skills/sdd/SKILL.md](runtime-skills/sdd/SKILL.md)（个人 harness 主 agent）
- 分发器：[runtime-skills/workflow-conductor/SKILL.md](runtime-skills/workflow-conductor/SKILL.md)
- 决策门禁 CLI：[scripts/decision_ctl.py](scripts/decision_ctl.py)（宿主无关；宿主原生通道裁决后记录）
- 已发布 change 归档于 `openspec/changes/archive/`；活动 change 一律走 `osw` 门禁推进。

## 更多文档

- 旧版完整文档：[docs/legacy-README.md](docs/legacy-README.md)（设计原则 / 六阶段 / 项目认知 / 人机协作 / License）
- 执行细则：[WORKFLOW.md](WORKFLOW.md) · 角色边界：[AGENTS.md](AGENTS.md) · 术语：[docs/glossary.md](docs/glossary.md)
- 各命令参数：`python3 scripts/osw.py <cmd> --help`
- 目标仓语义与例外开关：`--repo` / `OSW_REPO` / `--fresh`（verify 兼容别名）/
  `--allow-unreviewed`（仅当**唯一**未评估项是冷评审时允许发布，MANIFEST 记 `reviewed=false`）

## License

MIT（沿用原声明，见 [docs/legacy-README.md](docs/legacy-README.md#license)）。
