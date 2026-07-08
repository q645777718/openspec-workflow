# OpenSpec Workflow — 完整执行流程

定义从问题输入到变更归档的完整端到端流程，包含各 agent 的介入点和输出。

```
Phase 1        Phase 2        Phase 3        Phase 4        Phase 5
───────        ───────        ───────        ───────        ───────
Explore  ──►   Propose  ──►   Apply    ──►   Review   ──►   Archive
         │              │              │              │
         ▼              ▼              ▼              ▼
    openspec-     openspec-      openspec-      openspec-
    explore       propose        apply-change   archive-change
         │              │              │              │
         │              ▼              │              │
         │         plan-qc-agent       │              │
         │         (质量门禁)           │              │
         │              │              │              │
         ▼              ▼              ▼              ▼
    explore      architect-       senior-        senior-test-
    agent        agent            engineer       engineer
```

## Phase 1: 探索 (Explore)

**触发命令**: `opsx-explore <topic>`

**执行 agent**: `explore`

**步骤**:
1. 用户输入探索主题
2. `explore` agent 遍历代码库
3. 输出结构化探索报告

**产出**: `openspec/explorations/<topic>-<timestamp>.md`

**进入下一阶段条件**: 探索报告完成

---

## Phase 2: 提案 (Propose)

**触发命令**: `opsx-propose <change-name>`

**执行 agent**: `architect-agent`

**步骤**:
1. 读取探索报告（如有）
2. `architect-agent` 进行方案设计
3. 生成契约（proposal + design + tasks）
4. 调用 `plan-qc-agent` 进行质检

**产出**:
- `openspec/changes/<name>/proposal.md`
- `openspec/changes/<name>/design.md`
- `openspec/changes/<name>/tasks.md`
- 质检报告

**质量门禁**: `plan-qc-agent` 必须通过

---

## Phase 3: 执行 (Apply)

**触发命令**: `opsx-apply <change-name>`

**执行 agent**: `senior-engineer`

**前置条件**: 方案已批准（plan-qc 通过）

**步骤**:
1. 读取已批准的 proposal + design + tasks
2. 按 capability 逐条实现
3. 每完成一条，更新 tasks.md
4. 全部完成后执行 lint/typecheck 验证

**产出**:
- 代码变更
- 更新后的 tasks.md（全部标记完成）

---

## Phase 4: 审查 (Review)

**执行 agent**: `senior-test-engineer`

**步骤**:
1. 审查 senior-engineer 提交的代码变更
2. 运行测试套件
3. 输出审查报告

**产出**: 审查报告（通过 → 进入 Phase 5 / 需修复 → 退回 Phase 3）

---

## Phase 5: 归档 (Archive)

**触发命令**: `opsx-archive <change-name>`

**执行 agent**: 当前 agent + 子代理委派

**步骤**:
1. 确认所有任务完成
2. （可选）委派子代理执行 `openspec-sync-specs`
3. 将 change 移入 `openspec/changes/archive/`
4. 更新 `.superpowers/progress.md`

**产出**: `openspec/changes/archive/<change-name>/`（只读）

---

## 快速开始

```bash
# 1. 探索
opsx-explore "理解当前认证模块架构"

# 2. 提案
opsx-propose "add-oidc-support"

# 3. 执行（plan-qc 通过后）
opsx-apply "add-oidc-support"

# 4. 归档
opsx-archive "add-oidc-support"
```
