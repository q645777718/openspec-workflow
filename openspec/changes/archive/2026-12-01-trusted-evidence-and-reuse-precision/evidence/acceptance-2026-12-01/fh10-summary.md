# FH10 CodeGraph 逐相证据（2026-12-01 验收）

**CodeGraph**: 1.6.4（pin match）
**生命周期 fingerprint**: `806836467d1fc91db21d7ddf6478f52cff1297af8d1d00919d8571d5d9e2b5f6`
**生命周期状态**: OK（`.flow/codegraph-lifecycle.json`，HEAD=1e3fb0e）
**查询**: `codegraph query 'project architecture review' --json -p <repo>`

## 1. flow_gate 实际运行

| Phase | flow_gate 结果 | 退出码 | 日志 | 说明 |
|------|----------------|--------|------|------|
| 0 | PASS | 0 | `fh10-flow-gate-phase-0.txt` | 决策门禁初始化后通过；不含 CodeGraph 上下文注入 |
| 1 | FAIL | 1 | `fh10-flow-gate-phase-1.txt` | 缺 `evidence/reuse-analysis.json`；无 confirmed requirement baseline |
| 3 | FAIL | 1 | `fh10-flow-gate-phase-3.txt` | 同上 |
| 5 | FAIL | 1 | `fh10-flow-gate-phase-5.txt` | 同上 |

> 失败项与 CodeGraph 无关；是缺失复用分析与真实需求基线。`flow_gate.py::_phase_project_context` 仅对 Phase 2/4 装配项目知识（代码事实），Phase 0/1/3/5 不产出 `project-context-phase-N.json`。

## 2. CodeGraph 直接装配（补充证据，不冒充 flow_gate）

用 `wf.context_governance.assemble` 对 Phase 0/1/3/5 的角色执行同一查询，原始输出见 `fh10-direct-phases.json`。

| Phase | owner | codegraph status | version | pin | hits | output_sha256 |
|------|-------|------------------|---------|-----|------|---------------|
| 0 | product-manager | OK | 1.6.4 | true | 20 | `f27619f999a053def0350667263668a3af483fc7c72f2a954734cd01736ae2f0` |
| 1 | engineering-software-architect | OK | 1.6.4 | true | 20 | 同上 |
| 3 | engineering-backend-architect | OK | 1.6.4 | true | 20 | 同上 |
| 5 | engineering-technical-writer | OK | 1.6.4 | true | 20 | 同上 |

已有 Phase 2/4（`.flow/project-context-phase-{2,4}.json`）：status=OK、hits=20、version=1.6.4、pin=true、output_sha256=`94e82a8b5912305b83c034ac9a2e8bb85948600dc2a657f222928274de7b305a`。

## 3. 判定

- **CodeGraph 集成本身**：PASS（0/1/2/3/4/5 查询均 OK、20 hits、pin match）。
- **“逐相 flow_gate 产出 codegraph 证据”**：Phase 2/4 PASS；Phase 0/1/3/5 **NOT_EVALUATED / 未实现**（flow_gate 不装配这些阶段），且 1/3/5 还缺 reuse-analysis 与真实 requirement baseline。
- 不把“直接装配成功”记作“flow_gate 逐相通过”。
