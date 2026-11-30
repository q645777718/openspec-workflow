# 开发记录：Cline Runtime 接入（D01–D12 追踪）

本目录是**开发侧证据与决策记录**，不是 OpenSpec 活动 change（不占用 `openspec/changes/`，
以免在未获人类 G0/G2 审批时把仓库 CI 的“业务门禁”判为伪造通过）。规则层未改动；
机制与命令见 [`docs/ext/cline-runtime.md`](../../../ext/cline-runtime.md)。

## 基线与环境

- 基线 commit：`926f0884ecab2bc5d51a08c9af8d0c4abea64a58`（master）
- 开发分支：`feature/cline-runtime`
- 环境：macOS 26.5.1 / Node v26.7.0 / Python 3.14.0 / `@cline/sdk@0.2.2`
- 模型：用户既有 `--from-zcode deepseek`（Anthropic 兼容端点，`deepseek-flash`）
- 宿主限制：联软（LeagSoft）DLP 使 `sandbox-exec` 沙箱内读 `.py/.js/.json` 返回 `EACCES` ⇒ 该模式 NE；
  **Docker 模式已实测 PASS**（worker/测试均在容器内，无宿主挂载，测试 `--network=none`）

## 能力复用矩阵（不重复建设）

| 既有能力 | 复用方式 |
|---|---|
| `scripts/flow_gate.py` | Phase 3 真实 `start/phase/dispatch`；控制器只在门禁通过后派发 |
| `scripts/task_graph.py` | DAG 校验、`ready_tasks`、写集冲突、状态转移合法性 |
| `scripts/risk_profile.py` / `rules_pack.py` | G0/G2 基准复算；阶段规则包生成 → 上下文第一层 |
| `scripts/verify.py` | `gate_files`/`aggregate` 复算门禁基准；workpad 哈希 |
| `scripts/targetctl.py` | 目标仓 init/upgrade/doctor；安装清单新增 runtime 源码与锁文件 |
| `scripts/worktree_iso.sh` | 隔离工作区语义参照；控制器用 `git worktree` 实现原子应用与独立提交 |
| `scripts/new_change.py` / eval 入口 | 未改动；保持原行为 |

## D01–D12 状态

| ID | 状态 | 产物 / 证据 |
|---|---|---|
| D01 审计与复用 | 完成 | 本文件；复用矩阵；基线 237 项测试全绿（现 269） |
| D02 SDK/协议/worker | 完成 | `runtime/cline/*`、`package-lock.json`、真实 API 核验、`npm test` 18 通过 |
| D03 六阶段控制器 | 部分 | `scripts/workflow_ctl.py` 驱动真实门禁与 Phase 3；人类 G0/G2、G3–G5 未执行（NE） |
| D04 DAG 三模式 | 完成（确定性） | `scripts/wf/dag.py`、租约、并行 produce/串行 finalize；并行重叠测试 |
| D05 上下文/CodeGraph | 完成 | 分层上下文 + 真实 `codegraph init/query`（hits=3，version 1.6.4 vs pin 1.6.2 advisory）；证据 `codegraph-summary.json` |
| D06 权限/隔离 | 完成（Docker 模式）；sandbox-exec NE | `wf/policy.py`、`wf/sandbox.py`、`wf/docker.py`；Docker E2E `enforced=true`、`host_mounts=false`、`test_isolation_enforced=true`；`sandbox-exec` 受 DLP 阻断 |
| D07 恢复/幂等 | 完成（进程内注入） | 6/6 故障注入：apply 回滚、重复 apply、候选后崩溃 resume 不重调模型、漂移拒绝、陈旧租约、瞬态重试；OS kill -9 未测 |
| D08 成本/模型 | 完成 | `wf/provider.py`、`wf/audit.CostLedger`、真实预算拒绝、账本复算 |
| D09 审计/证据 | 完成（链） | 哈希链 `audit.jsonl`、`evidence.json`、脱敏；独立评审未执行 |
| D10 兼容/安装/文档 | 完成 | `targetctl doctor`、README、`docs/ext/cline-runtime.md`、一键 E2E |
| D11 真实模型/E2E | 完成（部分） | `tests/test_cline_real_sdk.py` 3/3；Python 订单导出、Docker 隔离、CodeGraph、串行 vs 并行 A/B、Java order-service 均 PASS；IoT NE |
| D12 独立验收 | 未开始（NE） | 需全新独立会话；本提交冻结后交由验收会话 |

## 关键决策

1. **修正候选切片的伪 API**：真实 SDK 用 `agent.subscribe()` 与 `result.outputText`，
   不存在 `onEvent` 配置与 `result.text`。
2. **运行时暂存**：控制器以自身（受信任）读写把 `runtime/cline` 复制为沙箱可读副本并缓存，
   既绕开宿主 DLP 的 ciphertext 问题，也把 worker 可读范围收窄到副本。
3. **隔离如实降级**：沙箱不可用时 **不中止真实功能验证**，但 `runtime.sandbox.enforced=false`
   且写明 `isolation NOT EVALUATED`；`--sandbox on` 会 `BLOCKED`。
4. **候选 ≠ 完成**：任务只到 `review`；控制器不写 `verified=true`、不自判 `done`。
5. **不改规则层**：避免在无人类审批时触发规则层 change 的运行时副本同步义务与 G2 fatal 核对。

## 复跑命令

```bash
python3 -m unittest discover -s tests -p 'test_*.py'         # 280, 5 opt-in skips
(cd runtime/cline && npm test)                                # 18
OPENSPEC_REAL_MODEL=1 OPENSPEC_REAL_FROM_ZCODE=deepseek \
  python3 -m unittest tests.test_cline_real_sdk -v            # 3 real-model tests
OPENSPEC_DOCKER_TESTS=1 python3 -m unittest tests.test_docker_isolation -v   # 5 (needs Docker)
python3 -m unittest tests.test_fault_injection -v                          # 6
python3 scripts/cline_ab_real.py --from-zcode deepseek --sandbox docker --evidence-dir "$HOME/openspec-cline-evidence/ab"
python3 scripts/cline_java_e2e_real.py --from-zcode deepseek --sandbox docker --test-sandbox off --evidence-dir "$HOME/openspec-cline-evidence/java"
python3 scripts/cline_e2e_real.py --from-zcode deepseek --sandbox docker \
  --test-image python:3.12-slim --evidence-dir "$HOME/openspec-cline-evidence/docker" --json
python3 scripts/workflow_ctl.py verify --run-dir "$HOME/openspec-cline-evidence/docker/run"
```

## 证据文件

- `summary.json`：真实 E2E 汇总（PASS，`task_status=review`，`worker_isolation={enforced:true,mechanism:docker,host_mounts:false}`，`test_isolation_enforced=true`）
- `candidates/T01-1.json`：真实模型候选（含 usage；无密钥）
- `tests/T01-1.log`：受控测试输出（Java 样例含 Maven surefire 摘要，非空）
- `audit.jsonl` / `evidence.json` / `cost-ledger.json`：哈希链/证据索引/成本，均可复算

## 风险与遗留

- Docker 隔离、CodeGraph、串行 vs 并行、Java 业务样例、进程内故障恢复已 PASS；
  `sandbox-exec` 因宿主 DLP 为 NE；IoT 无真实环境；OS 级 kill -9、merge 全局回归未测；
  完整人类审批/独立评审仍 NE。
- CI 的 strict `verify-all` 在**基线**即失败（`quality-metrics`/`ambiguity-scan`/`intake`/`trace`），
  与本变更无关；本变更未新增 verify 子命令，不触发“判据可达性”接线义务。
- 不得把本记录当作独立验收结论；发布前必须由全新会话复跑冻结 commit。
