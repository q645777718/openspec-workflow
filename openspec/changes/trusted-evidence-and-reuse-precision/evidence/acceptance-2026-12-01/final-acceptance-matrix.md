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
| 4 | `cd runtime/cline && node --test worker.test.mjs protocol.test.mjs` | `tests 25 / pass 25 / fail 0` | 0 | `04-node.txt` | **PASS** |

### skip 明细（不是 PASS）

| 场景 | 数量 | 原因 |
|------|------|------|
| git 工作区全量 | 6 | 3 真实模型（`OPENSPEC_REAL_MODEL` 未配置）、2 Docker（`OPENSPEC_DOCKER_TESTS` 未配置）、1 macOS sandbox 真实 enforcement 未达 `VERIFIED` |
| 裸 ZIP 全量 | 11 = 6 + 5 | 另加 3 `WorktreeScriptTests` + 2 Java impact（无 `.git`/缺 `54a890f` 历史），显式 skip |
| `tests.test_intent_sandbox.SandboxExecTest` | 1 | 真实 `probe_isolation` 未达 `VERIFIED`（sandboxed Python 无法 import `encodings`）→ `NOT_EVALUATED` |

## 第 2 步 · NOT_EVALUATED 缺口

| 项 | 命令 / 证据 | 实际结果 | 退出码 | 判定 |
|----|-------------|----------|--------|------|
| FH07 决策机制 | `python3 -m unittest tests.test_unified_decision`（`fh07-decision-mechanism.txt`） | `Ran 45 / OK`（popup-fix 后 +4）；覆盖 L3 challenge、agent-mediated 拒绝、hash 绑定、reject 理由、过期/漂移、跨 task、NEEDS_DECISION/present | 0 | 机制 **PASS** |
| FH07 真实 L2/L3 用户 | `decision_ctl request/respond` + ZCode `AskUserQuestion`（`fh07-fh11-real-popup.txt`、`fh07-negative-binding.txt`） | `dec-1759baa6fe614e6a` L3 APPROVED；input_hash/gate_hash/challenge/host-session 绑定；重放/跨 Run/错误 challenge 均 REJECTED | 0 | **PASS**（单次真实 L3 验收范围决策；identity_verified=false） |
| FH09 A–I 访谈 | `python3 scripts/req_ctl.py status ...`（`fh09-req-status.txt`） | `baseline: None`，`no confirmed requirement baseline` | **2** | **NOT_EVALUATED** |
| FH10 CodeGraph | `flow_gate phase 0/1/3/5` + 直接装配（`fh10-flow-gate-phase-*.txt`、`fh10-direct-phases.json`） | Phase 0：PASS；1/3/5：FAIL（缺 `reuse-analysis.json`、无 requirement baseline）。CodeGraph 直接装配 0/1/3/5 均 `status=OK / 1.6.4 / pin=true / 20 hits / output_sha256=f27619f9…`；Phase 2/4 已有 `94e82a8b…`；生命周期 fingerprint `80683646…` | 0 / 1 | CodeGraph **PASS**；flow_gate 0/1/3/5 证据 **NOT_EVALUATED（未实现装配）** |
| FH11 ZCode | `decision_ctl probe` + 同一真实 L3 弹窗（`fh11-host-probe.txt`、`fh07-fh11-real-popup.txt`） | H3，`AskUserQuestion` 已注册；真实用户选择已记录为 APPROVED | 0 | **PASS（单宿主）** |
| FH11 多宿主 | 用户明确排除本轮 Cursor/Claude Code/Codex/Cline，未执行 | 未安装/未实测 | — | **NOT_EVALUATED**（不把 ZCode 单宿主推广） |
| FH12 单进程 kill -9 | `python3 -m unittest ...test_os_sigkill...`（`fh12-sigkill.txt`） | `Ran 1 / OK` | 0 | **PASS** |
| FH12 断电/FS 损坏/多进程/跨机 | 未执行 | 无受控环境 | — | **NOT_EVALUATED**（做到哪项才 PASS 哪项） |
| A01–A12 原文 | `a01-a12-check.txt`、`a01-a12-source-status.md` | 仓库只有 `docs/ext/cline-runtime.md` §8 派生对照表；无原文/冻结哈希/书面授权 | 0（检查命令） | **NOT_EVALUATED**（整列） |
| macOS sandbox-exec 真实隔离 | `tests.test_intent_sandbox.SandboxExecTest -v`（`macos-sandbox-enforcement.txt`） | `Ran 4 / OK (skipped=1)`；真实 probe 未达 `VERIFIED` | 0 | **NOT_EVALUATED**（skip，不写 PASS，不用 mock） |

## 门禁与校验器状态

| 项 | 结果 | 说明 |
|----|------|------|
| `flow_gate phase 0` | PASS / exit 0 | 决策门禁配置后通过；不产出 CodeGraph 上下文 |
| `flow_gate phase 1/3/5` | **FAIL / exit 1** | 缺 `evidence/reuse-analysis.json`；无 confirmed requirement baseline。不是 CodeGraph 失败 |
| `verify.py all` | **PASS=41 / FAIL=2 / SKIP=2 / exit 1** | FAIL 1 = workpad：G2/G3 baseline 因本轮证据/human-brief 更新而 drift；FAIL 2 = requirement-ledger：无真实人类 `requirement_scope` 批准 |

## 最终裁决

### 代码层是否存在确认 FAIL

**否。** 在可执行范围内：
- 三项历史缺陷回归 70/70 OK；
- 18 项旧错误 32/32 OK（CI=1）；
- 全量 git 539 tests、裸 ZIP 539 tests，均 0 errors / 0 failures / exit 0；
- Node 25/25；
- 仓外对抗探针 3/3 攻击被拒。

没有确认的代码行为 FAIL，也没有为变绿删除宿主一致性校验或弱化身份断言。

### 证据层仍为 NOT_EVALUATED

- FH09 A–I 真实用户访谈与签名 baseline（`req_ctl` exit 2）；
- FH10 通过 `flow_gate` 的 Phase 0/1/3/5 CodeGraph 证据（CodeGraph 直接装配本身 OK；flow_gate 只装配 2/4，且 1/3/5 缺 reuse-analysis/baseline）；
- FH11 Cursor/Claude Code/Codex/Cline 多宿主（用户排除本轮；ZCode 已有真实弹窗响应，但不推广）；
- FH12 断电、文件系统损坏、多进程并发恢复、跨机重启（仅单进程 kill -9 已 PASS）；
- A01–A12 原始条款/冻结哈希/书面授权（派生表不得冒充）；
- macOS sandbox-exec 真实 enforced 隔离（本机 skip）；
- `requirement-ledger` 真实人类批准；
- 裸 ZIP 下 5 个 git 依赖测试（显式 skip，非源码缺陷）。

### 门禁层

G2/G3 因本轮更新 `human-brief.md` 与 `evidence/**` 产生 drift；`flow_gate phase 1/3/5` 与 `requirement-ledger` 未通过。**当前不可归档**；需真实需求基线、reuse-analysis、以及重过 G2/G3/G4。
