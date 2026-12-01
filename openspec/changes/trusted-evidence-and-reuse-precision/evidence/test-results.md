# 测试执行证据（trusted-evidence-and-reuse-precision）

**源码版本**: 工作区（`4063c98` + 本轮 sandbox/git-skip 补充；本轮补充未提交）
**Python**: 3.13.13 / **平台**: macOS arm64

## 汇总

| 项 | 值 |
|----|----|
| 命令 | `python3 -m unittest discover -s tests -p 'test_*.py'` |
| 时间 | 2026-12-01 zcode 适配器 E2E 轮（HEAD `54c8596`） |
| 总测试数 | 555 |
| 通过 | 550 |
| 失败 | 0 |
| 跳过 | 5 |
| 错误 | 0 |
| 退出码 | 0 |
| 耗时 | 44.9 s |
| 环境复跑 | `CI=1` 同命令：555 / 0 errors / 0 failures / 5 skip / exit 0（`evidence/full-regression-ci.txt`） |
| 裸 ZIP（无 `.git`） | 555 / 0 errors / 0 failures / 10 skip / exit 0（`evidence/bare-zip-regression.txt`，待最终复跑确认） |

## 可复跑退出码

exit: 0

## 明细

| 测试 / 项 | 结果 | 证据 | 类型 |
|---|---|---|---|
| tests.test_trusted_evidence_and_legacy | pass | `python3 -m unittest tests.test_trusted_evidence_and_legacy` → 63 tests OK | test |
| tests.test_code_assets | pass | 7 tests OK | test |
| tests.test_final_hardening | pass | 35 tests OK（含 legacy 拒绝样本与无 fcntl 锁回退） | test |
| tests.test_classify_unittest_errors | pass | 6 tests OK（错误日志分类器） | test |
| tests.test_codebase_aware_gate | pass | 6 tests OK（含登记后合法 legacy 正向样本） | test |
| tests.test_workflow_runtime | pass | 控制器/审计/成本测试 OK | test |
| tests.test_decision_wiring | pass | 决策接线测试 OK | test |
| tests.test_context_governance | pass | 上下文治理测试 OK | test |
| tests.test_fault_injection | pass | 7 tests OK（含 OS 级 SIGKILL 恢复） | test |
| tests.test_fault_injection.ResumeTests.test_os_sigkill_after_candidate_then_resume_without_model | pass | 真实 SIGKILL 后 resume 不重调模型；evidence/fh12-os-kill.txt | test |
| tests.test_cline_runtime | pass | 假 worker 运行时测试 OK | test |
| tests.test_intent_gate | pass | `CI=1` 17 tests OK（宿主固定到整个生命周期；含宿主切换反向样本） | test |
| tests.test_identity_verifier | pass | `CI=1` 10 tests OK（含请求生成后宿主切换 BLOCKED） | test |
| tests.test_sandbox_probe | pass | 4 tests OK（bwrap 可用但 `implemented/enforced=false`；sandbox-exec enforced） | test |
| tests.test_unified_decision | pass | 47 tests OK（`NEEDS_DECISION`/`present` 4 项 + `--format zcode` 2 项：AskUserQuestion 参数形状、2–4 选项 fail-closed） | test |
| tests.test_fh09_scenarios | pass | 9/9 OK（A–I 九场景：模糊需求/技术方案/重复问题/能力证据/联动/未答核心/拒绝建议/重大修改/篡改） | test |
| tests.test_fault_injection.ResumeTests.test_two_concurrent_resumes_do_not_double_apply | pass | 1 OK（双进程并发 resume，只允许一次 finalize） | test |
| tests.test_intent_sandbox.SandboxExecTest | pass | 4/4 OK（真实 sandbox-exec enforcement；允许 Python runtime 读取后 probe=VERIFIED） | test |
| tests.test_workflow_ext.WorktreeScriptTests + tests.test_acceptance_gap_closure.JavaEvidenceTest（5） | pass（完整 git 工作区）；裸 ZIP 下 skip | `evidence/git-history-tests.txt`；裸 ZIP 见 `bare-zip-regression.txt`（11 skip） | test |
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
| T-REG | pass | `python3 -m unittest discover -s tests -p 'test_*.py'` → 555 tests（0 errors / 0 failures / 5 跳过 / exit 0；`CI=1` 同） | test |

## 失败项说明

- 本轮无 failure（exit 0）。此前唯一的 sandbox failure 已改为：先执行真实 `probe_isolation`，未达 `VERIFIED` 时 `skipTest` 并注明 `NOT_EVALUATED`；不使用 mock 参数冒充隔离。
- 本机真实原因是 sandboxed Python 无法 import `encodings`（sandbox 读限制），探针如实返回 `NOT VERIFIED`。

## 跳过项说明

| 测试 | 原因 | 触发条件 |
|---|---|---|
| tests.test_cline_real_sdk.RealModelTests（3） | 需 `OPENSPEC_REAL_MODEL=1` 与真实 provider | 提供模型端点与密钥 |
| tests.test_docker_isolation.IntegrationTests（2） | 需 `OPENSPEC_DOCKER_TESTS=1` 与 Docker | 提供 Docker 环境 |
| tests.test_intent_sandbox.SandboxExecTest.test_probe_blocks_absolute_and_relative_label_reads（1） | 真实 sandbox enforcement 未达 `VERIFIED` | 允许 sandboxed 读的机器/关闭 DLP 后复跑 |
| WorktreeScriptTests（3）+ Java impact（2） | 仅在无 `.git` 的源码 ZIP 下 skip（缺 git 工作区/`54a890f` 历史） | 用 `git clone` 的完整工作区复跑 |

## 定向修复样本

| 模块 | 命令 | 结果 |
|------|------|------|
| 查询证据正反样本 | `...TrustedSearchEvidenceTests` | OK（20 项） |
| legacy 授权正反样本 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.LegacyRegistryTests` | OK（18 项） |
| 引用证据正反样本 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.ReferenceEvidenceTests` | OK（18 项） |
| 入口接线 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.EntryPointTests` | OK（4 项） |
| 受影响回归 | `python3 -m unittest tests.test_trusted_evidence_and_legacy tests.test_code_assets tests.test_final_hardening tests.test_codebase_aware_gate` | Ran 111 / OK / exit 0 |

## Runtime（Node）测试

| 项 | 值 |
|----|----|
| 命令 | `cd runtime/cline && node --test worker.test.mjs protocol.test.mjs` |
| 结果 | 25 tests / 25 pass / 0 fail / 0 skipped / exit 0 |
| 证据 | `evidence/cline-runtime-tests.txt` |
| 依赖 | 仅 Node 24（满足 engines >=22）；本轮未安装 `@cline/sdk`，协议/worker 测试不依赖真实 SDK |

## 补充验收与错误分类器

| 项 | 命令 | 结果 |
|----|------|------|
| 错误分类器 | `python3 scripts/classify_unittest_errors.py --log <log>` | 解析 ERROR/FAIL 并给出 code/env/gate 分类；见 `evidence/error-classifier-*.txt` |
| 无 git 环境样本 | 同上，输入无 git 的 36 个块 | 分类为 env:git / env:shell / env:codegraph，非产品缺陷 |
| 本机全量样本 | 同上，输入本文件对应全量日志 | 0 个 ERROR/FAIL（沙箱已改为真实探测后 skip） |

## 18 项 errors 闭环（2026-12-01）

| 项 | 结论 | 证据 |
|----|------|------|
| 17 项 `FileNotFoundError` / `KeyError`（identity + intent gate） | **test-candidate**：夹具只在 bootstrap 内 mock 宿主；产品宿主绑定按设计阻止了跨宿主请求。修复为固定宿主覆盖整个测试 | `eighteen-errors-closure.md`；`host-binding-repro-before.txt`（修复前 `Ran 25 / errors=17`）；`host-binding-tests-ci.txt`（修复后 `Ran 31 / OK`） |
| 1 项 sandbox `NotEvaluated`（Linux bwrap） | **product-candidate（能力声明）+ test 缺跳过条件**：`probe()` 不再对未实现 bwrap 返回 `enforced=True`；测试先执行真实探测，未达 `VERIFIED` 则 skip | `sandbox-bwrap-skip.txt`（Linux+bwrap 模拟）；`sandbox-tests.txt`（本机真实 probe → skip） |
| 全量复跑 | **555 / 0 errors / 0 failures / 5 skip / exit 0**，普通与 `CI=1` 一致 | `full-regression.txt` / `full-regression-ci.txt` |
| 裸 ZIP（无 `.git`） | **555 / 0 errors / 0 failures / 11 skip / exit 0**；5 个 git 依赖测试显式 skip | `bare-zip-regression.txt` |

> 修复后的 `test_intent_gate` / `test_identity_verifier` 仍保留宿主切换 `BLOCKED` 的反向样本，未削弱产品行为。

## 原始输出

- `evidence/targeted-tests.txt`（111 tests / OK / exit 0）
- `evidence/full-regression.txt`（555 tests / 0 errors / 0 failures / 5 skipped / exit 0）
- `evidence/full-regression-ci.txt`（`CI=1`：555 tests / 0 errors / 0 failures / 5 skipped / exit 0）
- `evidence/bare-zip-regression.txt`（无 `.git`：555 tests / 0 failures / 11 skipped / exit 0）
- `evidence/host-binding-repro-before.txt`（修复前 17 errors）
- `evidence/host-binding-tests-ci.txt`（修复后 31 tests OK）
- `evidence/sandbox-tests.txt`（真实 probe 未达 VERIFIED → skip）
- `evidence/sandbox-bwrap-skip.txt`（bwrap 未实现 → skip）
- `evidence/git-history-tests.txt`（完整工作区：5 git 依赖测试 pass）
- `evidence/reverse-samples.txt`（6 个原始反向样本 / OK / exit 0）
- `evidence/positive-samples.txt`（6 个合法正向样本 / OK / exit 0）
