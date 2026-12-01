# 最终验收矩阵（2026-12-01）

**被测基线**: `1e3fb0e900e49327c300fffc02ca90ca96802e0c`
**ZIP**: `/tmp/openspec-workflow-master-1e3fb0e.zip`，SHA-256 `520c1b9b2415ec2c0237d8c02b713a3c27da5c59e72254ab670424df1b3bbdcf`（2757 files，无 `.git`）
**证据目录**: `openspec/changes/trusted-evidence-and-reuse-precision/evidence/acceptance-2026-12-01/`

> **2026-12-01 zcode 适配器 E2E 轮（HEAD `54c8596`）**：`present --format zcode` 输出 AskUserQuestion 参数；真实弹窗响应写回 `decision_ctl`，`flow_gate` 由 `NEEDS_DECISION` 转 PASS。全量 **545 tests / 0 failures / 6 skip**（裸 ZIP 11 skip），见 `e2e-zcode-adapter.md`。下方 Step 1 的数字是基线 `1e3fb0e` 的历史结果。

## 第 1 步 · 回归复跑

| # | 命令 | 实际输出 | 退出码 | 证据 | 判定 |
|---|------|----------|--------|------|------|
| 1a | `python3 -m unittest tests.test_trusted_evidence_and_legacy tests.test_code_assets` | `Ran 70 tests ... OK` | 0 | `01-defects.txt` | **PASS** |
| 1b | 仓外对抗探针 `cd /tmp && python3 /tmp/acceptance-probe.py` | 3 攻击全部拒绝（伪造查询证据 / legacy 自声明 / 同名声明冒充复用），`accepted: 0` | 0 | `01-adversarial-probe.txt`、`acceptance-probe.py` | **PASS** |
| 2 | `CI=1 python3 -m unittest tests.test_identity_verifier tests.test_intent_gate tests.test_sandbox_probe tests.test_workflow_runtime.TestRunTests.test_sandbox_confines_writes_and_denies_network` | `Ran 32 tests ... OK` | 0 | `02-18-errors.txt` | **PASS** |
| 3a | `python3 -m unittest discover -s tests -p 'test_*.py'`（git 工作区） | `Ran 539 tests ... OK (skipped=6)`，0 errors / 0 failures | 0 | `03-full-git.txt` | **PASS** |
| 3b | 同一命令（裸 ZIP 解包，无 `.git`） | `Ran 539 tests ... OK (skipped=11)`，0 errors / 0 failures | 0 | `03-full-bare-zip.txt` | **PASS** |
| 3c | `python3 -m unittest discover -s tests`（FH10 修复后） | `Ran 577 tests / OK (skipped=5)`，0 failures | 0 | `03-full-git-fh10-2026-12-01.txt`、`03-full-git-ci-fh10-2026-12-01.txt`（CI=1 同结果） | **PASS** |
| 4 | `cd runtime/cline && node --test worker.test.mjs protocol.test.mjs` | `tests 25 / pass 25 / fail 0` | 0 | `04-node.txt` | **PASS** |

### skip 明细（不是 PASS）

| 场景 | 数量 | 原因 |
|------|------|------|
| git 工作区全量 | 5 | 3 真实模型（`OPENSPEC_REAL_MODEL` 未配置）、2 Docker（`OPENSPEC_DOCKER_TESTS` 未配置） |
| 裸 ZIP 全量 | 11 = 6 + 5 | 另加 3 `WorktreeScriptTests` + 2 Java impact（无 `.git`/缺 `54a890f` 历史），显式 skip |
| `tests.test_intent_sandbox.SandboxExecTest` | 0 | 已修复 profile：允许 Python runtime 读取后真实 `probe_isolation` 达 `VERIFIED`，4/4 PASS |

## 第 2 步 · NOT_EVALUATED 缺口

| 项 | 命令 / 证据 | 实际结果 | 退出码 | 判定 |
|----|-------------|----------|--------|------|
| FH07 决策机制 | `python3 -m unittest tests.test_unified_decision`（`fh07-decision-mechanism.txt`） | `Ran 45 / OK`（popup-fix 后 +4）；覆盖 L3 challenge、agent-mediated 拒绝、hash 绑定、reject 理由、过期/漂移、跨 task、NEEDS_DECISION/present | 0 | 机制 **PASS** |
| FH07 真实 L2/L3 用户 | `decision_ctl request/respond` + ZCode `AskUserQuestion`（`fh07-fh11-real-popup.txt`、`fh07-negative-binding.txt`） | `dec-1759baa6fe614e6a` L3 APPROVED；input_hash/gate_hash/challenge/host-session 绑定；重放/跨 Run/错误 challenge 均 REJECTED | 0 | **PASS**（单次真实 L3 验收范围决策；identity_verified=false） |
| FH09 A–I 访谈 | 9 轮 ZCode 弹窗 + `tests.test_fh09_scenarios`（`fh09-a-i-behavior.txt`） | 官方 A–I 9 场景 **9/9 PASS**；真实 9 轮回答；核心基线 `dec-23a754…` 已签名 | 0 | **PASS**（逐轮未单独 decision 绑定；identity_verified=false） |
| FH10 CodeGraph | 新复跑：`fh10-all-phases-2026-12-01.txt`、`fh10-all-phases-2026-12-01.json`；旧日志：`fh10-final-phase-*.txt`（修复前 FAIL，保留为历史） | `flow_gate start --phase 0` + `phase 1/2/3/4/5` 全部 exit 0，且**逐相产出** `.flow/project-context-phase-0/1/2/3/4/5.json`；6 相均 `status=OK / codegraph_status=OK / 1.6.4 / pin=true / 20 hits`。修复点：`_phase_project_context` 不再限定 2/4，Phase 0 由 `start` 接线，Phase 4/5 由 `done/archived` 兜底。 | 0（6 相全部） | **PASS** |
| FH11 ZCode | `decision_ctl probe` + 同一真实 L3 弹窗（`fh11-host-probe.txt`、`fh07-fh11-real-popup.txt`） | H3，`AskUserQuestion` 已注册；真实用户选择已记录为 APPROVED | 0 | **PASS（单宿主）** |
| FH11 多宿主 | 用户明确排除本轮 Cursor/Claude Code/Codex/Cline，未执行 | 未安装/未实测 | — | **NOT_EVALUATED**（不把 ZCode 单宿主推广） |
| FH12 单进程 kill -9 | `python3 -m unittest ...test_os_sigkill...`（`fh12-sigkill.txt`） | `Ran 1 / OK` | 0 | **PASS** |
| FH12 多进程并发恢复 | `tests.test_fault_injection...test_two_concurrent_resumes_do_not_double_apply`（`fh12-multiprocess.txt`） | 1/1 PASS；双进程只允许一次 finalize | 0 | **PASS** |
| FH12 断电/FS 损坏/跨机 | 未执行 | 无受控故障环境/第二台机器 | — | **NOT_EVALUATED**（用户选择） |
| A01–A12 | 用户书面授权派生表（`a01-a12-authorization.md`）+ 逐行矩阵（`a01-a12-matrix.md`） | 逐行 PASS/NE；A03/A09/A12 已 PASS（A09/A12 带限定），A11 PARTIAL | 0（检查命令） | **PARTIAL**（非整列 PASS；仅 A11） |
| macOS sandbox-exec 真实隔离 | `tests.test_intent_sandbox.SandboxExecTest -v` | 4/4 OK；真实 enforcement `VERIFIED` | 0 | **PASS** |

## 门禁与校验器状态

| 项 | 结果 | 说明 |
|----|------|------|
| `flow_gate phase 0` | PASS / exit 0 | 决策门禁配置后通过；**产出** `project-context-phase-0.json`（owner=product-manager，CodeGraph 20 hits） |
| `flow_gate phase 1/2/3/4/5` | PASS / exit 0 | `requirement-hardening: baseline v3 OK`；**逐相产出** `project-context-phase-1/2/3/4/5.json`（CodeGraph 20 hits / pin=true） |
| `verify.py all` | **PASS=42 / FAIL=0 / SKIP=4 / exit 0** | 当前 HEAD 复跑（`fh10-recheck-2026-12-01.txt`）；G2/G3/G4/G5 归档门禁已记录 |

> **与旧证据的关系（不改旧文件）**：`fh10-summary.md` 与 `fh10-final-phase-1/3/5.txt` 记录的是修复前 `FAIL/exit 1`（缺 reuse-analysis / requirement baseline）或“仅 2/4 有水相上下文”的历史；本次代码修复后的新复跑见 `fh10-all-phases-2026-12-01.txt`，Phase 0/1/2/3/4/5 都产出 `project-context-phase-N.json` 且 CodeGraph 状态为 OK。旧文件保留，不用于覆盖新结论。

> **Phase 0 的边界**：`flow_gate start` 在 CodeGraph consent 尚未建立时允许 Phase 0 写 `DEGRADED` 记录但不阻断 scaffold；Phase 1 起由 `_phase_zero_context_ready` 强制要求 Phase 0 记录为 `OK`，否则 `NOT_EVALUATED`，因此不会把 Phase 0 的 DEGRADED 当成已消费继续。

## 最终裁决

### 代码层是否存在确认 FAIL

**否。** 在可执行范围内：
- 三项历史缺陷回归 70/70 OK；
- 18 项旧错误 32/32 OK（CI=1）；
- 全量 git 577 tests，0 failures / 5 skipped / exit 0；
- Node 25/25；
- 仓外对抗探针 3/3 攻击被拒。

没有确认的代码行为 FAIL，也没有为变绿删除宿主一致性校验或弱化身份断言。

### 证据层仍为 NOT_EVALUATED

- FH10 已从 NE 转 PASS：6 个阶段全部产出 `project-context-phase-N.json`，CodeGraph 1.6.4 / pin=true / 20 hits（见 `fh10-all-phases-2026-12-01.txt`）；不再列入本 NE 清单；
- FH11 Cursor/Claude Code/Codex/Cline 多宿主（用户选择仅保留 ZCode；ZCode 已有真实弹窗响应，但不推广）；
- FH12 断电、文件系统损坏、跨机重启（用户选择只补本机多进程；多进程已 PASS）；
- A01–A12 的 A11 PARTIAL（用户授权派生表；A03/A09/A12 已按本轮证据 PASS，整列仍不是 PASS）；
- Docker 集成与真实模型（环境缺失）；
- 裸 ZIP 下 5 个 git 依赖测试（显式 skip，非源码缺陷）。

### 门禁层

`flow_gate phase 0/1/3/5` 与 `requirement-ledger` 已 PASS；G2/G3/G4/G5 已重过并完成归档。FH10 的 CodeGraph 逐相消费已由 `_phase_project_context` 全阶段修复验证为 PASS（6 相均产出 context 且 CodeGraph 20 hits），不再以“flow_gate exit 0”替代证据。
