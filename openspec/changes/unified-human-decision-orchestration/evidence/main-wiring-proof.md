# 主流程接线证明

| 接线点 | 代码位置 | 测试 | 结果 |
|--------|----------|------|------|
| 专家入口模型调用前 | `workflow_run.execute` 在 `call_worker` 前调用 `DecisionGate.require_clear` | `test_pending_decision_stops_before_worker` | PASS（worker 未调用） |
| 专家请求决策 | worker `DECISION_REQUIRED` → Broker 持久化 → 阻塞 | `test_worker_decision_request_persists_and_blocks` | PASS（无候选，记录 PRESENTED） |
| 批准后恢复 | 门禁重校验 + prompt 注入已批准决策 | `test_approved_decision_resumes_worker_and_is_in_prompt` | PASS |
| 控制器任务派发 | `workflow_ctl.run_task` / `run_parallel_batch` | 全量 controller 测试 | PASS |
| 控制器恢复 | `workflow_ctl.cmd_resume` 先报告阻塞并重呈现 | `test_resume_reports_blocked_for_pending_decisions` | PASS（退出码 2） |
| 阶段门禁 | `flow_gate.cmd_dispatch/phase/task_done/done` | `test_flow_gate_dispatch_blocks_and_then_passes` | PASS（先 FAIL 后 PASS） |
| 运行时协议 | `protocol.mjs` STATUS.DECISION_REQUIRED + `worker.mjs` request_decision | `worker.test.mjs` | PASS（25 tests） |
| 校验器可达 | `verify.py decision` + WORKFLOW 命令表 | `python3 scripts/verify.py commands` | PASS（43/43） |

## 命令与实际输出

```text
$ python3 -m unittest tests.test_decision_wiring -v
Ran 5 tests ... OK

$ python3 -m unittest tests.test_unified_decision -v
Ran 41 tests ... OK

$ cd runtime/cline && node --test protocol.test.mjs worker.test.mjs
ℹ tests 25
ℹ pass 25
```
