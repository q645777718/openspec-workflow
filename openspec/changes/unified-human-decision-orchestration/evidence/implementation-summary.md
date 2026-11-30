# Implementation Summary

## 交付

| 组件 | 位置 | 说明 |
|------|------|------|
| 决策模型/策略/状态/存储 | `scripts/wf/decision/{model,policy,state,store}.py` | L1–L3、状态机、签名+哈希链 |
| Broker/SPI/Registry/Probe | `scripts/wf/decision/{broker,spi,probe}.py` + `adapters/` | 请求生命周期、宿主适配 |
| 门禁/恢复/交接 | `scripts/wf/decision/{gate,resume,handoff}.py` | fail-closed、宿主切换、结构化交接 |
| CLI | `scripts/decision_ctl.py` | init/probe/request/respond/status/verify/resume-check |
| 控制器接线 | `scripts/workflow_ctl.py` | 任务/阶段/恢复检查与 decision 透传 |
| 专家入口接线 | `scripts/workflow_run.py` | 模型调用前检查；DECISION_REQUIRED 持久化 |
| 阶段门禁接线 | `scripts/flow_gate.py` | phase/dispatch/task-done/done |
| 运行时 | `runtime/cline/{protocol,worker}.mjs` | request_decision 工具 + DECISION_REQUIRED |
| 校验器 | `scripts/verify.py` | 新增 decision 子命令 |
| 矩阵 | `templates/decision-matrix.json` | 20 类，六阶段要求 |

## 测试

- 单元/负向：`tests/test_unified_decision.py`（41）
- 主流程接线：`tests/test_decision_wiring.py`（5）
- 运行时：`runtime/cline/protocol.test.mjs` + `worker.test.mjs`（25）
- 全量：`python3 -m unittest discover -s tests -p 'test_*.py'`（340，OK，skipped=5）

## 已知限制

- 同机 Agent 可读密钥；密码学防伪需 OS 权限分离/宿主签名。
- 其他宿主真实 UI 未验证（NOT_EVALUATED）。
- 运行时副本未同步（未授权）。
