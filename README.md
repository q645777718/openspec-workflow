# OpenSpec Workflow — 专家配对版多 Agent Pipeline

**Spec-Driven Development (SDD) + Matt Pocock 工程技能 + agency-agents-zh 专家角色** — 融合规约驱动开发、代码质量工程实践与精选专家人设的 6 阶段多 Agent 工作流。

---

## 概述

本项目是一个 **OpenCode Agent 工作流模板**，在标准 OpenSpec 规约驱动开发流程的基础上：

1. 集成了 Matt Pocock 的工程技能（TDD、Code Review、Grilling 需求对齐等）作为**方法论**
2. 从 [agency-agents-zh](https://github.com/jnMetaCode/agency-agents-zh) 精选 12 个专家担任各阶段角色（`.opencode/agents/`），每个专家带**职责边界硬约束**

**专家回答「我是谁」，skill 回答「我怎么干活」—— 两层互补。**

### 四条铁律

1. **编排者不干活** — `agents-orchestrator` 只路由、只传递产物
2. **裁判不修理工** — Phase 2 质检 / Phase 4 审查只出报告，bug 一律回流 Phase 3 修复
3. **边界即法律** — 专家文件末尾「🚧 职责边界」与人设冲突时，以边界为准
4. **单一对外入口** — 用户只与主 Agent 交付；全部专家 `mode: subagent`，由主 Agent 按路由表调度，产物回流主 Agent 汇总

### 核心流程

```
Phase 0: 对齐     ← 一次一问的 Grilling 需求澄清
     ↓
Phase 1: 设计     ← Deep Module / Seam 接口设计
     ↓
Phase 2: 方案质检  ← 独立质检检查
     ↓
Phase 3: 实现     ← TDD 垂直切片（强制）
     ↓
Phase 4: 审查     ← 双轴审查（编码规范 + 规约符合度）
     ↓
Phase 5: 归档同步  ← 变更归档 + 规约同步
```

### 相比标准 OpenSpec 的增强

| 能力 | 标准 OpenSpec | 增强版 |
|------|-------------|--------|
| 需求对齐 | 对话写 spec | Grilling 一次一问 + 术语表 + ADR |
| 模块设计 | 无 | Deep Module / Seam / 删除测试 |
| 测试纪律 | 无 | TDD red-green + 垂直切片 + 禁止循环断言 |
| 代码审查 | 有（单轴） | 双轴（Standards 轴 + Spec 轴并行） |
| 调试方法 | 无 | 6 阶段循环（反馈环→复现→假设→验证→修复→清理） |
| 架构体检 | 无 | HTML 报告 + 热点扫描 + 可视化分析 |
| 角色定义 | 笼统（general-purpose 等） | 12 个专家人设 + 职责边界硬约束（输入/输出/禁止） |

### 专家配对速查

| 阶段 | 专家（`@slug` 调用） |
|------|---------------------|
| 全流程路由 | `agents-orchestrator` |
| Phase 0 对齐 | `product-manager` |
| Phase 1 设计+规约 | `engineering-software-architect` |
| Phase 2 方案质检 | `project-manager-senior`（只审） |
| Phase 3 实现 | `engineering-frontend-developer` / `engineering-backend-architect` |
| Phase 4 审查 | `engineering-code-reviewer`（只审） |
| Bug 诊断 | `testing-reality-checker`（只诊断） |
| Phase 5 归档 | `engineering-technical-writer` |

---

## 环境要求

- **Node.js** >= 18（用于 `npx` 安装技能）
- **OpenCode**（Agent 运行环境）
- **Git**（版本管理）

## 安装

### 1. 克隆项目

```bash
git clone https://gitee.com/October123123/openspec-workflow.git
cd openspec-workflow
```

### 2. 技能（已内置，无需安装）

19 个流水线技能（中文版）已内置于 `.opencode/skills/`，上游快照与清单见 `.opencode/skills/UPSTREAM.md`。

如改用在线安装，与内置**二选一**（双装会导致每个技能装两遍）：

```bash
npx skills@latest add vinvcn/mattpocock-skills-zh-CN
```

### 3. 专家 Agent（已随本项目提供）

12 个精选专家已在 `.opencode/agents/`，OpenCode 中通过 `@slug` 调用（如 `@engineering-code-reviewer`）。

如需重新生成或更新：

```bash
git clone https://github.com/jnMetaCode/agency-agents-zh.git
cd agency-agents-zh
./scripts/convert.sh --tool opencode
# 按需挑选 output/opencode/agents/*.md 复制到本项目 .opencode/agents/
# ⚠️ 只保留配对表中的 12 个 —— 全量安装 268 个会稀释 Agent 匹配命中率
```

### 4. 初始化配置

在 OpenCode 中运行一次：

```
/setup-matt-pocock-skills
```

这将配置 Issue Tracker（GitHub Issues）和 triage labels。

### 交付模型（重要）

**用户只与一个主 Agent 交付。** 12 个专家全部是 `mode: subagent`，不进入主 Agent 选择器，由主 Agent 按路由表（见 `AGENTS.md`）调度，所有产物回流主 Agent 统一汇总。详见 `WORKFLOW.md` 铁律 4。

---

## 完整工作流

### Phase 0: 对齐（新增）

**目标**：在写任何规约之前，通过结构化对话彻底对齐需求。

**Agent**：`product-manager`（产品经理）

**执行**：

```
/grill-with-docs "我想实现..."
```

Grilling 协议：
- 一次只问一个问题（不问多个，避免混淆）
- 事实从环境找，决策问用户
- 每个问题提供推荐答案
- 走遍决策树的每个分支
- 用户确认理解后才前进

**产出**：
- `CONTEXT.md` — 领域术语表（实时更新）
- `docs/adr/` — 架构决策记录（仅对难回退的决策创建）

**验收**：
- [ ] 术语已精确定义到 CONTEXT.md
- [ ] 关键决策已记录（如需）
- [ ] 用户确认 shared understanding

---

### Phase 1: 设计 + 规约

**目标**：基于对齐结果，设计模块接口并编写规约。

**Agent**：`engineering-software-architect`（软件架构师）

**执行**：

```bash
opsx-propose "my-change-name"
```

设计原则（codebase-design）：
- **Deep Module** — 小接口背后藏大量行为
- **Seam** — 确定模块接口的位置（调用者和测试走同一个门）
- **删除测试** — 删掉这个模块，复杂度会消失还是转移？
- **依赖注入** — 接收依赖，不在内部创建
- **返回结果** — 不产生副作用，便于测试

**产出**：
- `openspec/changes/{name}/specs/` — 规约
- `openspec/changes/{name}/execution-contract` — 执行契约

**验收**：
- [ ] 规约写入指定目录
- [ ] 模块接口已设计（seam 已确定）
- [ ] 契约已生成
- [ ] 使用 CONTEXT.md 词汇

---

### Phase 2: 方案质检

**目标**：独立审查规约和契约的质量。

**Agent**：`project-manager-senior`（高级项目经理，**只审不修**）

**检查项**：

```
□ 规约完整性（是否覆盖所有需求？）
□ 规约一致性（术语前后一致？）
□ 可测试性（功能是否可以验证？）
□ 范围合适（不多不少？）
□ 术语与 CONTEXT.md 一致？
□ 设计决策不违反现有 ADR？
```

**产出**：质检报告（通过 / 需修改 / 拒绝）

**路由**：
- 通过 → Phase 3
- 需修改 → 退回 Phase 1
- 拒绝 → 退回 Phase 0

---

### Phase 3: 实现（TDD 强制）

**目标**：基于已批准的契约，用 TDD 纪律实现代码。

**Agent**：`engineering-frontend-developer` / `engineering-backend-architect`（按切片类型选择）
**支援**：`engineering-git-workflow-master`（提交规范，按需）

**执行**：

```bash
opsx-apply "my-change-name"
```

TDD 纪律（每条变更强制）：
- **Seam-first** — 先确认接缝位置，再写测试
- **Red → Green** — 先写失败测试，再写刚好通过的代码
- **垂直切片** — 一次走通完整路径（非水平切片）
- **禁止**循环断言（`expect(add(a,b)).toBe(a+b)` 永远不会失败）
- **禁止**测试私有方法
- **禁止**测试实现细节

**产出**：实现代码 + 测试代码 + 提交记录

**验收**：
- [ ] 全部测试通过
- [ ] 测试通过 seam 验证外部行为
- [ ] 无测试污染
- [ ] 已提交

---

### Phase 4: 审查（双轴并行）

**目标**：双轴审查代码，确保既符合规范又满足规约。

**Agent**：`engineering-code-reviewer`（代码审查员，**裁判只审不修**）
**支援**：`testing-api-tester` / `testing-performance-benchmarker`（出证据，按需）

**执行**：

```
/code-review
```

**双轴架构**：

```
Standards 轴                    Spec 轴
（sub-agent A 并行执行）           （sub-agent B 并行执行）
┌──────────────────────┐       ┌──────────────────────┐
│ • 编码规范检查        │       │ • 规约符合度检查      │
│ • 12 种坏味道检测：    │       │ • 遗漏功能检测        │
│   - Mysterious Name  │       │ • Scope creep 检测    │
│   - Feature Envy     │       │ • 实现错误检测        │
│   - Duplicated Code  │       └──────────┬───────────┘
│   - Primitive Obsession│                │
│   - Shotgun Surgery  │                 │
│   - ...（共 12 项）   │                 │
└──────────┬───────────┘                 │
           │                              │
           ▼                              ▼
     ┌──────────────────────────────────────┐
     │      汇总报告（不合并、不排序）        │
     │  两个轴独立呈现，互不干扰              │
     └──────────────────────────────────────┘
```

如果发现 bug：
- 调用 `@testing-reality-checker` 产出**诊断单**（复现步骤 + 最小化用例 + 可证伪假设）
- 诊断单回流 Phase 3 由实现专家修复，code-reviewer 只验证回归测试
- **裁判不修理工** —— 审查者不直接改实现代码

**产出**：审查报告（通过 / 需修复）

**路由**：
- 通过 → Phase 5
- 需修复 → 退回 Phase 3

---

### Phase 5: 归档 + 同步

**目标**：将已完成变更归档，同步规约。

**Agent**：`engineering-technical-writer`（技术文档工程师）

**执行**：

```bash
opsx-archive "my-change-name"
```

**步骤**：
1. `openspec/changes/{name}/` → `openspec/changes/archive/{name}/`
2. 本地规约与远端同步

**产出**：
- 归档目录（只读）
- 规约已同步

---

## 独立流程

### 架构健康检查

**触发**：每周或大版本前运行一次

```
/improve-codebase-architecture
```

**步骤**：
1. 扫描代码库热点（`git log --oneline` 找高频变动文件）
2. 有机探索（删除测试、模块深度评估）
3. 生成 HTML 报告（存在系统临时目录，不污染代码库）
4. 可视化分析（Mermaid 图 + Before/After 对比）
5. 用户挑选候选 → Grilling细化 → 形成新 change

**产出**：HTML 架构体检报告（浏览器打开查看）

### 调试

**触发**：任何时候出 bug

**Agent**：`testing-reality-checker`（现实检验者，**只诊断，修复回流 Phase 3**）

**Skill**：`diagnosing-bugs`

**6 阶段循环**：
1. **构建反馈环** — 不惜代价构建 pass/fail 信号（最重要的一步）
2. **复现 + 最小化** — 确认是用户的 bug，缩小到最简复现
3. **生成 3-5 个假设** — 每个必须可证伪（"如果 X 是原因，改变 Y 会让 bug 消失"）
4. **验证** — 一次改一个变量
5. **修复 + 回归测试** — 在正确的 seam 写回归测试（先测再修）
6. **清理 + 后事分析** — 清理日志，分析什么可以防止这个 bug

---

## 目录结构

```
.
├── AGENTS.md                    ← 多 Agent 管道定义
├── WORKFLOW.md                  ← 完整执行流程（中英双语）
├── CONTEXT.md                   ← 领域术语表（Grilling 时填充）
├── README.md                    ← 本文件
├── package.json                 ← 项目元信息
├── .opencode/                   ← 系统文件（勿手动编辑）
│   ├── agents/                  ← 精选专家 Agent（12 个，agency-agents-zh）
│   ├── commands/opsx-*          ← OpenSpec 命令
│   └── skills/openspec-*        ← OpenSpec 技能
├── docs/
│   ├── adr/                     ← 架构决策记录（按需创建）
│   └── agents/
│       ├── issue-tracker.md     ← Issue 跟踪器配置
│       └── domain.md            ← 领域文档布局规范
├── openspec/
│   ├── config.yaml              ← Pipeline 配置
│   ├── specs/                   ← 共享规约
│   └── changes/
│       ├── archive/             ← 已归档变更
│       └── {name}/              ← 活动变更
│           └── specs/           ← 变更专属规约
├── skills/
│   └── engineering/README.md    ← 技能参考文档
└── .superpowers/                ← 进度追踪
```

---

## 快速开始（一句话版）

```bash
# 安装
git clone https://gitee.com/October123123/openspec-workflow.git
cd openspec-workflow
# 技能与专家 Agent 均已内置（.opencode/skills/ + .opencode/agents/），无需额外安装

# 跑一次完整变更
/grill-with-docs "我想要..."          # @product-manager
opsx-propose "my-change"             # @engineering-software-architect
opsx-apply "my-change"               # @engineering-frontend-developer / @engineering-backend-architect
/code-review                         # @engineering-code-reviewer（只审不修）
opsx-archive "my-change"             # @engineering-technical-writer

# 定期维护
/improve-codebase-architecture
```

---

## Agent 路由速查

| 你的场景 | 走哪条路 |
|----------|---------|
| 新想法/需求来了 | Phase 0 → `@product-manager` grilling 对齐 |
| 需求已对齐 | Phase 1 → `@engineering-software-architect` opsx-propose |
| 规约/契约已写好 | Phase 2 → `@project-manager-senior` 质检 |
| 质检通过 | Phase 3 → `@engineering-frontend-developer` / `@engineering-backend-architect` opsx-apply（TDD 强制） |
| 代码已提交 | Phase 4 → `@engineering-code-reviewer` code-review |
| 审查通过 | Phase 5 → `@engineering-technical-writer` opsx-archive |
| 出 bug 了 | `@testing-reality-checker` 诊断 → Phase 3 修复 |
| 代码库感觉越来越乱 | improve-codebase-architecture |
| 规约需要同步远端 | opsx-sync |

---

## License

MIT
