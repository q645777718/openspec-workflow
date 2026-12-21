# 架构: planner-astar-replan

## 1. 组件与数据流

```text
[change 目录事实]  →  [load_facts]  →  facts: set[str]
                                            │
[detect_shape(repo)] ─┐                     │
[.osw/actions.json] ──┴→ [build_actions] →  actions: [{id, pre, post, cmd, kind}]
                                            │
                                            ▼
                                       [astar] → path: [action]
                                            │
                                            ▼
                              [CLI 渲染 / --json] → 人读路径 + 下一步
```

单向数据流，无回写：规划器只消费事实，不产生事实。执行仍由既有子命令负责。

## 2. Architecture Drivers / Quality Attribute Scenarios

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|---------------|
| QAS-1 可组合性 | 目标仓新增一条动作注册表条目 | 无需改 osw 代码即进入规划空间 | 自定义动作出现在路径中且前置先被满足 | 注册表合并 + schema 校验 | `pytest -q tests/test_osw_plan.py -k custom_action_enters_plan` |
| QAS-2 不可绕过 | 有人用规划器代替门禁 | 状态机仍拒跳步/缺产物 | 规划器零写入，state.json 哈希不变 | 只读规划器 + 状态机唯一执法 | `pytest -q tests/test_osw_plan.py -k readonly_and_deterministic` |
| QAS-3 确定性 | 同一状态连续两次规划 | 输出逐字一致 | stdout 完全相等 | 代价全 1 + 入堆序 tie-break | `pytest -q tests/test_osw_plan.py -k readonly_and_deterministic` |
| QAS-4 可诊断性 | 目标不可达 | 指明缺失事实而非空路径 | 退出码 2 且 stderr 含事实名 | 不可达与已达成分离 | `pytest -q tests/test_osw_plan.py -k unreachable_goal_reports_missing_fact` |
| QAS-5 有界性 | 动作图异常稠密 | 显式报错而非挂死 | 超 `MAX_EXPANSIONS` 抛 `PlanError` | 扩展计数 + 显式异常 | `pytest -q tests/test_osw_plan.py -k budget_exceeded_is_explicit` |

## 3. 候选方案与取舍

| 候选 | 裁决 | 理由 |
|------|------|------|
| A 只读规划器 + 既有状态机 | **采纳** | 可逆性高；门禁不可绕过；无并发写；测试可纯函数化 |
| B 规划器直接驱动执行 | 否决 | 与 `osw run auto` 职责重叠，形成第二执行权威 |
| C 把 `osw next` 改写为规划器输出 | 否决 | `next` 是上下文裁剪而非路径规划；合并污染语义 |
| D embabel 式类型化领域对象 + LLM 路由 | 否决 | 超出轻量预算；7 阶段 × 常量动作无收益 |

改选触发：出现跨 change 全局约束，或 `run auto` 需共享路径缓存。

## 4. Seams

| Seam | 位置 | Interface 要点 | 删除测试 | 影响面证据 | 下游实现票 |
|------|------|----------------|----------|------------|-----------|
| S1 | 事实提取 | 输入 change 目录，输出 `set[str]`；只读 | 规划器无法判断阶段与产物 | §2 QAS-2 | T01 |
| S2 | 动作注册表 | 输入 facts + repo，输出动作列表；违规抛 `PlanError` | 规划空间退化为空 | §2 QAS-1 | T02 |
| S3 | A\* 本体 | 输入 facts/goal/actions，输出 `path` 或 `None` | 无路径可算 | §2 QAS-3/4/5 | T03 |
| S4 | 形状选型 | 输入 repo 路径，输出形状列表 | 计划与架构无关 | §2 QAS-1 | T04 |

## 5. Decision Records

| 决策 | 候选 | 裁决 | 理由 | ADR |
|------|------|------|------|-----|
| D1 规划器只读 | 只读 / 可写 | 只读 | 状态机唯一执法，Maker ≠ Checker | — |
| D2 动作序即 tie-break | 按 id 排序 / 按阶段交错 | 按阶段交错 | 否则 S0 起步先建议「写 review.md」 | — |
| D3 预算耗尽显式抛出 | 返回 None / 抛 PlanError | 抛 PlanError | 不可达与超预算语义不同 | — |
