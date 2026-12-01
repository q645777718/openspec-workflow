# A01–A12 逐行验收矩阵（按用户授权派生表）

**授权**: `evidence/a01-a12-authorization.md`（用户授权 `docs/ext/cline-runtime.md` §8 为准）
**重要**: 派生表不是原文；本矩阵不声称拥有 A01–A12 原文。

| ID | 授权表结论 | 本轮核对 | 本机证据 / 缺口 | 最终判定 |
|---|---|---|---|---|
| A01 审计与复用 | PASS | `flow_gate`/`task_graph`/`risk_profile`/`verify` 代码与测试存在；无第二状态源 | `tests.test_workflow_runtime`、`tests.test_flow_integration`；`docs/ext/cline-runtime.md` | PASS（授权表） |
| A02 SDK/协议/锁文件 | PASS | `runtime/cline` 协议/worker 测试 25/25；锁文件存在 | `runtime/cline/package-lock.json`；`evidence/cline-runtime-tests.txt` | PASS（授权表 + 本机 Node） |
| A03 六阶段控制器 | NE | 控制器测试存在，但人类 G0/G2 审批与 G3–G5 独立门禁未在本轮完整执行 | `tests.test_workflow_runtime.ControllerTests`；workpad G2/G3 drift | **NE**（授权表） |
| A04 DAG/并行 | PASS | DAG/租约/worktree 测试存在；历史 A/B 证据在归档 | `tests.test_workflow_runtime`、`tests.test_fault_injection`；归档 `ab-summary.json` | PASS（授权表；历史 A/B 未复跑） |
| A05 上下文/CodeGraph | PASS | 本机 1.6.4、pin match、20 hits；Phase 2/4 + 0/1/3/5 直接装配 | `evidence/acceptance-2026-12-01/fh10-summary.md` | PASS（本机实测） |
| A06 权限/强隔离 | PASS(Docker) / NE(sandbox-exec) | Docker 未安装；macOS sandbox 已修复并 4/4 OK（本机） | `tests.test_intent_sandbox` 4/4；`docker` 缺失 | PASS(sandbox) / NE(Docker) |
| A07 恢复/幂等 | PASS(进程内) | 进程内故障测试 7/7；OS SIGKILL 1/1；多进程并发见 FH12 | `tests.test_fault_injection`；`evidence/fh12-*.txt` | PASS（进程内 + SIGKILL） |
| A08 成本/模型 | PASS | 成本/账本/预算拒绝测试存在 | `tests.test_workflow_runtime`、`tests.test_final_hardening` | PASS（授权表 + 测试） |
| A09 审计/评审 | NE | 哈希链/证据索引可复算；独立评审会话状态需单独确认 | `tests.test_unified_decision`、`verify.py` | **NE**（授权表） |
| A10 兼容/安装 | PASS | `targetctl` 测试存在；安装路径/锁文件 | `tests.test_targetctl`（如存在）、`scripts/targetctl.py` | PASS（授权表） |
| A11 真实业务 E2E | PARTIAL | Python/Java 历史 E2E；IoT 无环境 | 归档 `java-summary.json`；IoT 缺失 | **PARTIAL / NE** |
| A12 独立验收/发布 | NE | 需全新独立会话复跑冻结 commit；本轮不得 push | — | **NE** |

## 结论

- A01–A12 整列**不得判 PASS**：A03/A09/A12 为 NE，A11 为 PARTIAL。
- 授权表允许逐行判定；本矩阵没有把 NE 行升级为 PASS。
- A06 的 Docker 分支本机不可复跑，不能声称本轮 Docker 实测 PASS。
