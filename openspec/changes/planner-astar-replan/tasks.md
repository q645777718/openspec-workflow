# 任务: planner-astar-replan

## T01 事实提取

- [x] `load_facts(change)`：`state:*` / `artifact:*` / `checks:green` / `review=pass` / `verdict=pass` / `dod:*`
- [x] DoD 行解析跳过表头与分隔行，空 DoD 不产生 `dod:declared`
- 验收：`pytest -q tests/test_osw_plan.py -k fresh_scaffold`

## T02 动作注册表

- [x] 按**阶段自然序**排列（顺序即 A\* tie-break，避免 S0 起步先建议「写 review.md」）
- [x] 人写产物只对 `OWNERS[phase] == "human"` 的阶段加入；tool 产物不给人工旁路
- [x] S6 只由 `ship` 产生，不另造 `advance:S6` 边
- [x] `.osw/actions.json` schema 校验：缺字段 / 重复 id / kind 非法 / pre-post 非字符串数组
- 验收：`pytest -q tests/test_osw_plan.py -k Custom`

## T03 A\* 本体

- [x] 代价全 1，启发式 = 缺失目标事实数（可采纳）
- [x] `None` = 不可达；`[]` = 目标已达成（两者不可混淆）
- [x] `MAX_EXPANSIONS` 预算耗尽抛 `PlanError`，不冒充不可达
- 验收：`pytest -q tests/test_osw_plan.py -k AstarUnit`

## T04 形状选型

- [x] Python（`pyproject.toml` / `requirements-dev.txt` / 带 .py 的 `tests/`）
- [x] Maven（`pom.xml` / `build.gradle[.kts]`），附多模块 `-pl` 提示
- [x] Node 只认**真有 test 脚本**的 `package.json`（本仓的 package.json 只有 verify 脚本）
- 验收：`pytest -q tests/test_osw_plan.py -k Shape`

## T05 只读与确定性

- [x] 不写任何文件（`state.json` 哈希不变、无新文件）
- [x] 同状态两次规划输出逐字一致
- 验收：`pytest -q tests/test_osw_plan.py -k ReadOnly`

## T06 接线与文档

- [x] `osw.py` 注册 `plan` 透传子命令（`add_help=False`）
- [ ] README 命令表补 `osw plan`
- 验收：`.venv/bin/python scripts/osw.py plan --help`

## T07 自证闭环

- [ ] 用 `osw plan` 给出下一步，逐步走 S2→S6
- [ ] `verify.py all` 全绿；`pytest -q tests/` 全绿
- 验收：见 `test-strategy.md`「自证闭环」

## 依赖图

```text
T01 → T02 → T03 → T05
        └→ T04 ──┘
T06 → T07
```
