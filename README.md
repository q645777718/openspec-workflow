# OpenSpec Workflow

**Spec-Driven Development (SDD)** pipeline for opencode — a structured workflow for exploring, proposing, applying, syncing, and archiving codebase changes.

## Quick Start

```bash
# 1. 探索现有代码
opsx-explore "理解当前认证模块架构"

# 2. 创建变更提案
opsx-propose "add-oidc-support"

# 3. plan-qc 通过后执行变更
opsx-apply "add-oidc-support"

# 4. 归档完成
opsx-archive "add-oidc-support"
```

## Pipeline

```
opsx-explore  →  opsx-propose  →  opsx-apply  →  opsx-sync  →  opsx-archive
     │               │               │              │              │
     ▼               ▼               ▼              ▼              ▼
  Explore        Propose          Apply           Sync          Archive
  (understand)   (design)         (execute)       (merge)       (finalize)
```

## Commands

| Command | Skill | Purpose |
|---------|-------|---------|
| `opsx-explore <topic>` | openspec-explore | Explore codebase, map architecture & data flows |
| `opsx-propose <name>` | openspec-propose | Create change proposal with design & tasks |
| `opsx-apply <name>` | openspec-apply-change | Execute approved changes per spec |
| `opsx-sync <name>` | openspec-sync-specs | Sync delta specs to main specification files |
| `opsx-archive <name>` | openspec-archive-change | Archive completed change (with optional pre-sync) |

## Directory Layout

```
openspec-workflow/
├── .opencode/
│   ├── commands/          ← User-invocable commands (opsx-*.md)
│   └── skills/            ← Skill implementations
│       ├── openspec-explore/
│       ├── openspec-propose/
│       ├── openspec-apply-change/
│       ├── openspec-sync-specs/
│       └── openspec-archive-change/
├── openspec/
│   ├── config.yaml        ← Global OpenSpec configuration
│   ├── specs/             ← Main specification files
│   └── changes/           ← Active and archived changes
│       └── archive/       ← Completed, read-only changes
├── .superpowers/
│   ├── progress.md        ← Top-level progress ledger
│   └── sdd/               ← Subagent task briefs & progress
└── package.json
```

## Lifecycle of a Change

1. **Explore** — Run `opsx-explore <topic>` to understand existing code
2. **Propose** — Run `opsx-propose <change-name>` to create proposal + design + tasks
3. **Approve** — Review the proposal; if approved, update status
4. **Apply** — Run `opsx-apply <change-name>` to execute capability by capability
5. **Sync** — Run `opsx-sync <change-name>` to merge specs back to main
6. **Archive** — Run `opsx-archive <change-name>` to finalize

## Agent Team

| Agent | 角色 | 工作流阶段 | 关键约束 |
|-------|------|-----------|---------|
| `explore` | 🔍 探索者 | Phase 1 探索 | 只读，不改文件 |
| `architect-agent` | 🏗 架构师 | Phase 2 提案 | 不写实现代码 |
| `plan-qc-agent` | ✅ 质检员 | Phase 2→3 门禁 | 不改方案，只出结论 |
| `senior-engineer` | 👨‍💻 实现者 | Phase 3 执行 | 不改规划产物 |
| `senior-test-engineer` | 🧪 审查者 | Phase 4 审查 | 不改代码，只出报告 |

> 详细 Agent 定义见 [AGENTS.md](./AGENTS.md)
> 完整执行流程见 [WORKFLOW.md](./WORKFLOW.md)

## Prerequisites

- [opencode](https://opencode.ai) CLI
- Skills loaded from `.opencode/skills/`
