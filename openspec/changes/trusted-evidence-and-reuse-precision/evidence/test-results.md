# 测试执行证据（trusted-evidence-and-reuse-precision）

**源码版本**: 工作区（基于 `26ad2f9` + 本 change 改动；未提交，无新 Commit SHA）
**Python**: 3.13.13 / **平台**: macOS arm64

## 汇总

| 项 | 值 |
|----|----|
| 命令 | `python3 -m unittest discover -s tests -p 'test_*.py'` |
| 时间 | 2026-11-30 21:35 +0800 |
| 总测试数 | 525 |
| 通过 | 519 |
| 失败 | 1 |
| 跳过 | 5 |
| 退出码 | 1 |
| 耗时 | 40.2 s |

## 明细

| 测试 / 项 | 结果 | 证据 | 类型 |
|---|---|---|---|
| tests.test_trusted_evidence_and_legacy | pass | `python3 -m unittest tests.test_trusted_evidence_and_legacy` → 63 tests OK | test |
| tests.test_code_assets | pass | 7 tests OK | test |
| tests.test_final_hardening | pass | 34 tests OK（含更新后的 legacy 拒绝样本） | test |
| tests.test_codebase_aware_gate | pass | 6 tests OK（含登记后合法 legacy 正向样本） | test |
| tests.test_workflow_runtime | pass | 控制器/审计/成本测试 OK | test |
| tests.test_decision_wiring | pass | 决策接线测试 OK | test |
| tests.test_context_governance | pass | 上下文治理测试 OK | test |
| tests.test_fault_injection | pass | 故障恢复测试 OK | test |
| tests.test_cline_runtime | pass | 假 worker 运行时测试 OK | test |
| tests.test_intent_sandbox.SandboxExecTest.test_probe_blocks_absolute_and_relative_label_reads | fail | `'NOT VERIFIED' != 'VERIFIED'`（本机 sandbox 读探测被拦） | test |
| runtime/cline（Node 24） | pass | `cd runtime/cline && node --test worker.test.mjs protocol.test.mjs` → 25 tests / 0 fail / exit 0 | test |
| T-SEARCH-NEG | pass | `python3 -m unittest tests.test_trusted_evidence_and_legacy.TrustedSearchEvidenceTests` → 20 tests OK | test |
| T-SEARCH-EDGE | pass | `python3 -m unittest tests.test_trusted_evidence_and_legacy.TrustedSearchEvidenceTests` → 20 tests OK | test |
| T-SEARCH-POS | pass | `python3 -m unittest tests.test_trusted_evidence_and_legacy.TrustedSearchEvidenceTests` → 20 tests OK | test |
| T-LEGACY-NEG | pass | `python3 -m unittest tests.test_trusted_evidence_and_legacy.LegacyRegistryTests` → 21 tests OK | test |
| T-LEGACY-COPY | pass | `python3 -m unittest tests.test_trusted_evidence_and_legacy.LegacyRegistryTests` → 21 tests OK | test |
| T-LEGACY-POS | pass | `python3 -m unittest tests.test_trusted_evidence_and_legacy.LegacyRegistryTests` → 21 tests OK | test |
| T-REUSE-NEG | pass | `python3 -m unittest tests.test_trusted_evidence_and_legacy.ReferenceEvidenceTests` → 18 tests OK | test |
| T-REUSE-DECL | pass | `python3 -m unittest tests.test_trusted_evidence_and_legacy.ReferenceEvidenceTests` → 18 tests OK | test |
| T-REUSE-POS | pass | `python3 -m unittest tests.test_trusted_evidence_and_legacy.ReferenceEvidenceTests` → 18 tests OK | test |
| T-ENTRY-NEG | pass | `python3 -m unittest tests.test_trusted_evidence_and_legacy.EntryPointTests tests.test_workflow_runtime.ControllerTests.test_forged_reuse_analysis_rejects_before_commit` | test |
| T-ENTRY-POS | pass | `python3 -m unittest tests.test_trusted_evidence_and_legacy.EntryPointTests` → 4 tests OK | test |
| T-REG | pass | `python3 -m unittest discover -s tests -p 'test_*.py'` → 525 tests（1 既存环境失败 / 5 跳过） | test |

## 失败项说明

- `tests.test_intent_sandbox.SandboxExecTest.test_probe_blocks_absolute_and_relative_label_reads`：本机 OS sandbox 读探测返回 `NOT VERIFIED`。
- 基线对照：同一测试在 `26ad2f9` 的独立 worktree 上运行 → 同样失败（既存环境项，非本 change 引入）。
- 结论：该子项 **NOT_EVALUATED（环境）**，不记为通过；触发条件 = 在可用 sandbox-exec 的机器复跑。

## 跳过项说明

| 测试 | 原因 | 触发条件 |
|---|---|---|
| tests.test_cline_real_sdk.RealModelTests（3） | 需 `OPENSPEC_REAL_MODEL=1` 与真实 provider | 提供模型端点与密钥 |
| tests.test_docker_isolation.IntegrationTests（2） | 需 `OPENSPEC_DOCKER_TESTS=1` 与 Docker | 提供 Docker 环境 |

## 定向修复样本

| 模块 | 命令 | 结果 |
|------|------|------|
| 查询证据正反样本 | `...TrustedSearchEvidenceTests` | OK（20 项） |
| legacy 授权正反样本 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.LegacyRegistryTests` | OK（18 项） |
| 引用证据正反样本 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.ReferenceEvidenceTests` | OK（18 项） |
| 入口接线 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.EntryPointTests` | OK（4 项） |
| 受影响回归 | `python3 -m unittest tests.test_trusted_evidence_and_legacy tests.test_code_assets tests.test_final_hardening tests.test_codebase_aware_gate` | Ran 110 / OK / exit 0 |

## Runtime（Node）测试

| 项 | 值 |
|----|----|
| 命令 | `cd runtime/cline && node --test worker.test.mjs protocol.test.mjs` |
| 结果 | 25 tests / 25 pass / 0 fail / 0 skipped / exit 0 |
| 证据 | `evidence/cline-runtime-tests.txt` |
| 依赖 | 仅 Node 24（满足 engines >=22）；本轮未安装 `@cline/sdk`，协议/worker 测试不依赖真实 SDK |

## 原始输出

- `evidence/targeted-tests.txt`（110 tests / OK / exit 0）
- `evidence/full-regression.txt`（525 tests / 1 known env failure / 5 skipped / exit 1）
- `evidence/reverse-samples.txt`（6 个原始反向样本 / OK / exit 0）
- `evidence/positive-samples.txt`（6 个合法正向样本 / OK / exit 0）
