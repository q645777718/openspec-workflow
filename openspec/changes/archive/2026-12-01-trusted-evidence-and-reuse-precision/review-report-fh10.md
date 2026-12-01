# Review Report: FH10 all-phase project context

**Change**: `trusted-evidence-and-reuse-precision`
**Fixed point**: working tree after FH10 fix (2026-12-01)
**审核范围**: `scripts/flow_gate.py` 的 `_PHASE_CONTEXT` / `_phase_context_owner` / `_write_phase_context` / `_phase_project_context` / `_phase_zero_context_ready` / `cmd_start` / `cmd_phase` / `cmd_done` / `cmd_archived`；`tests/test_phase_project_context.py`；`tests/test_flow_integration.py`；对照 `openspec/specs/workflow-final-hardening-and-acceptance/spec.md` R11/FHC-R11-1。
**结论**: `pass`
**返工模式**: `—`
**attempt**: `8`
**被审产物集**: `scripts/flow_gate.py`、`tests/test_phase_project_context.py`、`tests/test_flow_integration.py`、`evidence/acceptance-2026-12-01/fh10-all-phases-2026-12-01.txt`、`evidence/acceptance-2026-12-01/fh10-all-phases-2026-12-01.json`

## 三轴结论

- **Standards**: pass。`_phase_context_owner` 对畸形 task-graph 增加 `isinstance` 与宽异常回退；`_phase_zero_context_ready` 对非对象 JSON 增加守卫；新增 14 项测试覆盖成功/失败/NE/入口接线。
- **Spec**: pass。Phase 0 由 `cmd_start` 接线；Phase 1/2/3/4/5 由 `cmd_phase` 或 `cmd_done`/`cmd_archived` 接线；6 相均产出 `project-context-phase-N.json`，且 `codegraph.status=OK` / `hits>0` 才允许继续。Phase 1+ 先检查 Phase 0 记录为 `OK`，不会把 DEGRADED 当已消费。
- **Architecture & Risk**: pass。Phase 0 的 scaffold 兼容性与 Phase 1–5 的严格消费边界已分离；Phase 2/4 保持 owner/query 兼容；`done`/`archived` 不重复写同一 phase；畸形图和缺失上下文均 fail-closed/NE，不 traceback。

## 复核项

| 项 | 状态 | 依据 |
|----|------|------|
| S1 畸形 task-graph 崩溃 | 已关闭 | `_phase_context_owner` 类型守卫 + 回退；`test_malformed_task_graph_falls_back_owner` |
| A3/SP1 strict 由命令决定 | 已关闭 | `strict=None → phase != "0"`；Phase 0 非阻断，Phase 1–5 严格 |
| SP1 DEGRADED 不得当消费 | 已关闭 | `_phase_zero_context_ready` 在 `cmd_phase`/`cmd_done`/`cmd_archived` 生效；`test_cmd_phase_blocks_phase_one_without_phase_zero_ok` |
| S2 入口接线测试 | 已关闭 | phase 1、done(phase 4)、archived(phase 5) 接线测试 |
| S3 OK/0 hits | 已关闭 | `test_ok_status_with_zero_hits_is_not_evaluated`（phase 2） |
| SP3 Phase 2/4 证据 | 已关闭 | `fh10-all-phases-2026-12-01.txt` 含 phase 2/4 真实 CLI 输出 |
| S5 archived `--repo` | 已关闭 | parser 已补 |

## 复跑

- `python3 -m unittest tests.test_phase_project_context` → `Ran 14 tests ... OK`
- `python3 -m unittest discover -s tests` → `Ran 577 tests ... OK (skipped=5)`
- `CI=1 python3 -m unittest discover -s tests` → `Ran 577 tests ... OK (skipped=5)`

## 未覆盖 / 剩余

- 本报告只覆盖上述 FH10 代码/测试范围；不表示整个仓库没有其它问题。
- R-3/R-4/R-5 为非阻断记录：矩阵 FH10 行需随本报告同步；`codebase_aware: false` 对当前强制 profile 无效，新变更默认要求 CodeGraph；Phase 3 owner 仍取 task-graph 首个 owner（混合 FE/BE 时可能不精确）。
- A1/A2 由归档阶段另行重算 G3/G5 并重绑 L3 release 决策；不在本报告范围内。
