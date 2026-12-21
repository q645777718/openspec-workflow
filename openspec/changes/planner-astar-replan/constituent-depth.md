# 构成深度表: planner-astar-replan

> **权威**：本文件（design 仅摘要并链接）。
> **主笔**：`engineering-software-architect`；对抗者可攻漏层/错标 shallow（并入验收攻击清单）。
> **与 DEEPENING 正交**：模块接口加深不在本表 fatal；可选「架构加深」行仅作链接。
> **整表 N/A**：本 change 引入新的可执行行为（规划器 CLI 与退出码契约）⇒ **不适用整表 N/A**，按下表填。

## 整表 N/A（可选）

- [ ] 本 change 适用整表 N/A
- **理由**：不适用——新增可执行行为与退出码契约
- **触发条件**：—

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | deep | `osw plan` 的 CLI 参数、`--json` 结构与退出码是对外契约 | | `tests/test_osw_plan.py::test_json_output_has_next`、`::test_missing_state_json_is_clean_error`、`::test_unreachable_goal_reports_missing_fact` | D6 / REQ-7 |
| L2 | 领域/业务逻辑 | deep | 事实提取、动作注册表、A\* 是本 change 的核心逻辑 | | `tests/test_osw_plan.py::test_prefers_short_path`、`::test_requires_preconditions`、`::test_red_check_replans_to_rerun` | D1 / D2 / REQ-1·2·5 |
| L3 | 持久化 | N/A | 规划器只读，不落任何文件；状态持久化仍由 `osw_state` 负责 | | | |
| L4 | 身份/立场 | N/A | 不涉及鉴权、租户或主体身份 | | | |
| L5 | 可观测/运维 | shallow | 仅人读路径打印与 `❌` 单行错误，未定义指标/追踪契约；upgrade：若接入 CI 报表再补结构化事件 | upgrade：接入 CI 报表时补结构化事件与耗时指标 | | |
| L6 | 评价/样本 | deep | 形状选型与自定义动作是「计划随架构而变」的可测判据 | | `tests/test_osw_plan.py::test_maven_repo_gets_maven_action`、`::test_node_repo_requires_test_script`、`::test_custom_action_enters_plan` | D3 / D4 / REQ-3·4 |
| L7 | 架构加深（可选链接） | N/A | 正交：见 design 候选方案与取舍节 | | | |
