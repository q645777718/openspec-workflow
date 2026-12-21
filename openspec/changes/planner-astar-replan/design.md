# Design: osw plan —— 目标驱动规划器（A* + 每步重规划）

## 1. 从 embabel-agent 借什么（以及刻意不借什么）

embabel-agent 的差异化内核是：**动作 = 类型化前置/后置条件**，规划器在动作图上
做 A* 搜索，每完成一个动作就重规划（OODA）——加动作/领域类型即扩展系统，
不改流程定义。FSM 框架（包括 osw 现在的静态阶段表）则把能力写死在图里。

**借**：事实（facts）→ 动作（pre/post 条件）→ A* → 每步重规划 这四件套。
**不借**：类型化领域对象系统、LLM 意图路由、Open/Scripted 双模式、运行时 agent 构建。
理由：轻量级；osw 的价值在门禁与证据，不在运行时 agent 编排。

## 2. 核心映射

| embabel 概念 | osw 落地 |
|---|---|
| Domain fact | `state:S3` / `artifact:review.md` / `checks:green` / `review=pass` / `verdict=pass` / `dod:D1` |
| Action | id + `pre`（事实集合）+ `post`（新增事实）+ `cmd`（执行提示）+ `kind`（tool/human）|
| Goal | 默认 `{state:S6}`；`--goal` 可附加（如 `evidence:kafka`） |
| Planner | `scripts/osw_plan.py` 的 A*（代价全 1，启发式 = 缺失目标事实数，可采纳） |
| Replan | 每次调用 `osw plan` 都从**当前事实**重算——执行一步后事实变化，路径自然重排 |

## 3. 三个"真实创新"落点

1. **架构选型**：`detect_shape(repo)` 按仓库实况（pom.xml / package.json / tests+pyproject）
   决定**哪些动作进入注册表**——Maven 仓得到 `maven-verify`（`mvn -q test`），
   Python 仓得到 `pytest-green`（`osw check --out`），Node 仓得到 `node-test`。
   计划随架构选型而变，同一张静态表成为历史。
2. **业务需求接入**：目标仓 `.osw/actions.json` 声明自定义动作（同 schema），
   规划器合并加载——业务方加一条注册表条目即扩展规划空间，osw 代码零改动。
3. **测试**：规划器本身是纯函数（facts → path），单测覆盖最优性、重规划、
   自定义动作合并、不可达目标、只读性；N1（必失败测试）下重规划会把
   `run-checks` 换成"修复后再来"——红回流即重规划的输入。

## 4. 与状态机的关系（关键边界）

状态机 `S0..S6` **保持为唯一执法者**：门禁、不可跳步、ship 判定全部不动。
规划器是**只读的大脑**：输出建议路径与"下一步"，不执行、不写文件、不改状态。
这保证规划器错了最多是建议差，门禁不会被绕过——Maker ≠ Checker 的 Planner 版。

## 5. 动作注册表 schema

```json
{ "actions": [ { "id": "kafka-integration", "kind": "tool",
                 "pre": ["checks:green"], "post": ["evidence:kafka"],
                 "cmd": "bash scripts/kafka-local.sh --verify" } ] }
```

校验规则：`id` 非空且唯一、`pre`/`post` 为字符串数组、`cmd` 非空、`kind ∈ {tool,human}`；
违规条目**拒绝加载并指明字段**（N1），不静默丢弃。

## 6. 非目标

- 不实现 embabel 的类型化领域对象 / LLM 意图路由 / 运行时 agent 构建。
- 不把 `osw next` 改写为规划器输出（避免双权威）；后续如验证有价值再合并。
- 不自动执行路径动作（`osw run auto` 已有执行循环；plan 只给建议）。

## 7. 候选方案与取舍

| 候选 | 裁决 | 决策因素 | 可逆性 | 否决理由 | 改选触发 |
|------|------|----------|--------|----------|----------|
| A 只读规划器 + 既有状态机 | **采纳** | 门禁不可绕过、无并发写、可纯函数化 | 高：删一个文件 + 回退 3 处接线即完全回滚 | — | 出现跨 change 全局约束时重评 |
| B 规划器直接驱动执行 | 否决 | 与 run auto 职责重叠 | 中 | 形成第二执行权威，违 Maker ≠ Checker | run auto 需共享路径缓存时评估受控子集 |
| C 把 next 改写为规划器输出 | 否决 | next 是上下文裁剪，非路径规划 | 低 | 语义互相污染，旧调用方行为变化 | 全局约束需求出现时重评 |
| D 类型化领域对象 + LLM 路由 | 否决 | 超出轻量预算 | 低 | 7 阶段 × 常量动作无收益 | 规划空间显著增大时重评 |

### 候选 A：只读规划器 + 既有状态机（**采纳**）

- 规划器读事实、算路径、打印建议；执行仍由各子命令负责。
- 决策因素：**可逆性高**（删一个文件 + 回退 3 处接线即完全回滚）、门禁不可绕过、
  无并发写、测试可纯函数化。

### 候选 B：规划器直接驱动执行（agent 循环内联）

- 规划后自动执行动作，直到目标达成。
- **否决理由**：与 `osw run auto` 职责重叠，会形成第二个执行权威；规划器一旦有 bug
  就直接改仓库，违背 Maker ≠ Checker。此外自动执行让「每步重规划」难以被人工审阅。

### 候选 C：把 `osw next` 改写为规划器输出

- 用 A\* 路径替换静态阶段上下文供给。
- **否决理由**：`osw next` 的契约是「agent 只看当前阶段的上下文」，是**上下文裁剪**而非
  路径规划；合并会让两者语义互相污染，且旧调用方行为变化。留作后续独立 change 评估。

### 候选 D：引入 embabel 式类型化领域对象 + LLM 意图路由

- **否决理由**：超出「轻量级」预算；osw 的价值在门禁与证据，不在运行时 agent 编排。
  类型系统对 7 阶段 × 常量动作的规划空间无收益。

### 改选触发

- 若出现「规划路径需要携带跨 change 的全局约束」（如多 change 争用同一门禁），
  候选 A 的事实模型不足，需重新评估候选 C。
- 若 `osw run auto` 需要与规划器共享路径缓存，再评估候选 B 的受控子集。

## 8. 机制如何支撑业务落地

| 业务结果 | 方案机制 | 可证伪验收 |
|----------|----------|------------|
| 计划随架构选型而变 | 形状检测决定唯一构建动作，未知形状回退工具自身检查 | 同 change 换 Maven 仓 → 构建动作变为 `mvn -q test` |
| 加动作不改流程定义 | 注册表合并 + 字段级 schema 校验 | 新增 `.osw/actions.json` 条目即进路径；缺字段被拒 |
| 每步重规划 | 每次调用从当前事实重算 A\* | 执行一步后路径变短且不含已完成动作 |
| 规划器只读 | 纯函数 + 无写入 + 状态机唯一执法 | 状态哈希不变、无新文件、门禁不可绕 |
| 失败可诊断 | 四类退出码与单行原因 | 未初始化 exit 1；不可达 exit 2 并列缺失事实 |

## 9. 质量属性 / QAS

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|---------------|
| QAS-1 可组合性 | 目标仓新增一条动作注册表条目 | 无需改 osw 代码即进入规划空间 | 自定义动作出现在路径中且前置先被满足 | 注册表合并 + schema 校验 | `pytest -q tests/test_osw_plan.py -k custom_action_enters_plan` |
| QAS-2 不可绕过 | 有人试图用规划器代替门禁 | 状态机仍拒跳步/缺产物 | 规划器零写入；state.json 哈希不变 | 只读规划器 + 状态机唯一执法 | `pytest -q tests/test_osw_plan.py -k readonly_and_deterministic` |
| QAS-3 确定性 | 同一状态连续两次规划 | 输出逐字一致 | stdout 完全相等 | 代价全 1 + 入堆序 tie-break | `pytest -q tests/test_osw_plan.py -k readonly_and_deterministic` |
| QAS-4 可诊断性 | 目标不可达 | 指明缺失事实而非空路径 | 退出码 2 且 stderr 含事实名 | 不可达与已达成分离 | `pytest -q tests/test_osw_plan.py -k unreachable_goal_reports_missing_fact` |
| QAS-5 有界性 | 动作图异常稠密 | 显式报错而非挂死 | 超 `MAX_EXPANSIONS` 抛 `PlanError` | 扩展计数 + 显式异常 | `pytest -q tests/test_osw_plan.py -k budget_exceeded_is_explicit` |

频率：每次改动 `scripts/osw_plan.py` 或注册表 schema 时全量执行（L1–L5 合计 23 例，< 1s）。
