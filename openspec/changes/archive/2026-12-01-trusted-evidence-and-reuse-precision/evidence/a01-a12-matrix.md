# A01–A12 逐行验收矩阵（按用户授权派生表）

**授权**: `evidence/a01-a12-authorization.md`（用户授权 `docs/ext/cline-runtime.md` §8 为准）
**重要**: 派生表不是原文；本矩阵不声称拥有 A01–A12 原文。

| ID | 授权表结论 | 本轮核对 | 本机证据 / 缺口 | 最终判定 |
|---|---|---|---|---|
| A01 审计与复用 | PASS | `flow_gate`/`task_graph`/`risk_profile`/`verify` 代码与测试存在；无第二状态源 | `tests.test_workflow_runtime`、`tests.test_flow_integration`；`docs/ext/cline-runtime.md` | PASS（授权表） |
| A02 SDK/协议/锁文件 | PASS | `runtime/cline` 协议/worker 测试 25/25；锁文件存在 | `runtime/cline/package-lock.json`；`evidence/cline-runtime-tests.txt` | PASS（授权表 + 本机 Node） |
| A03 六阶段控制器 | PASS | 控制器驱动 `start + phase 0–5 + done + archived` 全部 exit 0；G0/G2/G3/G5 基准一致，G4 语义审查 N/A | `openspec/changes/a09-audit-closure-and-review-delegation/evidence/a03-six-phase-controller.txt` | **PASS（派生判据 / 控制器层；G0/G2 为既有门禁记录）** |
| A04 DAG/并行 | PASS | DAG/租约/worktree 测试存在；历史 A/B 证据在归档 | `tests.test_workflow_runtime`、`tests.test_fault_injection`；归档 `ab-summary.json` | PASS（授权表；历史 A/B 未复跑） |
| A05 上下文/CodeGraph | PASS | 本机 1.6.4、pin match、20 hits；Phase 2/4 + 0/1/3/5 直接装配 | `evidence/acceptance-2026-12-01/fh10-summary.md` | PASS（本机实测） |
| A06 权限/强隔离 | PASS(Docker) / NE(sandbox-exec) | Docker 未安装；macOS sandbox 已修复并 4/4 OK（本机） | `tests.test_intent_sandbox` 4/4；`docker` 缺失 | PASS(sandbox) / NE(Docker) |
| A07 恢复/幂等 | PASS(进程内) | 进程内故障测试 7/7；OS SIGKILL 1/1；多进程并发见 FH12 | `tests.test_fault_injection`；`evidence/fh12-*.txt` | PASS（进程内 + SIGKILL） |
| A08 成本/模型 | PASS | 成本/账本/预算拒绝测试存在 | `tests.test_workflow_runtime`、`tests.test_final_hardening` | PASS（授权表 + 测试） |
| A09 审计/评审 | PASS（限定） | decision store 已重签并由外部 decision key `verified:true`；challenge 回填；`verify.py archive` PASS；无记忆子代理 L3 `dec-e1b383e7202a4a79` 与 NE→PASS 接受 `dec-79a3cd27d06be97f` 均 `identity_verified=true`；共享输入/旧文件哈希匹配 | `openspec/changes/a09-audit-closure-and-review-delegation/evidence/a09-final-independent-review.md`、`a09-decision-resign.json`、`a09-supersession.json` | **PASS（限定归档审计闭合；同宿主/OS 用户独立性上限已接受）** |
| A10 兼容/安装 | PASS | `targetctl` 测试存在；安装路径/锁文件 | `tests.test_targetctl`（如存在）、`scripts/targetctl.py` | PASS（授权表） |
| A11 真实业务 E2E | PARTIAL | Python/Java 历史 E2E；IoT 无环境 | 归档 `java-summary.json`；IoT 缺失 | **PARTIAL / NE** |
| A12 独立验收/发布 | PASS（干净 worktree + runtime bundle） | 在干净 worktree `d7d234e` 上 `runtime_restore restore --bootstrap` 后复跑：584 tests OK（默认/CI=1）、`verify.py all` 44/0/2、`verify.py archive` PASS、`flow_gate archived` PASS、6 相 context OK、decision store 带 key verified | `openspec/changes/a09-audit-closure-and-review-delegation/evidence/a12-clean-d7d234e.md` | **PASS（干净 worktree，经 runtime bundle 重放）** |

## 结论

- A03/A09/A12 已按本轮证据更新为 PASS（A09/A12 带限定）；**A11 仍 PARTIAL**，因此 A01–A12 整列仍不能判 PASS。
- 授权表允许逐行判定；本轮 A09 的升级有显式 L3 风险接受决策 `dec-79a3cd27d06be97f`，不是无依据升级。
- A06 的 Docker 分支本机不可复跑，不能声称本轮 Docker 实测 PASS。
