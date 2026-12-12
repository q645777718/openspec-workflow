# OpenSpec Workflow — 完整执行流程（专家配对版）

**本文件的权威范围 = 操作性内容（"怎么做"）**：各阶段执行步骤与阶段进入协议、`preflight` / `reconcile` / `blocked` 出口、返工注入语义、门禁超时预算、产物落点。

**判定规则**：问题答案若为"按什么步骤做 / 超时多少" ⇒ 归本文件；若为"应该由谁做 / 是否阻断" ⇒ 归规则文档 [`AGENTS.md`](AGENTS.md)；若为"新用户怎么开始" ⇒ 归引导文档 [`README.md`](README.md)。

**同一事实只有一个权威落点**：本文件**不复制**决策性内容 —— 四条铁律、阶段路由表、专家与技能清单、门禁分级结论一律以链接引用 [`AGENTS.md`](AGENTS.md)；本文件只写**操作**（步骤、出口、超时值），不写"谁该 fatal"这类判定。

本文件定义 **6 阶段**多 Agent Pipeline 的**执行细节**（阶段数与阶段名以本文各阶段小节为唯一权威落点）。专家定义文件在 `.opencode/agents/`，职责边界（硬约束）附在文件末尾，清单见 [`AGENTS.md` §专家与技能清单](AGENTS.md)。

---

## 阶段进入协议（唯一派发入口）

### 首次启动 bootstrap（`/sdd` Step 0）

每个项目首次进入 `/sdd`（或宿主变化/profile 失效）先执行：

```bash
python3 <WORKFLOW_ROOT>/eval/intent/runner/intent_gate.py bootstrap --target . --action request --runner '<runner>'
```

- 输出 `PENDING` + `host-popup`：Agent **必须**用宿主结构化提问工具让人类选择
  “批准/拒绝审批通道”并确认 reviewer；批准后执行
  `bootstrap --target . --action confirm --reviewer '<human>' --decision approve --smoke-ok --runner '<runner>'`。
  未实际完成弹窗 smoke 不得写 `READY`。
- `PENDING` + `fallback`：不弹窗；展示 `.flow/approval-profile.json`，人类确认后执行
  `bootstrap --target . --action confirm --reviewer '<human>' --decision approve --runner '<runner>'`
  （不要 `--smoke-ok`），按 gate-request + CLI 处理。
- `BLOCKED`（CI/无人类）：停止，不得继续派发。
- 宿主变化：`bootstrap --force` 重建；不得沿用旧 profile。
- 身份：默认 `--identity-verifier none` ⇒ `identity_verified=false`；强身份用
  `hmac|command|oidc|github` + `--identity-token`，并要求 `--require-verified-identity`。
- 后续 gate 读取 `.flow/approval-profile.json`；profile 不是 workpad 状态源。


任何阶段派发**必须且只能**经由本协议；动作序列固定为 **preflight → reconcile → 派发**，顺序不可交换、不可省略。

**不存在旁路派发**：既不经过 preflight 也不经过 reconcile 的派发视为**无效**，其产出不得进入下游门禁。

**不承认自发声明的偏离**：任何由产物自行声明的"偏离元数据字段"（例如自述"轻量路径：不启动门禁"的执行路径标记）**不构成**合法的流程切换依据 —— 该字段在规则文档 / 本文件 / 配置清单 / 词汇表中**无定义**即视为无效。**规则变更类 change 一律走完整流水线**（含 Phase 2 质检与 DoD 的运行时副本同步条），不得以该字段跳过任何门禁。

- **未定义字段的检查义务**：凡出现**流程切换性质**的元数据字段，须检索其在上述四处是否有定义；无定义 ⇒ 判为无效并登记（见本 change 的规约集登记项）。
- **若未来确需合法的轻量路径**：**必须**以 change 形式定义它（适用范围 / 判定条件 / 记录要求），**不得**由产物自行声明。

本协议的**骨架只在本节定义一次**；`preflight` 的校验内容与门禁分级 / 超时预算见下方「门禁质量」一节（此处**只引用，不复制**）。

### reconcile：比对语义（三分支，全部由规则给定）

每次阶段派发**前**，必须比对：**本次读到的上游产物集内容哈希** 与 **上游门禁通过时记录在台账中的基准哈希**。

1. 哈希**相等** → 允许派发；
2. 哈希**不等** → 判定 **drift**（见下）；
3. 台账中**不存在对应的门禁记录行** → **按 drift 处理**（"没有基准可比对"不等于"上游可信"）。

比对的对象是**哈希字符串**：不做内容比对、不做时间戳比对、不引入人工判断。

### reconcile 基准哈希（`baseline-hash`）：覆盖集 / 算法 / 记录 / 责任 / 时机

| 项 | 规定 |
|----|------|
| **覆盖集** | 每个 `gate fatal` 门禁的「被审产物集」；基准哈希是该集合的**单一聚合内容哈希**。集合成员一律以**文件内容**为单位 |
| **算法** | 见下方「算法（可按文复算）」 |
| **记录位置** | 台账（workpad）的「门禁记录」行 `baseline-hash` 列 |
| **写入者** | **主 Agent 独占**（裁判专家只在报告中给出"被审产物集清单 + 结论"，**不写台账**） |
| **时机** | 收到该 `gate fatal` 门禁 `pass` 结论之后、勾选该阶段 exit criteria 之前 |
| **缺失后果** | 未写入基准哈希 ⇒ 该门禁**不成立**；「写入基准哈希」必须出现在对应阶段的 exit criteria 中。**同理**：`结论 = pass` 时未写入 `verified = true` ⇒ 该门禁**不成立**（独立验证位缺失 ⇒ 该行无效） |

**禁用的取哈希方式**：任何依赖版本控制命令的取法（**不得依赖 `git`**）；不得做模糊匹配；不得以时间戳作回退基准。

**算法（可按文复算；规则层内的唯一定义点 = 本节，溯源见本 change 的设计说明 §4.2）**

规范化 `norm(f)`（仅用于可严格 UTF-8 解码的**文本**成员）：

1. 去除 UTF-8 BOM；
2. 行尾 `CRLF` / `CR` 统一为 `LF`；
3. 删除每行行尾的空白字符（空格与 Tab）；
4. 文件末尾多余空行压缩为单个 `LF`；
5. 空文件视为空串。

**二进制 / 非 UTF-8 成员**（含路径以 `.bundle` 结尾的文件，以及正文不可严格 UTF-8 解码的成员）：**不做** `norm`；`h(f) = sha256(raw_bytes(f))`（原始字节；跨检出一致；改动任意一字节即变）。**禁止**以删文件、排除覆盖集、`errors=ignore` 或关闭门禁来回避。

哈希与聚合：

- 单文件：文本 → `h(f) = sha256(norm(f))`；`.bundle` / 非 UTF-8 → `h(f) = sha256(raw_bytes(f))`。取十六进制小写**全 64 位**（仅用于聚合，**不写入台账**）；
- 聚合：`baseline = sha256(join_{f ∈ sort_by_path(集合)}( path(f) + "\n" + h(f) + "\n" ))`，取十六进制小写**前 12 位**写入台账；
- 比较 = 写入台账的 **12 位**字符串相等。

**集合不完整**：被审产物集**为空**、或任一成员缺失 ⇒ 该门禁**不得通过**（由 preflight 拦截）。

### drift 的后果与路由（固定五步，无判断空间）

1. **不派发**本阶段；
2. 该门禁及其**全部下游门禁**结论级联标记为**作废**；
3. **判定返工模式**（`微调回流` / `推倒重来`；判定权四级见 [`AGENTS.md`](AGENTS.md) 的 Routing Rules 段）；
4. **退回**产出该被审产物集的阶段，经本协议重新进入；
5. 重过门禁 → 写入**新的**基准哈希 → 才允许重新向下游派发。

台账之外的任何产物（规约、契约、报告、诊断单）都不得成为"实际状态"的载体：**状态只存在于台账**（单一权威状态）。

### blocked 出口（一等状态，与 pass / return 互斥）

- `blocked` **不是**失败重试、**不是**返工、**不是**降级放行；
- 进入 blocked 的专家必须产出**三段式 brief**：① **缺什么**（具体到密钥名 / 权限 / 决策项）② **为什么它阻塞验收**（指出哪条 exit criteria 因此无法判定）③ **需要人做什么具体动作**（形状见 `.superpowers/sdd/task-brief-template.md`）；
- 流水线**停在当前阶段**等待人类输入：不自动重试、不自动延长超时、不跳过；
- **禁止条款**：若某阶段能在**显式记录假设**的前提下继续推进，则**禁止**声明 `blocked` —— `blocked` 只用于"不解决就无法判定验收"的情形；
- `blocked` 状态**不计入** phase timeout。
- **人机步骤挂载（`wizard`）**：当 ③ 需要人类在第三方控制台 / 密钥 / CI secrets / 一次性迁移中逐步操作时，主 Agent **应**调用 `wizard` 生成可执行 bash 向导（基于技能内 `template.sh`），把「需要人做什么」从散文变成可跑脚本；向导默认落临时或 `scripts/` 路径，**仅当用户要求可重复安装路径时才入库**。Agent 自己能做的步骤**禁止**塞进 wizard。

### 派发（③）与 attempt 注入

**派发载荷清单（唯一定义点 = 本节；其余位置一律以链接引用，不得复述）**。派发 subagent 时必须携带：

1. **专家定义集** —— 被派发专家的定义（含其边界段）；
2. **简报模板** —— 派发简报的实例（**其形状与必含字段的权威落点 = 台账模板 / 简报模板的既有定义，本节不复述**）。**直接输入的"任务"由本项承载，不单列为条目**；
3. **技能库** —— 本阶段引用的技能目录名（以目录名表达，存在性由 preflight 核对）；
4. **契约** —— 含被派发的 ticket（含该 ticket 的 `执行者` 与 `attempt`）；
5. **上游产物** —— 取值为**本阶段上游产物集的成员**（以资产角色名为单位）。
   > **为什么必须有这一条**：每个阶段的 subagent 都必须读上游产物才能产出（Phase 1 协同者读规约集草稿、Phase 2 读规约集与契约、Phase 3 读契约与验收样本集、Phase 4 读实现产物集、Phase 5 读已通过的变更）。**preflight 只校验上游产物「存在」，而本清单此前未规定「交付」** ⇒ 该缺口使 subagent 拿不到输入而清单看起来完整。

> **条目形态纪律**：清单的每个条目必须可解析为**资产角色名**或**契约实体**；既非资产角色名、也非契约实体的条目 ⇒ **幽灵引用**，不得出现在清单中（"被强制携带却在任何位置都无定义"即为该类缺陷）。

- `attempt = 1` = **首次 kickoff**；
- `attempt > 1` 且返工模式为 **`微调回流`** ⇒ **续做**：prompt 必须显式写"**从当前状态续做，不要重做已完成的调查**"；
- 返工模式为 **`推倒重来`** ⇒ `attempt` 归 **1**，**重新 kickoff**（废弃旧产物，已完成的调查不复用）。

**attempt 计数语义**：`微调回流` 递增（n → n+1）；`推倒重来` 归 1。注入 prompt 必须与 attempt 对应的模式语义一致。

### 阶段出口（⑤）：门禁裁决与写入基准哈希

阶段出口按固定顺序执行：

1. **门禁裁决**：裁判专家给出结论（`pass` / `return`（必须附**返工模式**）/ `blocked`）；
2. **写入基准哈希**：收到 `pass` 后由**主 Agent** 写入台账「门禁记录」行（`baseline-hash` + `mode` + `attempt`）；**同时写入独立验证位列 `verified`**（**裁判判定**；`pass` 时须为 `true`）；
3. **勾选 exit criteria** → 经本协议进入下一阶段。

**缺基准哈希 ⇒ 该门禁不成立**（下游 reconcile 会按 drift 处理）。

### 台账纪律（进入阶段时执行）

**① 单一持久 workpad（三条例律，无例外）**

1. 一个 change **恰好一份** workpad（台账），且只**编辑**不**新建**；
2. **禁止另发总结文件**（"总结 / 汇报 / 进展"类文件一律不得新建）—— 任何阶段性总结都写回同一份 workpad。理由：一旦分叉，reconcile 就没有稳定载体可比（"哪个文件说了门禁结论"重新变成不可判定问题）；
3. change 的运行状态**只存在于该 workpad**（单一权威状态）—— 规约、契约、报告、诊断单一律不得成为"实际状态"的载体；它们都是**产物**。

**② 开工前先 reconcile 台账（三步固定）**

与"上游产物 drift 检测"是**两件不同的事**，不可互相替代：

1. **勾掉已完成**条目；
2. **修正计划**（含"哪些 ticket 的验收标准已不成立"）；
3. **确认验收标准仍然成立**。

**②bis 时序判据不依赖文件时间戳（显式声明）**

台账的时序判据取**墙钟单调不减**（新增行的时间戳不得小于前行），**不以文件系统时间戳（`mtime`）为判据**。

> **本条是对一处既存张力的显式化**：规约中曾把"台账落盘时间"操作化为"末次修改时间"；而已有实证表明 **`mtime` 不可靠**（某次变更中 `design.md` 的 `mtime` 早于其修复轮的写入）。既有实现已采用墙钟单调性 —— **其效果等价于解决该张力，但从未被声明、也从未被验证**。本条使其可见。**旧括注须被改写或标注为已被本结论取代**（见规约集），不得与新声明无关联地并存 ⇒ 否则两处对同一判据给出不等价要求。

**③bis 删除 / 改名必须申报**

被审产物集成员的**删除 / 改名**必须记入台账的 `### 申报（删除 / 改名）` 段（成员 + 动作 + 理由 + 时间戳）；**未申报 ⇒ 校验器 `completion` 子命令判 `FAIL`**（等价 `drift`，依 `completion-verification` R3/R5）。

**③ 临时性验证改动必须记录并回滚**

为验证而做的临时改动（临时日志、临时开关、临时文件）**必须随做随记**在台账："做了什么 / 何时 / 是否已回滚"；**回滚必须发生在阶段退出之前** —— 未回滚的临时改动视为遗留污染，不得进入该阶段的出口门禁。

> **台账的形状**（环境戳固定一行 / `target` / `change` / 门禁记录表 / 进度条目 / `Confusions` 段）由**台账模板** `.superpowers/sdd/progress.md` 固定；写入权分工（门禁记录行仅主 Agent；进度与 `Confusions` 由派发中的专家，限自身 ticket 区段）见 [`AGENTS.md`](AGENTS.md)。

---

## 工具取证卫生（Shell / 脚本触发前）

> **决策**（硬约束 / 不新增门禁）见 [`AGENTS.md`](AGENTS.md)「工具取证卫生（硬约束）」；本节只写**操作**。跨阶段常驻（非仅 Phase 3）；经 core 规则包每阶段注入。

**触发**：准备调用 Shell，或执行仓库/约定脚本（含 `verify.py`、`sdd-verify.sh`、`flow_gate`、安装/同步脚本等）**之前**，必须先过下列检查。

1. **够用即停** — 若 `Read` / `Grep` / `Glob`（或等价只读工具）**已经**能回答当前问题，**禁止**再为「溯源确认」「再看一眼」开 `ls`、`git remote`、目录遍历类 Shell。直接基于已有证据答复或继续下一决策。
2. **溯源按需** — 仅当用户或契约**明确**要求仓库来源、remote、安装路径、版本命令时，才允许 git/shell 溯源。
3. **文件事实优先非 Shell** — 查 skill、规则、配置、源文件内容时，默认 `Read` / `Glob` / `Grep`；**不要**把 Shell 当默认文件系统工具。
4. **Aborted 规避** — Shell 若报 `failed to spawn` / `Aborted`：
   - **禁止**空等、禁止连环重试同一长命令；
   - 改走非 Shell 路径（只读工具），或**至多**用短命令重试 **一次**；
   - 仍失败 → 向用户/台账标明「Cursor 工具启动失败」，并基于**已有证据**继续；**禁止**假装命令已成功或把空转写成证据。
5. **与 Pass-state 的关系** — 本条**不削弱**「`done` / AC 前须有命令+输出」；只禁止**无信息增益**的多余 Shell。契约/门禁要求的 verify 仍必须跑，且输出须入台账。

**自检（开 Shell 前问一句）**：这次调用会不会带来当前问题尚未掌握的、可行动的新事实？若否 → 不开。

---

## 门禁质量（preflight 校验、门禁清单与超时预算）

### preflight：阶段启动前的机械校验（**本节为唯一定义点**）

每个阶段启动前，协议必须校验**三件事**：

1. **技能存在性**：配置清单为**本阶段**引用的技能名，在技能库中存在对应的技能目录；
2. **专家存在性**：本阶段路由到的专家名，在专家定义集中存在；
3. **上游产物存在性**：本阶段的上游产物集**存在且非空**（产物集定义见本文「阶段进入协议」的被审产物集）。

任一不过 ⇒ **拦截并停在当前阶段**：不崩溃、不跳过、不硬着头皮上、不"先跑起来再说"。拦截后的正确动作是**报告并停下**（可转 `blocked`），**不是**自动修正。

preflight 只做**存在性核对**，不做语义判断（"技能质量好不好"不是 preflight 的问题）。

### 门禁清单（分级引用 + 被审产物集 + 超时预算）

**分级判定**（谁该 fatal）属决策，权威落点 = [`AGENTS.md`](AGENTS.md)；下表是本文件的**操作侧**内容（超时预算 + 被审产物集），机器可读字段见 `openspec/config.yaml` 的 `gates:` 段。同一事实不得有两个不同值。

| gate-id | 阶段 | 被审产物集（基准哈希覆盖范围） | phase timeout | per-ticket timeout |
|---------|------|-------------------------------|---------------|--------------------|
| G0 | Phase 0 出口 | 领域模板 + 本次新增/修改决策记录 + 对齐记录 + 澄清工作纸（clarify）+ 假设台账 + 未决问题台账 | 45 min | — |
| G2 | Phase 2 质检 | 规约集 + 契约 + 设计说明 + 验收样本集 + 等价类/组合清单 + 缺口攻击清单 + 人读摘要（human-brief）+ 构成深度表（constituent-depth）+ 选型矩阵 + 架构说明 + 测试策略 + REQ 追溯（requirement-trace） | 30 min | — |
| G3 | Phase 3 出口 | 规约集 + 契约 + 实现产物集（= 契约落地清单去重）+ **证据角色目录**（`evidence/**`）；**不含**整份台账 workpad（台账仍记门禁结论，但不进哈希覆盖集） | 180 min | 30 min（**可按 ticket 覆盖**） |
| G4 | Phase 4 审查 | 实现产物集 + 规约集 | 60 min | — |
| G5 | Phase 5 归档 | 归档目录内容清单 + 同步结果 | 20 min | — |
| GA | 架构体检（独立流程） | 体检报告 | 无硬超时（仅记录） | — |
| GB | 台账 `Confusions` 内容质量 | 台账 `Confusions` 段 | 无硬超时（仅记录） | — |
| GC | 新术语入词汇表 | 规约集 + 契约 + 词汇表 | 无硬超时（仅记录） | — |

- **Phase 1 不单设门禁**：其验收由 G2（Phase 2 质检）承担。Phase 1 只有**阶段预算** 60 min —— 阶段预算**不是**门禁条目，不得写成门禁。理由：门禁必须同时给出被审产物集，而 Phase 1 的产物正是 G2 的被审对象；单设一个无产物集的门禁会与"空产物集 ⇒ 门禁不得通过"直接冲突。
- **不存在"空被审产物集"的门禁条目**：被审产物集**为空**、或任一成员缺失 ⇒ 该门禁**不得通过**（由 preflight 拦截）。
- **超时语义 = 报告并停下**（可转 `blocked`）；**禁止**自动重试、**禁止**自动延长、**禁止**自动降级放行。
- `blocked` 状态**不计入** phase timeout（等待人类输入不属于挂起）。
- 独立流程（架构体检）为 advisory，声明"无硬超时"（仅记录）。

### per-ticket 超时预算的覆盖规则

- 默认值 **30 min** 为**下限**；宽粒度 ticket（跨多文件 / 多类规则）可声明更高的预算（建议 60–90 min）。
- **覆盖值必须有声明位置**：写在**执行契约的 implementation notes** 中（形如"**per-ticket 超时预算声明**：90 min"）；**不得隐式放宽**。
- 逐 ticket 推进的阶段（Phase 3）同时受 **phase timeout（180 min）** 与 **per-ticket timeout（默认 30 min / 可覆盖）** 两级约束。
- 设计期默认值可由用户或主 Agent 调整；调整须在**同一 change 内回写本节与 `openspec/config.yaml` 的 `gates:` 段**（同一事实不得有两个不同值）。

### 核对入口：可复跑校验器（`scripts/verify.py`）

上文的机械核对项由仓库内脚本提供。**证据形态纪律**（为什么必须用脚本）的权威落点 = [`AGENTS.md`](AGENTS.md)「证据形态（可复跑优先）」节；本节只给**运行方式与覆盖范围**。

> **汇总三态**：干净克隆 / 无活动 change 时，业务段打印 `NOT EVALUATED` 并退出 **2** —— 这是**预期行为**，不是回归；CI 必须把 2 视为**未放行**。有活动 change 且全过 ⇒ 两组 `pass`，退出 0；任一失败 ⇒ 退出 1（FAIL 优先于未评估）。**单检查子命令**只聚合实际产生检查行的那一段：检查 PASS ⇒ 退出 0；检查 SKIP ⇒ 该段未评估 ⇒ 退出 2。

| 命令 | 覆盖的判据 |
|------|-----------|
| `python3 scripts/verify.py all` | 下列全部；汇总分列 `PASS=`/`FAIL=`/`SKIP=`（SKIP 不计通过）；同次打印「OpenSpec 产物齐全」与「业务门禁通过」，按分组三态给标签（`pass` / `fail` / `NOT EVALUATED`）；退出码 **0 = 两组 pass / 1 = 任一 FAIL / 2 = 无 FAIL 但至少一组未评估**；可选 `--change NAME` 只扫该活动 change |
| `python3 scripts/verify.py archive` | 显式校验归档 change（需 `--change NAME`）：G0/G2/G3/G4/G5 台账行与归档产物复算、G4 合法 N/A；**不进入 `all` 默认扫描** |
| `python3 scripts/verify.py revision` | `revision` 复算 + 两份运行时副本的派生标记比对（**缺基准哈希即门禁不成立**的证据） |
| `python3 scripts/verify.py copies` | 两份运行时副本**逐字节一致** |
| `python3 scripts/verify.py skills` | 技能库 vs `scripts/baselines/skills.sha256` 基线（**技能库字节级未改动**的跨 change 证据） |
| `python3 scripts/verify.py experts` | 专家边界段不变量（并报告**措辞变体**，使漂移可见） |
| `python3 scripts/verify.py delivery-chain` | 交付链：需求拆解模板 / 契约条件强制 / 联调槽 / 三新专家 / 清单计数 |
| `python3 scripts/verify.py closed-loop` | 业务闭环：活动 change 的 hop 证据表形状（WIRED/BROKEN/N/A；未处理 BROKEN ⇒ FAIL） |
| `python3 scripts/verify.py refactor-log` | TDD 可读性：companion 存在性 + 规则层 RGR 覆盖句 + 台账「Refactor 收口」行形状（空自述/缺行 ⇒ FAIL） |
| `python3 scripts/verify.py human-brief` | 人读层：模板扫读节 + 活动 change 的 `human-brief.md` 必填节形状（缺节/空节 ⇒ FAIL） |
| `python3 scripts/verify.py constituent-depth` | 构成深度：模板 + 词汇表术语 + 活动 change 表/合法整表 N/A / 种子层 / deep 映射 / shallow upgrade / deep 证据占位拒绝 |
| `python3 scripts/verify.py business-landing` | 业务落地主路径：拆解映射表/主路径 N/A、design 机制支撑节、两候选或 N/A、条件架构探深痕迹；与构成深度正交 |
| `python3 scripts/verify.py pinned-skills` | 固定斜杠：`/sdd` 等源文件 + Agent 技能根挂载（gstack 式） |
| `python3 scripts/verify.py skill-count` | 技能计数允许清单法 |
| `python3 scripts/verify.py specs` | 规约的 Validation Matrix / DoD / R↔V 覆盖 / 无路径无代码片段 |
| `python3 scripts/verify.py workpad` | 台账核对：字段齐备 / 基准哈希复算（drift）/ `mode` 与结论一致 / `attempt` 语义 / 时间戳单调不减 |
| `python3 scripts/verify.py reports` | 报告形状核对：头部字段 / 结论取值域 / 返工模式必填 / 被审产物集非空 |
| `python3 scripts/verify.py scope` | 范围闭包：源条目清单 ↔ 范围表（双向差集）/ 叶子粒度 / 交付落点 / 推迟升级 / 原理上限登记 |
| `python3 scripts/verify.py architecture` | 架构决策形状：候选方案 / QAS 可执行检查 / W0 / ADR 扩展字段 |
| `python3 scripts/verify.py guard` | 执行护栏：WIP=1 / 契约字段 / W0 L3 / context manifest |
| `python3 scripts/verify.py metrics` | 台账派生聚合：耗时 / attempt / 门禁失败 / findings |
| `python3 scripts/verify.py commands` | 命令表完整性：校验器的子命令集合 ↔ 本表行集合（双向差集） |
| `python3 scripts/verify.py selftest` | **量具自证**：好样本必过、坏样本必被抓 |
| `python3 scripts/verify.py test-quality` | 极端场景测试接线：词汇表 3 条新术语 / Phase 2 清单两项 / Phase 3 出口两项（依据 `test-quality`） |
| `python3 scripts/verify.py acceptance-coverage` | 验收完备度接线：对抗者专家 / 四 fatal+两 advisory 关键词 / 模板 / 活库示范 / 词汇表术语 |
| `python3 scripts/verify.py completion` | 完整性对账：活动 change 的必需产物集 ↔ 申报段（缺失且未申报 ⇒ FAIL） |
| `python3 scripts/verify.py dispatch` | Command 式派发：台账下一跳 Command 形状 + `row-id` ∈ 配置清单 `dispatch_table`（不做漏派语义机判） |
| `python3 scripts/verify.py clarify` | 覆盖网格 10 维 / 适用性列 / Missing 处置 / 问题卡 / 假设 / 决策账本 / DoR（含需求画像已定、REQ 条目已编号） |
| `python3 scripts/verify.py assumptions` | 假设表 8 列 / 状态域 / open 有 owner 与到期 |
| `python3 scripts/verify.py selection` | 选型标准/候选/加权复算/敏感性/Kill/Spike/ADR |
| `python3 scripts/verify.py coverage` | 覆盖矩阵 7 列 / 高风险负样本（由需求画像/优先级派生）/ 证据非占位 |
| `python3 scripts/verify.py intake` | 需求画像字段与枚举 / REQ 条目 / 类型·变更面驱动必答维度（默认 advisory；`--strict` 升 FAIL） |
| `python3 scripts/verify.py trace` | REQ 追溯全覆盖 / G2 设计·任务·AS / G3 测试·证据 / 无孤儿 AS（默认 advisory；`--strict` 升 FAIL） |
| `python3 scripts/verify.py architecture-fitness` | 架构适应度：高优 QAS 命令+阈值 / Seam CodeGraph|兜底输出 / ADR 可解析+Consequences|Revisit（默认 advisory；`--strict` 升 FAIL） |
| `python3 scripts/verify.py test-evidence` | 测试执行证据：test-results 汇总必填；coverage passing↔测试 ID；G3 下 P0 不得全 planned；gap 须 owner+处置（默认 advisory；`--strict` 升 FAIL） |
| `python3 scripts/verify.py quality-metrics` | 质量度量：lint/复杂度/重复率/公共 API 文档/依赖安全固定行；命令+频率+结果或 N/A:理由（默认 advisory；`--strict` 升 FAIL） |
| `python3 scripts/verify.py ambiguity-scan` | 歧义扫描 / 示例映射 / 问题召回双统计：适用性、行数与类数、WHEN/THEN、处置非空、§7 两计数（默认 advisory；`--strict` 升 FAIL） |
| `python3 scripts/verify.py implement-trace` | 实现票三动作：改前读路径 / 改中真实入口 / 改后可用可读；逐票非空；codegraph|N/A、path:line|N/A、红+正常/失败、漏掉/新增+维护任务（默认 advisory；`--strict` 升 FAIL） |
| `python3 scripts/verify.py selection-order` | 选型顺序四步闸：§0 ①–④ 齐备；退出条件非空；③ 未触发须理由、触发须含「改变」；候选含本地基线；Spike 未验证 ⇒ Kill 非空（默认 advisory；`--strict` 升 FAIL） |
| `python3 scripts/verify.py fault-derivation` | 故障推导：`test-strategy` §4′ 七信号逐行（触发证据或未触发+理由）/ 可观察断言 / 合法层次 / AS-id；§4″ 反向验证结论须为「抓住」；反 flaky 禁语（默认 advisory；`--strict` 升 FAIL） |
| `python3 scripts/verify.py decision` | 决策门禁接线：矩阵类型数 / P0 宿主适配器与能力等级 / 活动 change 决策证据与待决策；只核形状与接线，真实宿主 UI 与人工响应须另附证据（默认 advisory；`--strict` 升 FAIL） |
| `python3 scripts/verify.py decision-consistency` | 决策引用+边界：票/样本 `decision_refs` 须指向有效决定，且 `boundary`（last_accept/first_reject 或 set members）一致；禁止仅凭 ID 相同宣称一致（默认 advisory；场景 C 用 `--strict` 升 FAIL） |
| `python3 scripts/verify.py acceptance-closure` | 验收闭包接线：引擎 / `acceptance_ctl` / `flow_gate accept-coverage`+`done` 门禁（默认 advisory；`--strict` 升 FAIL）；运行时逐项核证走正式完成入口 |

### 验收覆盖闭包（宣布完成前 · 操作）

决策落点 = [`AGENTS.md`](AGENTS.md)「完成判定」中的验收覆盖闭包条；术语 = 词汇表「验收覆盖闭包」。

```bash
# 正式验收入口（有已确认标准即强制；与 /sdd 共用公共路径）
python3 scripts/flow_gate.py accept-coverage --change-dir openspec/changes/<name>

# 等价 CLI（同引擎）
python3 scripts/acceptance_ctl.py check --change-dir openspec/changes/<name>

# 完成入口：yaml acceptance_closure:true 或存在 .flow/acceptance-criteria.json 时阻断全过宣称
python3 scripts/flow_gate.py done --change-dir openspec/changes/<name> --profile slim
```

- 分母 = Validation Matrix ∪ 显式机读台账；不得漏列已确认标准；建议用例不升硬门禁。
- 短报：overall / blockers / next；完整矩阵见 `.flow/acceptance-closure.json`。
- 缺口返工票幂等；宿主弹窗/账单未测 ⇒ `na` 或登记未验证，不自动升阻断。

| `python3 scripts/verify.py project-discovery` | 项目画像：存在/可解析/有 build 或语言证据/指纹新鲜；缺失 SKIP，伪造或过期 FAIL（不冒充已探索） |
| `python3 scripts/verify.py requirement-ledger` | 需求台账：opt-in change 的基线已确认真实、哈希未漂移、无阻塞问题/对抗项；缺失或篡改 FAIL |
| `python3 scripts/verify.py index-freshness` | 索引新鲜度：`.codegraph/lifecycle.json` 指纹与当前工作区一致；缺失 SKIP，过期 FAIL |
| `python3 scripts/verify.py reuse-first` | 复用优先：`evidence/reuse-analysis.json` 实际检索 ≥2、decision 合法、NEW 有理由；缺失 SKIP |
| `python3 scripts/verify.py architecture-consistency` | 架构一致性：`.openspec/architecture-profile.json` 存在且无领域→基础设施违规依赖；缺失 SKIP |
| `python3 scripts/verify.py standards` | standards/java.md §1–10 + checklist ≥7 行 |
| `python3 scripts/verify.py presence` | 阶段产物存在性：按 status 要求 clarify/assumptions/selection/coverage；N/A 须显式 |
| `python3 scripts/verify.py record-skills` | 有意同步上游技能库后，**重录基线** |

### Command 式动态派发（操作）

> 决策语义权威 = [`AGENTS.md`](AGENTS.md)「Command 式动态派发」；机器可读行 = 配置清单 `dispatch_table`。

在阶段内需要支援角色，或门禁/联调/缺陷触发跨阶段回流时，主 Agent **必须**：

1. 用当前事件/状态键匹配 `dispatch_table`（只读配置清单行，不凭记忆另造专家）；
2. 多命中 → 取 **priority 最小** 的一行作为生效 Command；其余命中写入台账「待派 / 并行轨道」；
3. 在 workpad 写入「下一跳 Command」表行：`row-id` / `expert` / `event`；
4. 经阶段进入协议（若跨阶段）后 **串行** 派发该专家；WIP=1；
5. 跑 `python3 scripts/verify.py dispatch` 核对形状（有 Command 记录时）。

独立流程（wayfinder / triage / 架构体检）**不**走本表。阶段主责仍按 Routing Rules 静态表。

- **不变量清单**放在 `scripts/invariants.json`。⚠️ 它**只承载已落成的措辞**，不定义"应该有哪些类"——类目的权威仍是 `doc-config-governance` R4 与 `gate-quality` AC8。改类目要改规约，改措辞才动该文件（**它不得成为第二定义点**）。
- **运行时副本路径**可用环境变量 `OPENSPEC_RUNTIME_COPIES` 覆盖（路径分隔符分隔）；副本不存在时该检查报 **`SKIP`** 而非失败 —— 模板被他人克隆时那些路径本就不存在。
- 脚本**只做存在性与形态核对，不做语义判断**（与 preflight 同一条原则）。

---

## Phase 0: 对齐 (Alignment)

**触发**: 新变更需求到达

**Agent**: `product-manager`（路由由 `agents-orchestrator` 完成）

**Skills**: `grill-with-docs` + `domain-modeling` + `cross-capability-probe`（需求拆解期间条件加载）

### 阶段进入协议（派发前必做）

派发本阶段**必须**走「阶段进入协议」：**preflight → reconcile → 派发**（顺序不可交换、不可省略；骨架见本文「阶段进入协议」节）。

- **preflight 三项**（任一不过 ⇒ **拦截并停在当前阶段**，不崩溃、不跳过、不硬着头皮上）：① 配置清单为**本阶段**引用的技能在技能库中存在；② 本阶段路由到的专家在专家定义集中存在；③ 本阶段的上游产物集**存在且非空**
- **reconcile**：比对上游门禁的基准哈希；三分支（相等 / 不等 / 无记录行）与 drift 五步路由见本文「阶段进入协议」节
- **门禁与超时预算**：本阶段门禁 = `G0`（**分级判定**见 [`AGENTS.md`](AGENTS.md)；**超时预算**见本文「门禁质量」节）
- **blocked 出口**：缺权限 / 密钥 / 关键信息时走 `blocked` 并产出三段式 brief（缺什么 / 为什么它阻塞验收 / 需要人做什么具体动作）；能在**显式记录假设**的前提下继续推进时**禁止**声明 `blocked`
- **台账纪律（开工前必做）**：先在台账**勾掉已完成**条目 / **修正计划** / **确认验收标准仍然成立**；本阶段的**临时性验证改动随做随记**并在**阶段退出前**回滚；台账**只编辑不新建**、**禁止另发总结文件**（见本文「阶段进入协议」的「台账纪律」节）

### 执行步骤

```
① 加载 grill-with-docs skill
①′ **意图预检（Intent Preflight；产出 `clarify.md §0″ 意图理解卡`）** —— 决策语义见 [`AGENTS.md`](AGENTS.md)「意图预检与追踪」：
   ├─ 必填：业务结果 / 角色与流程 / 约束与非目标 / 已确认事实 / Agent 推断 / 待确认假设 /
   │   未决决策 / 风险（接口·数据·安全·权限·性能·并发·恢复）/ 验收与测试维度 / 风险档位+证据
   ├─ 来源分离：Agent 推断不得写成用户确认；推断附验证方式或转 A-id；高风险未知挂 Q-id 或 blocked
   ├─ 深度自适应：`light` 用精简卡；`standard` / `high` 必须补风险证据与测试维度
   ├─ 事实先查：仓库 / 文档 / 配置 / 测试 / CodeGraph；查不到再问用户
   └─ 机械核（advisory）：`python3 scripts/verify.py intake --change <name>`
② 一次一问，走遍决策树（**口径声明**见 [`AGENTS.md`](AGENTS.md) 的「访谈口径与提问质量」节 —— 本流水线对技能默认"整轮批量"模式的有意 opt-out）
   ├─ 事实从环境找（代码、文档、配置）
   ├─ 决策问用户（提供推荐答案；**不得自问自答** —— 那是 bug，须立即改问用户）
   └─ 若某决策 **ungrillable**（答案取决于实际观感 / 性能 / 交互体验，靠谈话无法收敛）
      → 停止纠缠：转 `prototype` 产出一次性原型，或走 `blocked` 索取实物证据
③ 用户用模糊术语
   ├─ domain-modeling 介入 → 精确定义
   └─ 立即写入 CONTEXT.md（不批量处理）
④ 遇到难回退决策 → 检查 3 条件：
   ① 回退成本高？② 不读上下文看不懂？③ 有真实权衡？
   都满足 → 创建 ADR
⑤ 用具体场景压力测试概念边界
⑤′ **跨能力业务交互探针**（加载 `cross-capability-probe`）
   ├─ 从业务点表抽出能力/系统集合
   ├─ 对每对能力一次一问：是否存在「A 发生 ⇒ B 必须做什么？」
   ├─ 有 → 写入需求拆解「跨能力业务交互」表（WHEN / THEN / 源能力 / 目标能力 / 失败策略）
   ├─ 无 → 勾选「无跨能力联动」并写理由，或写入 Non-Goals
   └─ **禁止**用接口清单行冒充 Policy；接口表管存在性，交互表管触发关系
⑤″ **歧义扫描与示例映射**（写入 `clarify.md` §2′ / §2″）
   ├─ 未知度 medium/high 或风险 high/critical ⇒ §2′ ≥4 行且覆盖 ≥2 类；否则 N/A + 理由
   ├─ 固定 8 类：术语 / 边界 / 例外 / 度量 / 角色 / 时序 / 所有权 / 失败语义
   ├─ 每行「变成例子」须 WHEN…THEN…，处置落到 Q-id / A-id / 接受
   ├─ 每个 P0 REQ 在 §2″ 至少 1 个用户可判定例子（禁「优雅处理」类）
   └─ G0 前填 §7 问题召回双统计（漏问 / 加戏；可写 0（已核对））
⑤‴ **分布式/并发场景推导**（写入 `test-strategy.md` §4‴）
   ├─ 触发：`risk-profile.md` 的 `concurrency-distributed` = 是，或需求出现消息/事件/异步/重试/幂等/多实例/网络分区/再均衡/故障恢复
   ├─ 逐场景 D1–D7：触发证据 / 应推导用例 / 可观察断言 / 层次 / 环境 / 绑定 AS-id
   ├─ 未触发 ⇒ `> N/A: <理由>`（须说明无触发路径）
   └─ 机械核（advisory）：`python3 scripts/verify.py fault-derivation --change <name>`
⑥ 用户确认 shared understanding（**必须由用户给出**，agent 不得代答）
⑦ 标注每个决策的来源：**用户明确选择** / **用户接受推荐**（后者须显式标注，不标注即视为未决策）
```

### 产出
- `CONTEXT.md` — 领域术语表（更新）
- `docs/adr/` — 架构决策记录（按需）
- `clarify.md §0″ 意图理解卡` — 业务结果 / 角色与流程 / 约束与非目标 / 事实·推断·假设分离 / 未决决策 / 风险 / 验收与测试维度 / 风险档位+证据（轻量精简；标准/高风险加深）
- `requirement-trace.md` 的 `## 0. 意图 → 需求映射` — `INT-* ↔ REQ-*`（与设计/任务/测试/证据链同文件）
- **需求拆解**（含强制「跨能力业务交互」表，或合法「无跨能力联动」声明）
- **需求对抗清单**（≥5：隐含假设 / 边界 / 可测验收 / 歧义 / NFR；**建议含**「是否存在两能力并列却无 WHEN→THEN？」）及处置 — 可写入 proposal §7 或 workpad
- **确认**: 用户确认已达成共同理解

### 需求对抗出口（编码前 · 来源 change `sdd-spec-acceleration`）

结构化需求形成后、进入 `/opsx-propose` 前：

1. 产出至少 5 条对抗问题并记录处置（改需求 / 接受假设 / 入 Non-Goals）
2. 人工确认清单已审
3. **未完成 ⇒ 不得宣称 G0 对齐结束、不得进入 Phase 1**

### Scratch → Promote（设计细化）

- HITL 设计确认前，允许在 `.superpowers/scratch/<change>/` 或独立 worktree 细化 design/AS 草稿
- 人工 `APPROVED`（或 `ACCEPT_WITH_RISKS` + 风险入台账）后，再写入 `openspec/changes/<name>/`
- **禁止**半截草稿长期占用 `openspec/changes/` 却未过设计确认

### HITL 载荷（仅认以下枚举）

| 载荷 | 含义 |
|------|------|
| `APPROVED` | 放行 |
| `REVISE` + 修订文档 | 打回并替换产物 |
| `ACCEPT_WITH_RISKS` + 风险表 | 显式带债放行；风险 MUST 写入 workpad「已知风险」 |
| `BLOCKED` + 三段 brief | 停在本阶段等人 |

**禁止** Agent 因返工次数达上限而**静默放行**。

### 自检清单（**advisory**：必须执行并记录结论，不阻断）

- [ ] 每个已敲定决策都标注了来源：**用户明确选择** / **用户接受推荐**
- [ ] 若「接受推荐」占比为 100%，已提示用户确认这是其判断而非默认，并记录其答复
- [ ] 命中的 ungrillable 项已**转出**（`prototype` 或 `blocked`），未在 Phase 0 反复硬聊
- [ ] 未出现 agent 自问自答（若出现 → 视为 bug，须改问用户后重跑本项）
- [ ] 若会话已明显过长 / 提问质量下降 ⇒ 已**拆分范围**或转 `prototype`（不得设问题数量上限）
- [ ] 需求对抗清单 ≥5 且已人工确认
- [ ] **能力补全 · clarify / assumptions（fatal）**：活动 change **须**产出 `clarify.md` / `assumptions.md`；运行 `python3 scripts/verify.py clarify` 与 `assumptions`，结论须 **PASS**；**FAIL ⇒ 阻断 G0 / 不得进 Phase 1**。`presence` 在 `all` 中；缺 clarify/assumptions ⇒ FAIL，不再 SKIP 绕过。依据 `capability-completeness` R1/R2/R7。
- [ ] **意图自适应摄入 · intake（advisory）**：运行 `python3 scripts/verify.py intake`（可选 `--strict`）；核对需求画像、REQ 条目与类型/变更面驱动必答维度。默认缺口只记 `ADVISORY:` 且 PASS；`--strict` 升 FAIL。依据 `intent-adaptive-intake`。
- [ ] **意图理解卡 · intent preflight（advisory 形状）**：`clarify.md §0″` 的 13 项齐备；Agent 推断未写成用户确认；未决决策挂 Q/OQ/A/N/A；高风险未知有证据或阻断；`INT-*` 映射到 REQ。运行 `python3 scripts/verify.py intake` 与 `trace`，记录结论。依据本文件「意图预检与追踪」。
- [ ] **分布式场景推导（advisory）**：`risk-profile.md` 的 `concurrency-distributed=是` 时，`test-strategy.md §4‴` D1–D7 已逐场景推导且断言可观察；运行 `python3 scripts/verify.py fault-derivation`，记录结论。
- [ ] **歧义扫描与示例映射 · ambiguity-scan（advisory）**：运行 `python3 scripts/verify.py ambiguity-scan`（可选 `--strict`）；核对 §2′/§2″ 适用性与例子形状、§7 漏问/加戏双计数。默认缺口只记 `ADVISORY:` 且 PASS；`--strict` 升 FAIL。依据 `requirement-ambiguity-mapping`。
- [ ] **架构适应度 · architecture-fitness（advisory）**：运行 `python3 scripts/verify.py architecture-fitness`（可选 `--strict`）；核对高优 QAS 命令+阈值、Seam 影响面证据、ADR 一致性。默认缺口只记 `ADVISORY:` 且 PASS；`--strict` 升 FAIL。依据 `architecture-fitness-gates`。

> **分级说明**：上表除「能力补全 · clarify / assumptions」为 **fatal** 外，其余自检项为 **advisory**（必须执行并记录结论，但**不判不通过**）。假共识类主观项不得设成 fatal（不可复算）；能力补全形状可由校验器复跑，故升 fatal。

### 边界（完整版见 `.opencode/agents/product-manager.md`）
- ✅ 需求访谈、术语定义、**需求拆解**（多模需求源 A/B/C）
- ❌ 不写 spec、不做技术设计、不碰代码；用户未确认不得进入 Phase 1；无需求拆解成文不得进入 Phase 1

### 进入下一阶段条件
- [ ] **需求拆解**文档已产出（业务点、**跨能力业务交互**表或合法「无跨能力联动」声明、接口清单、约束、风险）且声明本轮**需求源模式**
- [ ] **意图理解卡已产出**：`clarify.md §0″` 13 项非空（或「无（已核对：证据）」）；每个 `INT-*` 映射到 REQ，每个 REQ 回溯 `INT-*` 或 `N/A: 理由`
- [ ] **风险证据成立**：`high` / `critical` 的风险行有证据；未知项挂 Q/OQ/A/blocked；`concurrency-distributed=是` 时 `test-strategy.md §4‴` 已填
- [ ] 跨能力交互形状成立：交互表 ≥1 行 **或** 已勾选「无跨能力联动」并含理由（多能力却两者皆无 ⇒ **不得**进 Phase 1）
- [ ] CONTEXT.md 已更新
- [ ] ADR 已记录（如需）
- [ ] 用户确认（**必须由用户给出**，agent 不得代答；且已按本阶段 advisory 自检清单核对「接受推荐」占比并记录结论）
- [ ] **写入基准哈希**（门禁 G0：被审产物集 = 变更清单 + 提案 + 领域模板 + 本次新增决策记录；由**主 Agent** 写入台账「门禁记录」行）—— **缺此项（基准哈希，以及 `pass` 时的 `verified = true`）即该门禁不成立**

---

**人工决策前置（适用时）**：本 change 若声明了 `applicable_types`（见 `.flow/decision-gate.json`），进入 Phase 1 前运行 `python3 scripts/decision_ctl.py status --change-dir <dir>` 与 `python3 scripts/verify.py decision`，把 pending/缺决策与结论写入台账；不要在未获批的范围/验收标准上继续设计。

## Phase 1: 设计 & 规约 (Design & Spec)

**触发**: Phase 0 完成（需求已对齐）

**Agent**: `engineering-software-architect`（**主责**）+ `testing-acceptance-author`（**协同**：等价类/组合清单 + 验收样本集）+ `testing-acceptance-adversary`（**协同**：缺口攻击清单；Maker≠Checker）

**Skills**: `research` + `codebase-design` + `to-spec` + `to-tickets`

> **协同关系与派发顺序（判据 = 输入依赖，可逐条核对）**：
> ① **主责专家先被派发**，产出**规约集草稿**（含 Validation Matrix 与 Definition of Done）；
> ② **协同专家后被派发**，其**输入 = 主责专家的产出**（规约集草稿）—— 无草稿则本阶段不可派发协同专家；
> ③ **不得并发**：协同者的输入即主责者的产出 ⇒ 二者是**依赖关系**而非可并行关系（本流水线不承认并行派发）。
> 二者均为 Phase 1 的产物 ⇒ 同受 `G2` 的验收。**阶段数不变**（Phase 1 内协同，不新增阶段与门禁）。
> **失序的后果**：先派协同专家 ⇒ 它没有可读的判据，只能凭空发明 ⇒ 产出不满足「以判据为准」的前提。

### 阶段进入协议（派发前必做）

派发本阶段**必须**走「阶段进入协议」：**preflight → reconcile → 派发**（顺序不可交换、不可省略；骨架见本文「阶段进入协议」节）。

- **preflight 三项**（任一不过 ⇒ **拦截并停在当前阶段**，不崩溃、不跳过、不硬着头皮上）：① 配置清单为**本阶段**引用的技能在技能库中存在；② 本阶段路由到的专家在专家定义集中存在；③ 本阶段的上游产物集**存在且非空**
- **reconcile**：比对上游门禁的基准哈希；三分支（相等 / 不等 / 无记录行）与 drift 五步路由见本文「阶段进入协议」节
- **门禁与超时预算**：本阶段**不单设门禁**（其验收由 `G2` 承担）；**阶段预算** = 60 min（阶段预算**不是**门禁条目）
- **blocked 出口**：缺权限 / 密钥 / 关键信息时走 `blocked` 并产出三段式 brief（缺什么 / 为什么它阻塞验收 / 需要人做什么具体动作）；能在**显式记录假设**的前提下继续推进时**禁止**声明 `blocked`
- **台账纪律（开工前必做）**：先在台账**勾掉已完成**条目 / **修正计划** / **确认验收标准仍然成立**；本阶段的**临时性验证改动随做随记**并在**阶段退出前**回滚；台账**只编辑不新建**、**禁止另发总结文件**（见本文「阶段进入协议」的「台账纪律」节）

### 执行步骤

```
① research — 后台调研：需求 vs 现有代码库（对照一手来源，产出调研笔记）
①′ 结构影响面证据（CodeGraph；命中强制触发时强制，否则 N/A + 理由）—— 决策语义见 AGENTS「结构影响面证据」：
   ├─ 触发判定：① Seam/模块边界/对外公共接口；② 跨 seam/新基础设施/跨进程；③ 架构体检加深 brief
   ├─ `scripts/ensure-codegraph.sh --check`（失败 → blocked 或先安装钉死版本）；目标仓 `codegraph status`
   ├─ 未 init → blocked（人跑 `codegraph init`）；MCP 不可用且 CLI 可用 → CLI 降级并记台账
   ├─ `codegraph explore "…"` 或 MCP 等价；**禁止**把全量 `codegraph index` 作为本步骤默认（日常增量 auto-sync；必要时 `sync`）
   ├─ 命令 + 实际输出摘要 → design「结构影响面证据」**并**写入 `architecture-fitness` §3（Seam 行）；proposal 可引用模块级结论；**路径/源码不得进 specs**
   ├─ CodeGraph 不可用 → 通用兜底命令 + **实际输出** 写入 §3；双无 ⇒ `architecture-fitness` ADVISORY（`--strict` FAIL）
   └─ 拒装 → 显式假设 + workpad 遗留风险；**禁止**伪造成已评估
①″ 选型顺序（四步闸；产出 `selection-matrix` §0）—— 决策语义见 AGENTS「结构影响面证据」选型顺序句：
   ├─ ① 明确决定因素 → ② 查本地实现（至少「沿用现状」与「最小扩展」）→ ③ 有缺口再外查（须回答「改变哪个选择」）→ ④ 最小实验定案
   ├─ 默认本地优先；外查只在有缺口时发生；非技术选型可 §0 N/A 但 ② 沿用判定仍须一句话
   ├─ design §3 填「证据来源 / 本地满足硬约束」；`architecture-fitness` §3 只链到 §0 ③，不复制选型正文
   └─ 机械核 = `python3 scripts/verify.py selection-order`（advisory；`--strict` 升 FAIL）
② codebase-design — 模块接口设计：
   ├─ 确定 Seam（接缝位置；须对照 ①′ 摘要佐证真/假 seam）
   ├─ 应用删除测试（验证模块深度）
   ├─ 依赖注入（不在内部创建依赖）
   ├─ 返回结果（不产生副作用）
   └─ 小接口面积
③ to-spec — 把 Phase 0 对齐结论综合成规约文档（不做访谈）
④ to-tickets — 生成执行契约：tracer-bullet 垂直切片 tickets + 阻塞边（blocking edges）
⑤ 新术语入表自查（advisory，但**必须记录结论**）：
   ├─ 提取本 change **引入或改义**的机制术语（规约集与契约中的加粗术语）
   ├─ 逐条在词汇表 `docs/glossary.md` 检索 —— 判据：命中率 100%，且命中条目含 `_Avoid_` 反例清单
   ├─ 未入表 → 在同一 change 内补入词汇表条目（含反例清单）
   └─ 已入表但语义有变 → 在同一 change 内回写该条目（SPEC 优先的同构条款，回写触发 drift 见 `AGENTS.md`）
⑥ 副本同步条自查（**仅规则变更类 change**；本步骤只负责**写入**，其核对是 Phase 2 的 **fatal** 项）：
   ├─ 判据：本 change 是否改动**规则层规则**（规则文档 / 执行文档 / 词汇表 / 配置清单）？
   ├─ 是 ⇒ 在**承载该改动的 capability** 的 `## Definition of Done` 中写入一条：
   │   「**运行时副本已同步，且其派生标记的 `revision` 已更新**」（措辞为"**至少一份**"：其余 capability 以**引用**覆盖，不逐份复制）
   └─ **落地顺序**：副本同步必须晚于规则集的**末次写入**（副本是编译产物：规则集先冻结、副本后同步）；
       未获用户显式授权时，该条按**降级条件**处理，并在规约中标注"未授权时按降级条件处理"（判定规则见 `AGENTS.md`）
```

### 产出
- `openspec/changes/{name}/specs/` — 规约
- `openspec/changes/{name}/design.md` — 设计说明（Seam 与删除测试、裁决记录、落地顺序与实现说明）。**是 `G2` 被审产物集的成员**，且是"资产角色名 → 文件"映射的权威之一 ⇒ **在配置清单的产物注册表中必须有声明**（含 `required` 与 `path`），否则该门禁的成立条件不完整
- `openspec/changes/{name}/acceptance-samples.md` — **验收样本集**（协同产物：把每条「通过判据」展开成具体输入与预期，含正常与异常两侧）。**是 `G2` 被审产物集的成员** ⇒ **在配置清单的产物注册表中必须有声明**（含 `required` 与 `path`），且其 glob 必须进该门禁的机器可读文件集合
- `openspec/changes/{name}/equivalence-inventory.md` — **等价类/组合清单**（样本作者起草；对抗可增补；样本须映射行 ID）。**G2 fatal**（见 `acceptance-coverage-completeness`）
- `openspec/changes/{name}/acceptance-attack-list.md` — **缺口攻击清单**（验收对抗者）。**G2 fatal**
- **边界类覆盖义务**：验收样本集须**按适用边界类成组覆盖**（每个本 change 新增/修改的 seam；不适用类须声明理由；清单与判据见 `test-quality` R1/R2）
- **完备度义务**：清单映射 + 对抗关闭 + 活库勾选（见 `acceptance-coverage-completeness`）；密度对照为 advisory
- `openspec/changes/{name}/execution-contract.md` — 契约（tickets 形式，Phase 3 按依赖序执行）
- `openspec/changes/{name}/human-brief.md` — **人读摘要**（与 design/spec **同轮出口**；主写 = `engineering-software-architect`）。**是 `G2` 被审产物集成员**；形状见 `templates/human-brief.md`；**非**行为权威
- `openspec/changes/{name}/constituent-depth.md` — **构成深度表**（与 design **同轮出口**；主写 = `engineering-software-architect`；design 固定节摘要并**链接**本文件为权威）。**是 `G2` 被审产物集成员**；形状见 `templates/constituent-depth.md`；与 `DEEPENING` 正交
- 模板扫读节：填写 `proposal` / `design` / `tasks` 时须保留模板「扫读摘要」节（不得删节）

### 边界
- ✅ 只定义问题域、Seam、spec、contract；全文使用 CONTEXT.md 词汇；人读层与 Agent 向规约**双受众并存**
- ❌ 不写实现代码；spec 不含具体文件路径或代码片段；不改变 Phase 0 确认的需求范围；不以 `human-brief` 偷换 spec 权威

### 质量要求
- **领域术语**使用 `CONTEXT.md`；**机制术语**使用 [`docs/glossary.md`](docs/glossary.md)（唯一权威定义点，不造同义词）
- 模块接口必须明确 seam 位置
- 术语入表自查已执行并记录结论（见执行步骤 ⑤）
- 规则变更类 change 的副本同步条已写入**至少一份**规约的 `Definition of Done`（见执行步骤 ⑥）

---

## Phase 2: 方案质检 (Plan QC)

**触发**: Spec + Contract 就绪

**Agent**: `project-manager-senior`（**只审不修**）

**Skill**: 无外部技能依赖 — QC 检查清单内嵌于该专家的职责边界（上游技能库不存在 plan-qc，刻意不引用以防幻觉）

**隔离**：默认新 context / 新 subagent。审核者确认无法自行开新会话时，主 Agent 必须发起 L3 `independent_review_delegation` 弹窗；批准后只能启动无记忆子代理（仅 task brief + 共享文档清单，不继承上下文），报告须写 `review_mode=delegated-no-memory-subagent` / `delegation_decision` / `context_inheritance=none` / `shared_inputs`。

### 阶段进入协议（派发前必做）

派发本阶段**必须**走「阶段进入协议」：**preflight → reconcile → 派发**（顺序不可交换、不可省略；骨架见本文「阶段进入协议」节）。

- **preflight 三项**（任一不过 ⇒ **拦截并停在当前阶段**，不崩溃、不跳过、不硬着头皮上）：① 配置清单为**本阶段**引用的技能在技能库中存在；② 本阶段路由到的专家在专家定义集中存在；③ 本阶段的上游产物集**存在且非空**
- **reconcile**：比对上游门禁的基准哈希；三分支（相等 / 不等 / 无记录行）与 drift 五步路由见本文「阶段进入协议」节
- **门禁与超时预算**：本阶段门禁 = `G2`（**分级判定**见 [`AGENTS.md`](AGENTS.md)；**超时预算**见本文「门禁质量」节）
- **blocked 出口**：缺权限 / 密钥 / 关键信息时走 `blocked` 并产出三段式 brief（缺什么 / 为什么它阻塞验收 / 需要人做什么具体动作）；能在**显式记录假设**的前提下继续推进时**禁止**声明 `blocked`
- **台账纪律（开工前必做）**：先在台账**勾掉已完成**条目 / **修正计划** / **确认验收标准仍然成立**；本阶段的**临时性验证改动随做随记**并在**阶段退出前**回滚；台账**只编辑不新建**、**禁止另发总结文件**（见本文「阶段进入协议」的「台账纪律」节）

### 检查项

```
□ Spec 完整性（是否覆盖所有需求？）
□ Spec 一致性（术语前后一致？）
□ 可测试性（spec 中的功能是否可以验证？）
□ Contract 中的 seam 是否正确？
□ 范围是否合理（不多不少？）
□ 术语与 CONTEXT.md 一致？（领域术语）
□ 设计决策不违反现有 ADR？
□ **架构决策形状** —— 分级 **advisory**（归档后按“同类 ≥2 晋升”转 fatal）
   ├─ 运行 `python3 scripts/verify.py architecture`，取**命令 + 实际输出**为证据
   ├─ 运行 `python3 scripts/verify.py intake` 与 `trace`（advisory；可选 `--strict`），取**命令 + 实际输出**为证据
   ├─ **追踪链核对**：`INT-* → REQ-* → design/ADR/selection → task → AS/test` 与 G3 的 `evidence/requirement-trace.md` 一致；缺失/冲突逐条写入 QC 报告并处置
   ├─ 设计说明至少两个候选 + 决策因素 + 可逆性 + 否决理由 + 改选触发
   ├─ 每条 QAS 有可执行 fitness check（命令/测试/指标/断言），或 N/A + 理由
   ├─ 跨 seam / 跨进程 / 新基础设施：W0 的 DoD 层必须是 L3
   └─ 架构关键 ADR 必须有 Options / Decision Factors / Consequences / Revisit Triggers
□ 对抗性语义维度（**本组为五类，逐类给结论**）—— 分级见下，**不得一律设为 fatal**
   ├─ **隐藏假设**：该判据隐含什么前提？（如"用户一定已登录"、"输入一定非空"）—— 分级 **advisory**（属判断，不可复算）但**必须记录结论**
   ├─ **边界条件**：空集合 / 单元素 / 超长 / 并发 / 重复提交 / 幂等 / 事务回滚 —— 可机械化者（"该 Requirement 是否含边界条款"可解析）分级 **fatal**
   ├─ **非功能性面**：性能阈值 / 权限校验 / 数据脱敏是否被覆盖 —— 可机械化者分级 **fatal**
   ├─ **异常路径**：错误码 / 超时 / 下游失败 / 部分成功 —— 可机械化者分级 **fatal**
   └─ **过度具体**：判据是否绑定了实现细节（那会让重构即失败）—— 分级 **advisory** 但**必须记录结论**
   > **分级纪律（硬约束）**：**不可复算的判断不得设 `fatal`** —— 否则造出永远无法复算的门禁（本仓库既有实证教训）。可机械化的维度设 `fatal` 时须按双向样本纪律配成对样本。
□ **范围闭包核对** —— 分级 **fatal**（依据 `scope-closure` 的 `V8-R1-1` … `V8-R1-5`）
   ├─ 运行 `python3 scripts/verify.py scope`，取其**命令 + 实际输出**为证据
   ├─ 核对：源条目清单 ↔ 范围表的**双向差集为空**（左集合有而右表无 ⇒ **静默丢失**，不得放行）
   ├─ 核对：拆分子项已独立编号并回溯父编号；已交付行含交付落点（change 名 + 编号）
   └─ 核对：连续 2 次被标范围外的条目已升级；两条原理上限已登记且无伪装表述
□ 术语入表复核 —— 分级 **advisory**：不阻断 pass，但**必须记录结论**
   ├─ 提取规约集与契约中的加粗术语（及疑似机制术语）
   ├─ 逐条在词汇表 `docs/glossary.md` 检索
   └─ 判据：命中率 100%，且命中条目含 `_Avoid_` 反例清单；结论写入质检报告与台账进度条目
□ **结构影响面证据** —— 分级 **advisory**（必须记录结论，不单独据此判 G2 不通过）
   ├─ 架构触及 / 跨 seam / 架构体检加深：design 含「结构影响面证据」节（命令+输出摘要），或合法 N/A / blocked / 降级声明
   └─ 结论写入质检报告与台账；**禁止**把「无节」伪造成已评估
□ **选型顺序 · selection-order（advisory）**：运行 `python3 scripts/verify.py selection-order`（可选 `--strict`）；核对 `selection-matrix` §0 四步闸、③ 外查「改变」纪律、本地基线候选。默认缺口只记 `ADVISORY:` 且 PASS；`--strict` 升 FAIL。依据 `evidence-based-selection-order`。
□ Validation Matrix 格式合规 —— 分级 **fatal**
   ├─ 章节存在性**行首锚定** `^## Validation Matrix$`，每份规约**恰好 1 次**（**不得**用全文子串搜索：规约正文含该标题名的说明文字，子串搜索会假通过）
   ├─ 六列齐备（验证项 ID / 验证项 / 验证方式 / 通过判据 / 验证阶段 / 分级）
   ├─ ID 采用 `<能力前缀>-R<需求号>-<序号>` 且全 change 内唯一；跨能力核对行 `-X-` 必须为 advisory
   └─ 无"人工判断是否合理"这类不可重复的验证方式
□ Definition of Done 格式合规 —— 分级 **fatal**
   ├─ 章节存在性**行首锚定** `^## Definition of Done$`，每份规约**恰好 1 次**
   ├─ 逐条可判 true/false；含三条固定项（全部 fatal 验证项通过 / advisory 已记录结论 / 范围条款）
   └─ **规则变更类 change 的副本同步条存在性**（并入本项 ⇒ 同属 **fatal**）：
      ├─ 机械核对：本 change 改动**规则层规则**时，在规约集内逐份**检索**「运行时副本已同步」与「派生标记的 `revision` 已更新」两个可检索要件
      │   ⇒ **命中 ≥ 1 份 = 通过**（措辞为"至少一份"，其余 capability 以引用覆盖亦算满足）；**命中 0 份 = fatal 不通过**（退回 Phase 1 补齐）
      ├─ 本项只核对**条款存在性**；「副本已实际同步、且派生标记的 `revision` = 规则集当前 `revision`」须待**同步动作完成之后**由该条自身的验收环节判定，**不得**据此在 Phase 2 判不通过
      └─ **未获用户显式授权**时该条按**降级条件**处理（`advisory`：只记录不阻断、**不判不通过**），但必须在报告与台账显式声明「运行时副本未同步 ⇒ 本变更在运行时不生效（死文档状态）」
□ **R↔V 覆盖差集为空** —— 分级 **fatal**
   └─ 逐份解析矩阵 ID 中段的 `R<需求号>` 集合，与 `### R<n>` 集合求差集：**差集必须为空**（每条 Requirement 至少 1 行）
□ 规约集内**不得出现文件路径与代码片段** —— 分级 **fatal**
□ **双向样本齐备且既有缺口已登记** —— 分级 **fatal**（依据 `gate-quality` R7）
   ├─ **触发范围**：**本次新增或被修改**的验证项必须成对给出样本 —— `G-<验证项 ID>`（必过）+ `B-<验证项 ID>`（必失败）
   ├─ 每个样本须含**可复造的构造说明**（使第三方能照做复跑）；落点 = `## Test Strategy` 的 `### 双向样本（good / bad）` 小节
   ├─ 凡「验证方式」属**解析 / 扫描 / 比对 / 计数型**的验证项均须成对；**缺任一方向 ⇒ 该验证项不得判通过**（单侧样本不算满足）
   └─ **既有验证项不追溯**，但必须有一行**显式登记**（含「未补样本的验证项数量」与「**触发条件 = 其下次被修改**」）；**不得**静默视为已满足
□ **边界类覆盖差集为空** —— 分级 **fatal**（依据 `test-quality` R2）
   └─ 本 change 新增/修改的每个 seam，其「适用边界类集合」与「已覆盖类集合」的 **R↔E 差集必须为空**；判为不适用的类须**声明理由**（不得静默跳过）
□ **可证伪证据存在** —— 分级 **fatal**（依据 `test-quality` R3）
   └─ 每条覆盖边界类的测试须带「种入缺陷 → 变红 → 回滚」的**命令 + 实际输出**；**单侧证据不算满足**
□ **等价类清单与样本映射完备** —— 分级 **fatal**（依据 `acceptance-coverage-completeness` R1）
□ **验收对抗攻击清单存在且角色分离** —— 分级 **fatal**（依据 R2）
□ **对抗项均已分级且关闭合法** —— 分级 **fatal**（依据 R3）
□ **漏测探针活库勾选纪律** —— 分级 **fatal**（依据 R4）
□ **人读摘要形状** —— 分级 **fatal**（依据 `human-readable-layer`）
   ├─ 运行 `python3 scripts/verify.py human-brief`，取**命令 + 实际输出**为证据
   ├─ 活动 change 必须有 `human-brief.md`，且含必填节：一句话问题 / 关键决策 / 不做 / 验收一句话 / 任务依赖概览（空节 ⇒ FAIL）
   ├─ 模板：`templates/human-brief.md` 存在；`proposal`/`design`/`tasks` 模板含扫读摘要节
   └─ **不**把文笔好坏设为 fatal（文笔/六维可读性最多 **advisory**）
□ **构成深度表存在或合法整表 N/A** —— 分级 **fatal**（依据 `implementation-depth` R1）
   └─ 运行 `python3 scripts/verify.py constituent-depth`，取**命令 + 实际输出**为证据
□ **构成深度种子层与取值纪律** —— 分级 **fatal**（依据 R2；种子不得删行；shallow 须 upgrade 触发）
□ **构成深度 deep 映射完备** —— 分级 **fatal**（依据 R3；每 deep ≥1 个 VM/DoD 映射）
□ **业务落地映射表存在或合法主路径 N/A** —— 分级 **fatal**（依据 `business-landing-depth`；与构成深度**正交**，**禁止**用构成深度表冒充）
   └─ 运行 `python3 scripts/verify.py business-landing`，取**命令 + 实际输出**为证据
□ **业务结果与验收映射完备** —— 分级 **fatal**（映射行须含非空机制与 VM/样本 ID）
□ **选型候选两方案或合法 N/A** —— 分级 **fatal**（design 候选表；条件架构探深触发见 design W0/DEEPENING）
□ **拓扑故障推导对齐** —— 分级 **fatal（形状）**（依据 `topology-fault-derivation`；子命令本身默认 advisory，`--strict` 升 FAIL）
   ├─ 运行 `python3 scripts/verify.py fault-derivation`，取**命令 + 实际输出**为证据
   ├─ 测试策略含七信号 S1–S7 与反向验证，或合法整节 N/A；**N/A 不得与数据行并存**
   └─ 缺表 / 触发无反向 / 结论未抓住 ⇒ 退回 Phase 1 补齐（不得只记 advisory 放行）
□ **样本密度对照结论已记录** —— 分级 **advisory**（依据 R5；必须记录）
□ **对抗严重度分级质量复核** —— 分级 **advisory**（必须记录）
□ **人读文笔复核** —— 分级 **advisory**（必须记录结论；不单独阻断）
□ **能力补全 · selection（fatal）** —— 活动 change **须**产出 `selection-matrix.md`（及配置清单 G2 绑定的架构说明 / 测试策略若本 change 适用）；运行 `python3 scripts/verify.py selection`，结论须 **PASS**；**FAIL ⇒ 阻断 G2**。designed/approved 起，`presence` 要求 selection；不适用须 `> N/A: 理由`。依据 `capability-completeness` R3/R7。
□ **完成判定五门合取** —— 分级 **fatal**（依据 `completion-verification` R1/R2）
   └─ 结论为 `pass` 的每个门禁：五门（证据/独立/自洽/完整/对齐）同时成立；台账该行 `verified = true`；被审产物集无未申报的删除/改名（否则判 `drift`）
   └─ 无以 `/` 起始的路径、无带扩展名的文件名（frontmatter 的 `capability` / `change` / `status` 除外）、无代码块中的实现片段
```

### 产出
- `openspec/changes/{name}/qc-report.md` — 质检报告，结论只能是：`pass` / `return-to-phase-1` / `return-to-phase-0`
- `return` 类结论**必须**声明**返工模式**（`微调回流` / `推倒重来`）—— **缺模式字段的报告不成立**（判定权四级见 [`AGENTS.md`](AGENTS.md) 的 Routing Rules 段）

### 边界
- ✅ 只出质检报告
- ❌ 不重新设计、不直接修改 spec、不携带阻塞项放行

### 路由
- **通过** → Phase 3
- **需修改** → 退回 Phase 1（附 findings）
- **拒绝** → 退回 Phase 0（需求本身有问题）

### 门禁记录与阶段出口（G2）

- 结论为 `pass` ⇒ **写入基准哈希**（门禁 G2）：由**主 Agent** 写入台账「门禁记录」行（`baseline-hash` = 被审产物集〔规约集 + 契约 + 设计说明〕的聚合内容哈希 + `mode` + `attempt`）；**并写入 `verified`（`pass` 时须为 `true`；裁判判定）**；
- **缺基准哈希 ⇒ 该门禁不成立**，不得向下游派发（下游 reconcile 会按 drift 处理）；
- `return` ⇒ 依 `AGENTS.md` 的返工模式判定权执行，退回目标阶段并**经阶段进入协议重新进入**。

---

## Phase 3: 实现 (Implementation)

**触发**: QC 通过

**Agent**: `engineering-frontend-developer`（前端切片）/ `engineering-backend-architect`（后端切片）
**支援**: `engineering-git-workflow-master`（提交规范，按需）+ `resolving-merge-conflicts`（冲突解决，按需）

**Skills**: `tdd` + `implement`

### 阶段进入协议（派发前必做）

派发本阶段**必须**走「阶段进入协议」：**preflight → reconcile → 派发**（顺序不可交换、不可省略；骨架见本文「阶段进入协议」节）。

- **preflight 三项**（任一不过 ⇒ **拦截并停在当前阶段**，不崩溃、不跳过、不硬着头皮上）：① 配置清单为**本阶段**引用的技能在技能库中存在；② 本阶段路由到的专家在专家定义集中存在；③ 本阶段的上游产物集**存在且非空**
- **reconcile**：比对上游门禁的基准哈希；三分支（相等 / 不等 / 无记录行）与 drift 五步路由见本文「阶段进入协议」节
- **门禁与超时预算**：本阶段门禁 = `G3`（逐 ticket 推进：**phase timeout 180 min + per-ticket timeout 30 min**，可按 ticket 覆盖，见本文「门禁质量」节）
- **blocked 出口**：缺权限 / 密钥 / 关键信息时走 `blocked` 并产出三段式 brief（缺什么 / 为什么它阻塞验收 / 需要人做什么具体动作）；能在**显式记录假设**的前提下继续推进时**禁止**声明 `blocked`
- **台账纪律（开工前必做）**：先在台账**勾掉已完成**条目 / **修正计划** / **确认验收标准仍然成立**；本阶段的**临时性验证改动随做随记**并在**阶段退出前**回滚；台账**只编辑不新建**、**禁止另发总结文件**（见本文「阶段进入协议」的「台账纪律」节）
- **逐 ticket 的 reconcile**：每张 ticket 开工前都要对**其阻塞集内全部** ticket 的产出去 reconcile（防「改完 A 再改 B 时 A 被动过」）。**串行语义下的等价表述** = 对上一张的产出去 reconcile —— 本阶段**按 blocking edges 顺序逐张串行推进**（见下方「切片性质与派发判据」的串行条款）。

### 切片性质与派发判据（本阶段的内部路由）

本阶段涉及**两个**实现专家（前端切片 / 后端切片），故"派给谁"必须由判据决定，**不得**由派发时的自由裁量决定。

**判定锚 = 该 ticket 的落点文件集**（不是技术栈）：

- 判据 = 从契约的 `What it delivers` 中读出的**落点文件集**，逐张机械核对；
- 锚选"落点文件集"而非"技术栈"的理由：本流水线构建的变更中存在**纯规则 / 纯文档 / 纯脚本型** ticket（其落点不含任何前端或后端代码），技术栈锚在这类 ticket 上**直接退化**为不可判定；而"文件集"是既有实践**已经在用**的判据（契约的 blocking edges 即按文件不相交排布）。

**派发规则**：

1. 每张 ticket 的 `执行者` 字段取值 = 实现专家标识（前端 / 后端）**或** `—`；
2. `执行者 = —` 表示该 ticket **不落前端或后端代码** ⇒ 由**主 Agent 自身**执行，**不派发**给实现专家；
3. **双栈必拆票**：单张 ticket 的落点文件集同时含前端与后端代码路径 ⇒ **必须拆票**；**禁止**双派发、**禁止**为一张 ticket 指定两个执行者（"一次一个垂直切片"与"一次一个执行者"必须同时成立）；
4. `执行者` 字段未填或与落点文件集不符 ⇒ **该契约不完整**，不得据此派发（preflight 拦截）。

**串行条款（本阶段的派发形态）**：

- 本阶段**按 blocking edges 顺序逐张串行推进**；**并行派发在本流水线不被承认**；
- **任何产物（含契约）不得声明**某张 ticket"可并行"或"可与另一张并行"；
- **"落点文件集不相交"的用途收窄**：契约**应当**按文件集不相交来**排布 blocking edges 以降低耦合**，但该排布**不构成**并发派发的授权；
- 引入并发（含台账并发写纪律、"reconcile 对象"由"上一张"改为"阻塞集"）属**状态机语义变更**，须以单独的 change + 决策记录承接，**不得**由本阶段的实现自行放宽。

### 会话规程（SDD 执行 harness · 交付绑定）

> 来源：目标仓 change `harness-delivery-hardening`（2026-10-19）；增量 `sdd-spec-acceleration`。与产品运行时「Agent harness 护栏」无关。

- **WIP=1**：任意时刻至多一张 ticket `in-progress`；基线红禁止开新票。
- **开场基线**：派发前跑约定 verify；红则先修基线。
- **TDD RGR（有意覆盖上游 `tdd`）**：循环为 Red→Green→**Refactor**。上游技能「Refactoring is not part of the loop」被规则层覆盖（**不改**该文件字节）。实现开场**必须** Read `tdd` **与** companion `tdd-readability`（preflight 查后者存在）。构造参 ≥8 或测试 arrange ≥3 同域裸构造 → 台账 **advisory** 记录（不单独挡 G3）。
- **自愈门禁环**（每张 ticket，禁止跳步宣称 done）：
  1. 开场基线 verify
  2. 先写/改测试 → 预期红（测试名宜可追溯 `AS-<id>`）
  3. 写最小实现 → 预期绿
  4. **Refactor**：在测试保持绿时收口结构（合并参数、命名工厂、加深模块等）；禁止跳过本步宣称 done
  5. 跑契约 verify；失败则读输出（宜含 ERROR/WHY/FIX）→ 自修 → 再跑，直至绿；连续失败达预算 → `blocked` 升级人工（**禁止**静默放弃门禁）
  6. 「命令+输出」入 workpad，**并**在 `### Refactor 收口` 写入本票 `done(<自述>)` 或 `N/A(<理由>)` 后才可将票标 `done`
- **契约左移（端到端宽度 · 保留门禁深度）**：跨 FE·BE、HTTP/MQ/事件契约的 change，契约草案（design 契约节或等价）与 AS **同轮 human-ok** 之前，不得开实现票；测试压力（AS）可先于实现生成。单模块无跨端契约可 N/A + 理由。**条件强制**：跨端须接口契约；触及持久化须 DDL/迁移草案。
- **测试一体化**：实现票之后派发 `testing-integration`——生成并执行 L2/L3（适用时 UI）、报告与缺陷清单、识别联调阻塞点；**不得**自填 `verified`。L1 主路径仍归实现者 TDD。
- **联调回修环**：L2/L3 verify 失败时，派发 `integration-diagnosis`（与 `testing-reality-checker` 分流）；workpad 须写诊断摘要（疑似端：契约 / 后端 / 前端 / 环境）与**迭代计数**；回流对应票修复；**默认最大迭代 3**（可在契约声明覆盖）；达上限 → `blocked` 或人工 `ACCEPT_WITH_RISKS`（风险入台账），**禁止**无限空转或静默标绿。
- **可选发布校验票**：仅当 change 声明需要上线/发版时，契约末增加「发布/冒烟校验」票并由 `release-verification` 执行（仍服从闭环门闩与 HITL）；不声明则 N/A，不新增默认 Phase。
- **Pass-state gating**：`done` / AC 勾选前须有「命令+输出」入台账（或等价 evidence）；无证据不得改完成态。
- **Maker ≠ Checker**：实现者与测试一体化均不得自填 `verified` / 自称 G3 `pass`。
- **角色锁**：实现中**禁止**静默改规约；若必须改 spec → 先作废 G2，退回 Phase 1。
- **双输入开工**：ticket 无 `AS refs` 不得标 `in-progress`。
- **干净交接**：结束时台账含证据指针、风险、下一步命令；宜含 `resume:` 三行（`phase` / `waiting-for` / `next-cmd`）。
- **三层终止 DoD**：跨进程/MQ/UI 须声明 L1/L2/L3，禁止仅 L1 宣称完成。
- **闭环门闩**：跨 seam change 须有主路径全链路验收项；G3 前过线。加载 `business-closed-loop-check`：对 IX/AS hop 用 CodeGraph 逐跳取证，写入 `evidence/closed-loop.md`（或 AS 等价表）；结论 ∈ {WIRED, BROKEN, N/A}；主路径未处理 `BROKEN` ⇒ 不得过线。跑 `python3 scripts/verify.py closed-loop` 作形状核对。
- **失败信息前瞻**：新/改 verify 宜含 ERROR/WHY/FIX。
- **Review 晋升**：Phase4 同类问题可晋升为可执行检查（另 change 落地）。
- **实现票三动作**（改前读路径 → 改中走真实入口 → 改后验可用验可读）：每张实现票（T01…，不含 W0/闭环/测试一体化/联调/发布）三块必填；文档类 change 可整表 `implement-trace N/A`。退出条件：三块非空且形状合规。机械核 = `python3 scripts/verify.py implement-trace`（advisory；真实性属语义审查）。**禁止**改上游 `implement` 技能字节。
- **G3 自检**：WIP / 基线 / 证据 / 双向·边界类 / 可证伪 / 独立判定 / 交接 / 三动作齐备（advisory）。
- **模板**：目标仓可复制 `templates/` 下 design（含 §0 S1–S5）、acceptance-samples、execution-contract、**requirements-decomposition**、**qc-report**。

### 执行步骤

```
⓪ **取测试来源**：加载本 change 的 **验收样本集** —— 它是测试的**来源**（每条样本含具体输入、预期与所对应的判据 ID；宜含 **verify** 命令列）。实现者**据此**写测试代码，**不自行发明断言**；样本未覆盖的判据 ⇒ 走 `blocked` 上报或按契约的 `returned` 回流，**不得**自行补造。
   ├─ **按边界类覆盖**：对每个**适用**的边界类产出样本与测试（清单与义务见 `test-quality` R1/R2；不适用类须声明理由）
   └─ **可证伪证据**：每条边界类测试须「种入缺陷 → 变红 → 回滚」并留「命令 + 输出」（见 `test-quality` R3；单侧证据不算满足）
① 加载 `tdd` **与** `tdd-readability` — seam-first + 可读性纪律：
   ├─ 确认 seam 位置（与 Phase 1 一致）
   ├─ 先写失败测试（red）
   ├─ 写刚好够的代码让它通过（green）
   ├─ **Refactor**（必做；覆盖上游「loop 内不做 Refactor」）
   └─ 一次一个垂直切片（非水平切片）

   测试纪律：
   ├─ 禁止循环断言（expect(add(a,b)).toBe(a+b)）
   ├─ 禁止水平切片（先写所有测试再实现）
   ├─ 禁止测试私有方法
   ├─ 禁止测实现细节
   ├─ 通过 seam（public interface）测试
   └─ 测试数据优先 Factory / Builder / Object Mother（见 `tdd-readability`）

② implement — 按 tickets 依赖序集成构建（tracer-bullet 逐张推进）
③ 定期跑 typecheck，最后跑全量测试
④ 提交到当前分支（遵循约定式提交，必要时 @engineering-git-workflow-master；遇 merge/rebase 冲突加载 resolving-merge-conflicts）
⑤ attempt 注入（依 ticket 的 `attempt` 字段与返工模式决定 prompt 语义）：
   ├─ attempt = 1（或推倒重来后归 1）⇒ 首次 kickoff：按契约从零实现
   └─ attempt > 1 且模式 = 微调回流 ⇒ 续做：prompt 必须显式写"从当前状态续做，不要重做已完成的调查"
```

### 产出
- 实现代码
- 测试代码
- 提交记录
- 台账 `### Refactor 收口` 行

### 边界
- ✅ 只按 contract 实现；TDD red→green→**refactor** 不可跳步
- ❌ 不扩大 scope；不测私有方法；不做审查（那是 Phase 4 的事）；**不改**上游 `tdd` 技能字节

### 刻意简化的标记（实现时必做）

- 刻意的临时简化（全局锁、平方级扫描、朴素启发式等）**必须**在同一行注释里**成对**留下两个键：`ceiling:`（这个简化在哪里失效）与 `upgrade:`（什么信号出现时应当升级）；口径见 [`AGENTS.md`](AGENTS.md) 的「刻意简化的可收割标记」节。
- **只有 `ceiling:` 而无 `upgrade:` 的行视为腐烂**，收割时单独标出，**不得**与合规行混同。
- **收尾时执行一次收割检索**（跳过依赖目录与构建产物），把「**合规行数 / 缺 `upgrade` 行数**」记入台账进度条目；供 Phase 4 复核。
- **作用域**：本纪律作用于**目标项目**的实现产物，不影响本规则集自身。

### 审查意见表态（Phase 4 退回后必做）

Phase 4 的**每条**意见（含 inline 意见）必须在此**三选一表态**：`accept` / `clarify` / `justified pushback`。

- **改代码之前先声明**所采取的模式：表态必须在**任何修复动作之前**落盘，禁止"先改一部分再声称已修复"；
- 表态记录落在**台账进度条目**（字段：`ticket` + `attempt` + 意见编号 + 表态 + 理由），**不另发文件**；
- **未表态的意见视为未处理** ⇒ Phase 4 复审**不通过**；
- 本角色**无权改判**返工模式，只能记录异议；异议若源于信息缺失且阻塞验收则走 `blocked`。

### 进入下一阶段条件
- [ ] 全部测试通过（green）
- [ ] 测试通过 seam 验证外部行为
- [ ] 无测试污染（实现耦合、循环断言、水平切片）
- [ ] **边界类覆盖差集为空**（每个适用边界类均有样本；不适用类已声明理由）
- [ ] **可证伪证据存在**（每条边界类测试附「命令 + 输出」）
- [ ] **构成深度 deep 证据形状** —— 分级 **fatal**（依据 `implementation-depth` R4/R6）；`python3 scripts/verify.py constituent-depth` PASS（deep 证据非纯占位）
- [ ] 已提交
- [ ] **Pass-state / WIP=1 / 交接**：每张 done 票有命令+输出；无多开 in-progress；台账含下一步
- [ ] **闭环门闩**（跨 seam）：主路径全链路过线 + hop 证据表无未处理 BROKEN；或显式 N/A + 理由；`verify.py closed-loop` PASS（适用时）
- [ ] **Refactor 收口行形状** —— 分级 **fatal**（依据 `tdd-loop-readability` / `gate-quality`）：每个已完成实现票有合规 `done(自述)` 或 `N/A(理由)`；`python3 scripts/verify.py refactor-log` PASS
- [ ] **能力补全 · coverage（fatal）**：活动 change **须**在证据角色目录（或 change 根）产出覆盖矩阵；运行 `python3 scripts/verify.py coverage`，结论须 **PASS**；**FAIL ⇒ 阻断 G3**。in-progress/reviewed 起，`presence` 要求 coverage；不适用须 `> N/A: 理由`。依据 `capability-completeness` R4/R7。覆盖证明走证据角色目录（已在 G3 `evidence/**` 并集内），不另改 G3 静态 paths。passing 行证据不得含「（示例）」占位，且须能追到 `evidence/test-results.md` 测试 ID。
- [ ] **测试执行证据 · test-evidence（advisory）**：运行 `python3 scripts/verify.py test-evidence`（可选 `--strict`）；核对 test-results 汇总、passing↔明细、G3 下 P0 非全 planned、gap 的 owner+处置。默认缺口只记 `ADVISORY:` 且 PASS；`--strict` 升 FAIL。依据 `test-effectiveness-and-readability`。
- [ ] **质量度量 · quality-metrics（advisory）**：运行 `python3 scripts/verify.py quality-metrics`（可选 `--strict`）；核对固定度量行与命令/频率/结果或 N/A。默认 ADVISORY；`--strict` 升 FAIL。审查报告须引用质量度量节。依据 `test-effectiveness-and-readability`。
- [ ] **实现票三动作 · implement-trace（advisory）**：运行 `python3 scripts/verify.py implement-trace`（可选 `--strict`）；核对实现票改前/改中/改后三块形状。默认缺口只记 `ADVISORY:` 且 PASS；`--strict` 升 FAIL。真实性属语义审查。依据 `implementation-handoff-actions`。
- [ ] **故障推导表存在（信号触发或高风险时）且反向验证 ≥1** —— 分级 **fatal 形状**（依据 `topology-fault-derivation`）：`test-strategy` §4′ 七信号齐（或合法 N/A）；触发时 §4″ ≥1 且结论为「抓住」。机械核 = `python3 scripts/verify.py fault-derivation`（子命令本身 advisory；`--strict` 升 FAIL）。不重复定义 10 类边界。
- [ ] **写入基准哈希**（门禁 G3：被审产物集 = 规约集 + 契约 + 实现产物集〔契约落地清单去重〕+ 证据角色目录；**不含**整份台账 workpad；由**主 Agent** 写入台账「门禁记录」行）—— **缺此项（基准哈希，以及 `pass` 时的 `verified = true`）即该门禁不成立**

---

### 人工决策门禁（统一决策体系 · 全阶段适用）

**适用范围**：`templates/decision-matrix.json` 中 L2/L3 的决策，以及任务/专家显式声明的 `decision_types`。L1（普通实现细节）不弹窗。

**强制调用链**（不得只在独立模块实现）：

专家发现核心决策 → `DecisionPolicy` 判级 → `DecisionBroker` 持久化请求与 challenge → 宿主适配器写交互信封 → 宿主执行原生交互（ZCode `AskUserQuestion` / Cline `ask_followup_question` / 其他宿主结构化聊天或终端）→ 真实用户答复经 `decision_ctl.py respond` 写回（须回显 challenge；`native-tool`/`host-bridge` 须带 host-session）→ `DecisionGate` 重校验（状态 / 信任来源 / 适配器一致性 / L3 哈希绑定 / 过期 / 输入与门禁漂移）→ 恢复任务。

**命令入口**：

- `python3 scripts/decision_ctl.py init --change-dir <dir> [--applicable 3:budget_increase]`
- `python3 scripts/decision_ctl.py probe|status|request|respond|verify|resume-check ...`
- `python3 scripts/workflow_ctl.py decision ...`（主控制器透传，不另建第二套）
- 机械核：`python3 scripts/verify.py decision`（默认 advisory；`--strict` 升 FAIL）

**统一请求协议**：至少含 `decision_id / run_id / change_id / phase / task_id / expert_role / decision_type / decision_level / title / question / options / recommended_option / recommendation_reason / tradeoffs / risks / evidence_refs / affected_tasks / blocks_phases / input_hash / gate_hash / status`。`blocks_phases` 为可选列表（CLI：`--blocks-phase`，可重复）：声明该未决澄清会阻断哪些后续阶段入口（例：Phase 0 业务题影响选型时 `--blocks-phase 1`）；未声明则**不**因任意 Phase 0 未答题冻结 Phase 1。任务级隔离仍用 `affected_tasks`。推荐方案**不得**自动成为审批结果。

**宿主能力等级**：`H3` 原生结构化弹窗、`H2` 原生交互提问、`H1` 结构化聊天或终端确认、`H0` 无可靠人工通道。优先用最高等级；H2/H3 不可用时允许**显式降级**到真实人工通道；H0 必须阻塞；**禁止**把 CLI 输出、Markdown 文本或审批 JSON 冒充原生弹窗，**禁止**虚构工具名。

**接线点（必须真实生效）**：`workflow_run.execute`（模型调用前强制检查；worker 返回 `DECISION_REQUIRED` 时持久化并阻塞）、`workflow_ctl run/resume`、`flow_gate phase/dispatch/task-done/done`、`runtime/cline/worker.mjs` 的 `request_decision` 工具。宿主交互本身由宿主模型执行；Python 子进程不假装能打开宿主 UI。

**禁止**：Agent 代填/代批、无响应视为同意、跨任务复用审批、哈希漂移后沿用旧审批、宿主切换导致提权、CLI/DAG/恢复入口绕过。

## Phase 4: 审查 (Code Review)

**触发**: Phase 3 提交完成

**Agent**: `engineering-code-reviewer`（**裁判，只审不修**）
**支援**: `testing-api-tester` / `testing-performance-benchmarker`（出证据，按需，不评判）

**Skills**: `code-review`

**隔离**：默认新 context / 新 subagent。审核者确认无法自行开新会话时，主 Agent 必须发起 L3 `independent_review_delegation` 弹窗；批准后只能启动无记忆子代理（仅 task brief + 共享文档清单，不继承上下文），报告须写 `review_mode=delegated-no-memory-subagent` / `delegation_decision` / `context_inheritance=none` / `shared_inputs`。

### 阶段进入协议（派发前必做）

派发本阶段**必须**走「阶段进入协议」：**preflight → reconcile → 派发**（顺序不可交换、不可省略；骨架见本文「阶段进入协议」节）。

- **preflight 三项**（任一不过 ⇒ **拦截并停在当前阶段**，不崩溃、不跳过、不硬着头皮上）：① 配置清单为**本阶段**引用的技能在技能库中存在；② 本阶段路由到的专家在专家定义集中存在；③ 本阶段的上游产物集**存在且非空**
- **reconcile**：比对上游门禁的基准哈希；三分支（相等 / 不等 / 无记录行）与 drift 五步路由见本文「阶段进入协议」节
- **门禁与超时预算**：本阶段门禁 = `G4`（**分级判定**见 [`AGENTS.md`](AGENTS.md)；**超时预算**见本文「门禁质量」节）
- **blocked 出口**：缺权限 / 密钥 / 关键信息时走 `blocked` 并产出三段式 brief（缺什么 / 为什么它阻塞验收 / 需要人做什么具体动作）；能在**显式记录假设**的前提下继续推进时**禁止**声明 `blocked`
- **台账纪律（开工前必做）**：先在台账**勾掉已完成**条目 / **修正计划** / **确认验收标准仍然成立**；本阶段的**临时性验证改动随做随记**并在**阶段退出前**回滚；台账**只编辑不新建**、**禁止另发总结文件**（见本文「阶段进入协议」的「台账纪律」节）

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

   Spec 轴额外必查：`evidence/requirement-trace.md` 的
   `INT → REQ → 设计/ADR/选型 → 任务 → AS/测试 → 证据` 链；
   缺失/冲突逐条写入审查报告（不得以「实现看起来对」替代追溯）。

② 需要证据时（API 行为 / 性能对比）→ @testing-api-tester / @testing-performance-benchmarker 出证据
③ 发现 bug → @testing-reality-checker 产出诊断单：
   Phase 1: 构建反馈循环（pass/fail 信号）
   Phase 2: 复现 + 最小化
   Phase 3: 3-5 个可证伪假设
   Phase 4: 验证
   → 诊断单回流 Phase 3 修复，修复后由 code-reviewer 验证回归测试
④ 用户要开/更新 PR 时 → 加载 `pr` 写 PR body：
   Summary（最小可视化）/ Evidence（before-after）/ Merge Danger（one-way|two-way + blast radius）
   └─ 使用 CONTEXT.md 领域词；不替代 triage；不构成门禁 fatal
```

### 产出
- `openspec/changes/{name}/review-report.md` — 审查报告（双轴），结论只能是 `pass` / `return-to-phase-3`
- `return` 类结论**必须**声明**返工模式**（`微调回流` / `推倒重来`）—— **缺模式字段的报告不成立**
- 如有 bug：诊断单（不是修复代码）
- **每轴必须含「本轴未覆盖」段**（逐条列出不由本轴判定的问题类别 + 其应走的通道），且**结论段必须声明**"本结论只对该覆盖范围成立" —— 见 [`AGENTS.md`](AGENTS.md) 的「审查范围的排他声明」节

### 边界
- ✅ 只出报告和诊断单
- ❌ 不直接修改实现代码 —— 修复是 Phase 3 实现专家的职责

### 审查范围的排他声明（报告必含）

- **每轴必须含一段「本轴未覆盖」**：逐条列出**不由本轴判定**的问题类别，并指明其应走的通道（另一轴 / 普通审查 / 独立测试 / 架构体检）。
- **类别按该轴的实际职责列举，不得照抄模板** —— 照抄即退化为无信息量的套话。
- **「测试质量」维度必须显式处置**：双轴**均不审**测试代码 ⇒ 报告必须把「测试质量」（边界类覆盖与可证伪证据）明确**落入某一轴**或**显式列为「本轴未覆盖」**并指明通道（依据 `test-quality` R4；**不得**以 `pass` 静默掩盖该盲区）。
- **报告必含 `limitations` 段**：逐条登记「本结论覆盖不到的情形」与**未解决的未知**；**不得**把 `pass` 表述为「绝对完成」（依据 `completion-verification` R4）。
- **结论段必须声明**：本结论**只对该覆盖范围成立**；**不得**把 `pass` 表述为"代码没问题"。
- **单轴执行时必须声明**：若某轴本次未实际执行，须写明"本次仅覆盖 X 维度，Y 维度未审"，使下游**不得**据该结论推断未审维度。
- 口径（为什么与要求全文）见 [`AGENTS.md`](AGENTS.md) 的「审查范围的排他声明（Phase 4 必填）」节。

### 表态完整性核对（复审前必做）

- 逐条核对 Phase 3 是否已对**每条**意见（含 inline）在台账表态（`accept` / `clarify` / `justified pushback`）；
- 表态记录字段完整性：`ticket` + `attempt` + 意见编号 + 表态 + 理由；
- **未表态的意见视为未处理** ⇒ 复审结论**不得**为 `pass`，只能是 `return-to-phase-3`。

### 能力补全 · standards（fatal）

- 运行 `python3 scripts/verify.py standards`：双文件存在时结论须 **PASS**；**FAIL ⇒ 阻断 G4**。依据 `capability-completeness` R5。
- **标准文件不存在仍 SKIP**（不伪造 FAIL）；一旦仓库纳入语言标准与审查清单，本项即按 fatal 执行。

### 路由
- **通过** → Phase 5
- **需修复** → 退回 Phase 3（附诊断单）

### 门禁记录与阶段出口（G4）

- 结论为 `pass` ⇒ **写入基准哈希**（门禁 G4）：由**主 Agent** 写入台账「门禁记录」行（`baseline-hash` = 被审产物集〔实现产物集 + 规约集〕的聚合内容哈希 + `mode` + `attempt`）；**并写入 `verified`（`pass` 时须为 `true`；裁判判定）**；
- **缺基准哈希 ⇒ 该门禁不成立**；
- 返工模式判定权四级（裁判声明必填 / 主 Agent 最终 / 接收方无权 / 用户可推翻）见 [`AGENTS.md`](AGENTS.md) 的 Routing Rules 段。

---

## Phase 5: 归档 & 同步 (Archive & Sync)

**触发**: 审查通过

**Agent**: `engineering-technical-writer`

**Skills**: `openspec-archive-change` + `openspec-sync-specs`

### 阶段进入协议（派发前必做）

派发本阶段**必须**走「阶段进入协议」：**preflight → reconcile → 派发**（顺序不可交换、不可省略；骨架见本文「阶段进入协议」节）。

- **preflight 三项**（任一不过 ⇒ **拦截并停在当前阶段**，不崩溃、不跳过、不硬着头皮上）：① 配置清单为**本阶段**引用的技能在技能库中存在；② 本阶段路由到的专家在专家定义集中存在；③ 本阶段的上游产物集**存在且非空**
- **reconcile**：比对上游门禁的基准哈希；三分支（相等 / 不等 / 无记录行）与 drift 五步路由见本文「阶段进入协议」节
- **门禁与超时预算**：本阶段门禁 = `G5`（**分级判定**见 [`AGENTS.md`](AGENTS.md)；**超时预算**见本文「门禁质量」节）
- **blocked 出口**：缺权限 / 密钥 / 关键信息时走 `blocked` 并产出三段式 brief（缺什么 / 为什么它阻塞验收 / 需要人做什么具体动作）；能在**显式记录假设**的前提下继续推进时**禁止**声明 `blocked`
- **台账纪律（开工前必做）**：先在台账**勾掉已完成**条目 / **修正计划** / **确认验收标准仍然成立**；本阶段的**临时性验证改动随做随记**并在**阶段退出前**回滚；台账**只编辑不新建**、**禁止另发总结文件**（见本文「阶段进入协议」的「台账纪律」节）

### 执行步骤

```
① 加载 openspec-archive-change
   └─ change/{name}/ → changes/archive/{name}/
② 加载 openspec-sync-specs
   └─ 本地 specs/ ↔ 远端同步
③ 更新进度记录
④ （advisory）会话若走过弯路或机械失误反复出现 → 可选 `/retro`
   └─ 只改 agent 环境（导航指针 / 自动检查 / 审查 standards / 工具经济），不改业务代码
   └─ 与「Phase 4 同类问题 ≥2 → 晋升可执行检查」同向；retro 建议须记入台账或另开规则 change
```

### 产出
- `openspec/changes/archive/{name}/` — 只读归档
- `openspec/specs/` — **共享规约目录**（Phase 5 的同步目标；与 Phase 1 的变更局部规约目录 `openspec/changes/{name}/specs/` 是两个不同的落点，配置清单分开声明）
- （可选）retro 建议清单 — 非门禁产物

### 边界
- ✅ 只做归档、同步、发布产物；retro 仅改环境建议
- ❌ 不修改实现代码；不改写已归档 spec 的语义

### 阶段出口（G5）

- 归档与同步完成 ⇒ 由**主 Agent**写入台账「门禁记录」行：`baseline-hash`（被审产物集 = 归档目录内容清单 + 同步结果）+ `mode` + `attempt`；
- **缺基准哈希 ⇒ 该门禁不成立**；本阶段为流水线终点，无下游派发。

**阶段完成条件**：

- [ ] change 已归档到 `openspec/changes/archive/`
- [ ] 共享规约已同步
- [ ] **写入基准哈希**（门禁 G5）—— **缺此项（基准哈希，以及 `pass` 时的 `verified = true`）即该门禁不成立**

---

## 独立流程

### 架构健康检查（重点）

**触发**: 定期（每周/大版本前）或手动；**默认范围 = 近期热点或用户点名区域**（YAGNI）。全库扫描**仅当用户显式要求**或大版本/迁移前的有意昂贵调查——禁止默认全库自动体检。

**Agent**: `agents-orchestrator`（路由）→ 选中候选后 Phase 0 由 `product-manager` 接手 → Phase 1 由 `engineering-software-architect` 承接加深设计

**Skill**: `improve-codebase-architecture`（探索+HTML）；细化依赖 `grilling` / `domain-modeling` / `codebase-design`（含 `DEEPENING.md`、`DESIGN-IT-TWICE.md`）+ `codegraph-impact`（结构影响面）

```
① 划定范围：用户点名优先；否则 git log 热点。禁止无请求的全库默认扫。
② 有机探索 + deletion test（浅模块 / 概念跳动 / 泄漏 / 难测）
③ 生成 HTML 报告（$TMPDIR；不进仓）
   ├─ 每个候选：Files / Problem / Solution / Benefits / Before-After
   ├─ Recommendation strength：Strong / Worth exploring / Speculative
   └─ Top recommendation +（若冲突）ADR callout
④ 用户选候选（此时仍不提出最终 interface）
⑤ Phase 0 grilling 闭环（product-manager；强制）：
   ├─ 加载 grilling + domain-modeling：约束、seam、加深形状、哪些测试能留下
   ├─ 新概念 → 即时写入 CONTEXT.md；打磨模糊术语同上
   ├─ 用户以 load-bearing 理由拒绝 → 提议写 ADR（跳过「现在不值得」等临时理由）
   ├─ 候选与既有 ADR 冲突：仅当 friction 大到值得 reopen 时提出，并在候选/台账标 warning
   └─ 形状不清或 Strong 且存在 ≥2 种合理 interface → 运行 codebase-design DESIGN-IT-TWICE
⑤′ 结构影响面（选中候选后、⑥ 之前；强制）：
   ├─ 对候选热点符号/模块跑 CodeGraph explore（ensure/status 纪律同 Phase 1 ①′）
   ├─ 摘要写入候选说明或随后 change 的 design 证据节
   └─ ⑥ DEEPENING 真/假 seam 标注须引用该摘要
⑥ 进入 Phase 1 前的加深 brief（architect；强制）：
   ├─ 必读 codebase-design/DEEPENING.md：为加深簇标注依赖类别
   │    （in-process / local-substitutable / ports&adapters / true-external mock）
   ├─ 遵守 seam 纪律：one adapter = 假想 seam；two adapters = 真 seam（佐证来自 ⑤′）
   ├─ 测试策略 replace-don't-layer：新 interface 测通后删除浅模块废测
   └─ 跨 seam / 新基础设施 / 跨进程 → 契约须含 W0 且 DoD=L3（既有硬门禁）
⑦ 产出 → 新 change（proposal/design/contract）→ Phase 2 QC → …（HTML/候选 ≠ 完成证据，不得跳过 QC）
```

### Wayfinding（大雾规划）

**触发**: 单 session 装不下、通往 destination 的路尚在 fog 中（绿野 / 巨型特性）；主 Agent / grill Intent Pre-Pass 判定范围过大时**建议**本流程，不得硬塞单次 Phase 0。

**Agent**: `agents-orchestrator`（路由）+ 人类 HITL；research 票可 AFK

**Skill**: `wayfinder`（内用 `grilling` / `domain-modeling` / `research` / `prototype`）

```
① Chart：命名 Destination → breadth-first 浮现 frontier → 建 wayfinder:map + decision tickets
② Work：每 session 至多 resolve 一张非 research 票；fog→ticket 升级纪律见技能正文
③ 路清后 hand off 到 Phase 0/1（to-spec / opsx-propose）—— **禁止** map 直跳 Phase 3 implement
④ Out of scope 永不 graduate；重画 Destination 须新 effort
```

### Triage（外来请求队列）

**触发**: 外部 issue / PR / 原始请求堆积，需要变成 agent-ready；**不**用于 `/to-tickets` 已产出的契约票。

**Skill**: `triage`（状态机：needs-triage → needs-info / ready-for-agent / ready-for-human / wontfix）

```
① 展示待关注桶 → 维护者挑选
② 冗余/既有实现检查 + .out-of-scope 对照
③ 必要则 grill；ready-for-agent 时写 AGENT-BRIEF
④ ready-for-agent → 并入主流程 Phase 0/1 或小票 /implement（仍受 QC 等门禁约束）
```

### 调试

**触发**: 出 bug 时（不绑定 pipeline）

**Agent**: `testing-reality-checker`（诊断）→ 修复回流 Phase 3

**Skill**: `diagnosing-bugs`

```
6 步循环：反馈循环 → 复现 → 假设 → 验证 → 修复 → 清理
证据驱动：没有复现不动手；每个假设可证伪
修复由 Phase 3 实现专家执行，reality-checker 负责诊断与回归验证
后事分析 → 架构问题交给 improve-codebase-architecture
会话收尾可跑 retro（改环境，不改业务代码）
```

---

## 会话边界（phase-boundaries）

会话内「告一段落」的间隙才做上下文处置；**禁止**在 mid-phase compact。有序判定（自上而下，命中即停）：

1. **Continue** — 下一阶段仍需要本阶段作 primary source，或 smart zone（约 150k）仍够用 → 留下。
2. **`/clear`** — 本会话内容对下一步可丢弃 → 清空（最便宜；旧会话仍可回看）。
3. **`/handoff`** — 仅当需要**便携性**：换 harness、换目录/仓库、交给同事、mid-phase fork 旁路（含 prototype 独立目录）。产出写 `$TMPDIR`，含 suggested skills。
4. **Subagent** — 任务可 AFK、边界清晰 → 派生子窗口，本会话不动。
5. **`/compact`** — 以上皆否时的默认落点（**不是首选**）；须带下一阶段指令以免摘要抹平决策。

**与台账「干净交接」的二分法**（不得混用为唯一真相）：

| 机制 | 载体 | 适用 |
|------|------|------|
| 干净交接 | change `workpad.md`（证据指针 / 风险 / 下一步 / resume） | **同一流水线内** ticket/attempt 续跑 |
| `/handoff` | OS temp markdown | **跨 harness / 目录 / 同事 / prototype 旁路** |

workpad 是流水线状态权威；handoff **不得**替代 workpad 门禁记录。

---

## 稳定性护栏（跨阶段技能，内置于 `.opencode/skills/`）

稳定性护栏与扩展挂载技能的**挂载点与用途**属"谁用哪个技能"，权威落点 = [`AGENTS.md` §技能清单](AGENTS.md)（含上游快照标识与技能库同步记录的位置）。

本文件声明**操作挂载时机**：

| 时机 | 技能 |
|------|------|
| Phase 3 合并冲突 | `resolving-merge-conflicts` |
| 项目初始化一次 | `setup-pre-commit` / `setup-matt-pocock-skills` |
| 跨 harness/目录/同事/旁路 | `handoff`（见上节二分法） |
| 大雾多会话规划 | `wayfinder`（独立流程） |
| Phase 0 ungrillable / wayfinder prototype 票 | `prototype` |
| 文档写作规范 | `writing-for-agents` |
| Phase 0 访谈原语 | `grilling` |
| blocked 人机步骤 | `wizard` |
| Phase 4 后写 PR body（用户要开 PR 时） | `pr`（Summary 可视化 / Evidence / Merge Danger） |
| Phase 5 后或失败会话收尾（advisory） | `retro`（改 agent 环境：导航指针/检查/standards/工具经济） |
| 用户**显式**要求并行 integration-branch 编排 | `implement-spec`（非默认；见 AGENTS 约束；不得自填 `verified`） |

---

## 路由规则（Routing Rules）

阶段与专家的**对应关系**属决策，权威落点 = [`AGENTS.md` §Routing Rules](AGENTS.md)。本文件不复制该表。

各阶段的**出口条件**见本文各阶段小节的「进入下一阶段条件」/「门禁记录与阶段出口」/「阶段出口」段 —— 路由判定由主 Agent 依该段执行（不满足即**拦截并停在当前阶段**并退回对应阶段）。

---

## 上手（不在本文件）

环境要求、安装、跑一次变更的**最短路径**与目录结构属引导内容，唯一权威落点 = [`README.md`](README.md)。

---
