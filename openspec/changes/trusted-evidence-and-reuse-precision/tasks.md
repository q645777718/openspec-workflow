# Tasks: trusted-evidence-and-reuse-precision

**Change**: `trusted-evidence-and-reuse-precision`
**执行模式**: 串行（WIP=1）；每票完成即写台账并跑定向测试。

| T-id | 任务 | 绑定 REQ | 产物 | 状态 |
|---|---|---|---|---|
| T01 | 可信查询证据存储与 NEW 校验 | REQ-T1 | `scripts/wf/code_assets.py`；测试 | done |
| T02 | 仓库级签名 legacy 登记与能力解析 | REQ-T2 | `scripts/wf/capabilities.py`、`scripts/legacy_ctl.py`、`openspec/legacy-registry.json`；测试 | done |
| T03 | 可解释引用证据（声明/调用/注入/继承/组合） | REQ-T3 | `scripts/wf/code_assets.py`；测试 | done |
| T04 | 真实入口接线与回归 | REQ-T4 | `flow_gate.py`、`verify.py`、`workflow_ctl.py`；定向 + 全量 | done |
| T05 | 证据与缺陷关闭矩阵 | REQ-T1..T4 | `evidence/`、`defect-closure-report.md` | done |
| T06 | 独立质检与代码审查 | REQ-T1..T4 | `qc-report.md`、`review-report.md` | done |
| T07 | 补充验收：错误分类、FH09–FH12、A01–A12、OS kill 恢复 | REQ-T4 | `evidence/supplementary-matrix.md`；`scripts/workflow_ctl.py` | done |

## 依赖

T01 → T02 → T03 → T04 → T05 → T06（串行；无并行派发声明）。
