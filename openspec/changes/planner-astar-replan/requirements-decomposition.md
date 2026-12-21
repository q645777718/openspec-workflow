# 需求拆解文档: planner-astar-replan

**需求源模式**: B（会话归档：本 change `issue.md` 的「需求来源」节，引用用户原话）
**知识库索引**: `CONTEXT.md` + `openspec/specs/` + `docs/adr/` + 本 change 的 `design.md` / `specs/planner/spec.md`

> Phase 0 出口强制产物。缺本文件（或等价成文拆解）不得进入 Phase 1。

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 |
|----|--------|------|--------|
| BP1 | 计划随仓库形状而变 | 同一需求落到 Python / Maven / Node 仓，规划出的构建动作不同 | P0 |
| BP2 | 加动作不改流程定义 | 目标仓用注册表条目扩展规划空间，osw 代码零改动 | P0 |
| BP3 | 每步重规划 | 执行一步后剩余路径变短且不含已完成动作；红回流时重跑检查回到路径 | P0 |
| BP4 | 规划器只读 | 不改状态机、不写文件；门禁仍是唯一执法者 | P0 |
| BP5 | 失败可诊断 | 未初始化 / 注册表非法 / 预算耗尽 / 目标不可达四类各有明确退出码与单行原因 | P1 |

## 2. 跨能力业务交互（强制）

| ID | WHEN（源事件/条件） | THEN（目标响应） | 失败策略 |
|----|--------------------|------------------|----------|
| IX1 | 目标仓存在 `pom.xml` 或 `build.gradle[.kts]` | 构建动作选型为 Maven 测试，并提示多模块用 `-pl` 限定 | 形状检测优先于默认值 |
| IX2 | `package.json` 无 `test` 脚本 | 不判为 Node 仓（避免 `npm test` 必错命令） | 只认真有 test 脚本 |
| IX3 | 目标仓 `.osw/actions.json` 有条目缺 `cmd` | 拒绝加载并指明字段名 | 违规不静默丢弃 |
| IX4 | 检查结果转红 | 重规划把「重跑检查」排在「最终验收」之前 | 事实驱动，非固定重试 |
| IX5 | 目标事实任何动作都产生不了 | 退出码 2，stderr 列出缺失事实，不给假路径 | 不可达 ≠ 已达成 |

无跨能力联动：不勾选（本 change 涉及状态机、命令面、目标仓三层交互）。

## 3. 接口清单

| 接口 | 生产者 | 消费者 | 备注 |
|------|--------|--------|------|
| `osw plan` CLI | `scripts/osw_plan.py` | 人类 / agent | 透传子命令，`--help` 不被父解析器吃掉 |
| `--json` 结构 | 同上 | 自动化调用方 | 字段与退出码见 `execution-contract.md` |
| `.osw/actions.json` | 目标仓 | 规划器 | schema 校验，违规拒绝并指明字段 |

## 4. 业务约束

- 规划器 MUST NOT 写任何文件（含 `state.json`）。
- 既有子命令行为与退出码 MUST NOT 改变。
- 动作 MUST 按阶段自然序排列（顺序即 A\* tie-break，决定建议是否可执行）。
- 规划空间 MUST 有界（`MAX_EXPANSIONS`），超限显式报错。

## 5. 风险点

| 风险 | 影响 | 缓解 |
|------|------|------|
| 规划器成为第二权威 | 门禁被绕过 | 只读；状态机仍唯一执法；`readonly_and_deterministic` 用例锁死 |
| 形状误判 | 给出必错命令（如本仓 `npm test`） | Node 只认 test 脚本；unknown 回退 osw 自身检查 |
| 动作序错 | 先建议「写 review.md」等不可执行步骤 | 按阶段交错排列 + `fresh_scaffold_has_path` 回归 |
| 预算耗尽被当成不可达 | 误报不可达 | `budget_exceeded_is_explicit` 用例 |

## 6. Non-Goals（可选）

- 类型化领域对象系统、LLM 意图路由、运行时 agent 构建。
- 改写 `osw next` 为规划器输出。
- 自动执行规划出的路径。

## 7. 业务落地映射（强制 · 与构成深度表正交）

> **业务落地主路径**：业务结果 → 方案机制 → 可证伪验收（VM/样本 ID）。

### 主路径 N/A（可选）

- [ ] 本 change 适用业务落地主路径 N/A
- **理由**：不适用——本 change 引入新的可执行行为与退出码契约
- **触发条件**：—

### 映射表

| ID | 业务结果 | 方案机制（如何支撑） | VM/样本映射 |
|----|----------|----------------------|-------------|
| BP1 | 计划随架构选型而变 | `detect_shape` 按仓库实况选择唯一构建动作 | D3 / `test_maven_repo_gets_maven_action` |
| BP2 | 加动作不改流程定义 | 注册表合并 + schema 校验 | D4 / `test_custom_action_enters_plan` |
| BP3 | 每步重规划 | 每次调用从当前事实重算 A\* 路径 | D2 / `test_replans_after_step` |
| BP4 | 规划器只读 | 纯函数 + 无写入 + 状态机唯一执法 | D5 / `test_readonly_and_deterministic` |
| BP5 | 失败可诊断 | 四类退出码与单行原因 | D6 / `test_missing_state_json_is_clean_error` |

## 8. 追溯

需求 ↔ 规格 ↔ 验收：见 `requirement-trace.md`（若本 change 未单独成文，以 `plan.md` 的 DoD 表为准）。
