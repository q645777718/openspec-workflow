# 测试执行证据（workflow-final-hardening-and-acceptance）

**源码版本**: 工作区（基于 `66d909fe41bb` + 本 change 改动）
**Python**: 3.13.13 / **Node**: v24.16.0

## 汇总

| 项 | 值 |
|----|----|
| 命令 | `python3 -m unittest discover -s tests -p 'test_*.py'` |
| 时间 | 2026-11-30 21:50 +0800 |
| 总测试数 | 460 |
| 通过 | 454 |
| 失败 | 1 |
| 跳过 | 5 |
| 退出码 | 1 |
| 耗时 | 约 54 s |

## 明细

| 测试 / 项 | 结果 | 证据 | 类型 |
|---|---|---|---|
| tests.test_final_hardening | pass | `python3 -m unittest tests.test_final_hardening` → 34 tests OK | test |
| tests.test_codebase_aware_gate | pass | 7 tests OK | test |
| tests.test_requirement_gate | pass | OK | test |
| tests.test_context_governance | pass | 17 组相关测试 OK | test |
| tests.test_fault_injection | pass | 6 tests OK | test |
| tests.test_workflow_runtime | pass | OK | test |
| tests.test_unified_decision | pass | OK | test |
| tests.test_intent_sandbox.SandboxExecTest | fail | `NOT VERIFIED`（本机 sandbox 读探测被拦截） | test |

## 失败项说明

- `tests.test_intent_sandbox.SandboxExecTest.test_probe_blocks_absolute_and_relative_label_reads`：本机 OS sandbox 读探测返回 `NOT VERIFIED`。
- 基线对照：在 `66d909fe41bb` 的独立 worktree 上运行同一模块 → 同样 `FAILED (failures=1)`，确认**非本 change 引入**。
- 结论：该子项 **NOT_EVALUATED（环境）**，不记为通过；触发条件 = 在可用 sandbox-exec 的机器复跑。

## 定向修复样本

| 模块 | 命令 | 结果 |
|------|------|------|
| FH01/02/04/05/06/08 正反样本 | `python3 -m unittest tests.test_final_hardening` | 34 tests OK |
| 默认能力/门禁 | `python3 -m unittest tests.test_final_hardening.CapabilityPolicyTests tests.test_codebase_aware_gate tests.test_requirement_gate` | OK |
| 强制隔离 | `python3 -m unittest tests.test_final_hardening.ContextIsolationTests tests.test_context_governance` | OK |
| 故障恢复 | `python3 -m unittest tests.test_fault_injection` | OK |
| Cline runtime / 决策 | `python3 -m unittest tests.test_workflow_runtime tests.test_unified_decision tests.test_cline_runtime` | OK |

## 定向执行结果

命令：`python3 -m unittest tests.test_final_hardening`（Ran 34 tests）

exit: 0
- 样本类型：positive（G-）与 negative（B-）成对，见 acceptance-samples.md 双向样本表

## 修复前反向证据

`evidence/defect-reproduction.json` 记录 7 个缺陷修复前的真实输出（空目录 verified=true、预算 1 实际 2 仍 True、注释/字符串算复用、executed=true 通过、缺配置即关闭、显式覆盖隔离）。
