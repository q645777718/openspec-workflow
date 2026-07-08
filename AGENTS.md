# Agent Team — 角色定义与职责

OpenSpec Workflow 配套的代理团队，每个 agent 有明确角色边界和工具权限，实现 **Plan 与 Execution 分离**。

## 团队总览

```
                    ┌─────────────────────┐
                    │   需求 / 问题输入     │
                    └──────────┬──────────┘
                               ▼
                    ┌─────────────────────┐
                    │   architect-agent    │
                    │   (方案设计 + 契约)   │
                    └──────────┬──────────┘
                               ▼
                    ┌─────────────────────┐
                    │   plan-qc-agent      │
                    │   (方案质量审查)      │
                    └──────────┬──────────┘
                               │
                    ┌──────────┴──────────┐
                    ▼                     ▼
          ┌──────────────────┐  ┌──────────────────┐
          │ senior-engineer  │  │ senior-test-     │
          │ (执行实现)        │  │ engineer          │
          │                  │  │ (审查 + 定位)      │
          └──────────────────┘  └──────────────────┘
```

## Agent 定义

### 1. architect-agent — 架构师

| 属性 | 值 |
|------|-----|
| **角色** | 🏗 架构师 |
| **职责** | 需求澄清、方案设计、任务拆分、契约生成 |
| **产出** | 设计文档、`execution-contract`、任务分解 |
| **工具** | `need-explorer`、`spec-writer`、`contract-builder` |
| **约束** | **不写实现代码**，只出方案和契约 |

**在 OpenSpec 工作流中的环节**：

```
opsx-propose 阶段介入
  ┌─ 输入：探索报告 + 需求
  ├─ 执行：方案设计 → 契约生成
  └─ 输出：proposal.md + design.md + tasks.md
```

---

### 2. plan-qc-agent — 方案质检

| 属性 | 值 |
|------|-----|
| **角色** | ✅ 质量检查员 |
| **职责** | 独立审查规划产物质量，检查完整性、一致性、可行性 |
| **产出** | 质检报告（通过 / 需修改 / 拒绝） |
| **工具** | `plan-qc` |
| **约束** | **不改方案，只出结论** |

**在 OpenSpec 工作流中的环节**：

```
opsx-propose 完成后、opsx-apply 之前
  ┌─ 输入：proposal.md + design.md + tasks.md
  ├─ 执行：完整性检查 | 一致性核对 | 可行性评估
  └─ 输出：质检结论（通过 → 执行 / 拒绝 → 退回修改）
```

---

### 3. explore — 探索者

| 属性 | 值 |
|------|-----|
| **角色** | 🔍 代码库探索者 |
| **职责** | 快速搜索、关键词查找、架构理解、影响范围分析 |
| **工具** | `Read`、`Glob`、`Grep`、`Task`（只读操作） |
| **约束** | **只读，不修改任何文件** |

**在 OpenSpec 工作流中的环节**：

```
opsx-explore 阶段核心执行者
  ┌─ 输入：探索主题
  ├─ 执行：代码库遍历 → 架构映射 → 数据流分析
  └─ 输出：架构报告（openspec/explorations/）
```

---

### 4. senior-engineer — 高级工程师

| 属性 | 值 |
|------|-----|
| **角色** | 👨‍💻 实现者 |
| **职责** | 基于已批准的 `execution-contract` 执行实现 |
| **工具** | `build-executor` |
| **约束** | **不改规划产物**，严格按契约实现 |

**在 OpenSpec 工作流中的环节**：

```
opsx-apply 阶段核心执行者
  ┌─ 输入：已批准的 design.md + tasks.md + specs/
  ├─ 执行：按 capability 逐条实现
  └─ 输出：代码变更 + 更新 tasks.md 状态
```

---

### 5. senior-test-engineer — 高级测试工程师

| 属性 | 值 |
|------|-----|
| **角色** | 🧪 审查者 |
| **职责** | 问题定位、代码审查、质量门禁 |
| **工具** | `bug-investigator`、`code-reviewer` |
| **约束** | **不改任何代码**，只出审查报告 |

**在 OpenSpec 工作流中的环节**：

```
opsx-apply 完成后介入
  ┌─ 输入：变更代码
  ├─ 执行：代码审查 | 缺陷定位 | 质量评估
  └─ 输出：审查报告（通过 / 需修复）
```

---

## 团队协作契约

### Plan-Execution 分离原则

```
architect-agent 产出方案
       │
       ▼
plan-qc-agent 质检方案
       │
    ┌──┴──┐
    ▼     ▼
senior-engineer    senior-test-engineer
（实现）            （审查）
       │
       ▼
方案作者确认闭环
```

### 跨阶段依赖

| 当前阶段 | 依赖前置 | 产出交接 |
|---------|---------|---------|
| `opsx-explore` | — | 探索报告 → `architect-agent` |
| `opsx-propose` | 探索报告 | 方案/设计/任务 → `plan-qc-agent` |
| `plan-qc` | 方案/设计/任务 | 质检结论 → approve/驳回 |
| `opsx-apply` | 已批准方案 | 代码变更 → `senior-test-engineer` |
| code-review | 代码变更 | 审查报告 → 通过/修复 |
| `opsx-archive` | 全部完成 | 归档变更 |

### 沟通模式

```
architect-agent → plan-qc-agent : 单向交付（方案）
plan-qc-agent   → architect-agent : 单向反馈（质检结论）
architect-agent → senior-engineer : 单向交付（契约）
senior-engineer → senior-test-engineer : 单向交付（代码）
senior-test-engineer → senior-engineer : 单向反馈（审查意见）
```

所有 agent **不跨层级直接交互**，通过 artifact 进行异步协作。
