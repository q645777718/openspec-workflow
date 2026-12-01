# 缺陷关闭报告（trusted-evidence-and-reuse-precision）

**Change**: `trusted-evidence-and-reuse-precision`
**来源**: 归档 `2026-11-30-workflow-final-hardening-and-acceptance` 独立验收报告 §2-F2/F3/F4
**原则**: 只改修复所需代码/测试/活动证据；不改归档原件、冻结契约与 A01–A12；不伪造 Commit/Mock/审批。

## 1. 缺陷关闭矩阵

| 缺陷 | 原缺陷 | 修复机制 | 实际调用链 | 反向证据 | 正向证据 | 结论 |
|------|--------|----------|------------|----------|----------|------|
| F2 | NEW 查询证据可整段伪造 | 执行层 `record_search` 写入不可预测 `query_id` 的 HMAC 签名记录；`verify_applied(NEW)` 按 id 回读并核对项目/工作区/指纹/策略/工具/时间/结果哈希/change/task | `analyze → record_search → .flow/code-assets`；`workflow_ctl._finalize → verify_applied`；`flow_gate._codebase_aware_gate / verify.check_reuse_first → verify_search_evidence` | `TrustedSearchEvidenceTests` 13 项拒绝（伪造/篡改/跨域/旧指纹/重复/缺失/删除） | `test_real_two_strategies_pass`、`test_real_zero_candidates_pass`、`test_analyze_real_entry_binds_store` | CLOSED |
| F4 | 普通 change 自声明 legacy 关闭强制能力 | 仓库级 `openspec/legacy-registry.json` HMAC 登记；条目绑定 change/工作区/能力子集/来源/理由/批准人/有效期；`.openspec.yaml` 只请求不授权 | `capabilities.resolve → _legacy_authorization → _verify_entry`；`flow_gate._requirement_hardening/_codebase_aware/_decision_check` | `LegacyRegistryTests` 12 项拒绝（自声明归档/ADR/证据、复制、伪造、过期、缺失、跨工作区） | `test_registered_legacy_narrow_scope_only`、`test_registered_legacy_out_of_scope_stays_enabled`、`test_normal_current_change_unaffected` | CLOSED |
| F3 | 同名方法声明误判为复用 | Python 用 `ast`，其他语言保守语法：先识别类型/函数/方法/构造声明，再识别构造/调用/静态调用/继承/接口/注入/组合/委托；声明存在即拒绝；弱引用/歧义要求人工复核 | `verify_applied(REUSE) → _reference_evidence → _python_ast_evidence / _text_evidence` | `ReferenceEvidenceTests` 11 类拒绝（Java/Python/JS 声明、局部变量、导入、注释、字符串、测试名、声明+本地调用、仅类型定义） | 6 类正向（构造/实例调用/注入/继承/组合/静态、注解多行） | CLOSED |

## 2. 改动文件清单

| 文件 | 变更 |
|------|------|
| `scripts/wf/code_assets.py` | 签名证据存储、`record_search` 扩展、`verify_search_evidence`、`lookup_search`、`_reference_evidence`/AST/保守语法 |
| `scripts/wf/capabilities.py` | 受信 legacy 登记、`register_legacy`、`verify_registry`、能力子集解析、`is_current_profile` 收紧 |
| `scripts/legacy_ctl.py` | 新增登记运维命令（list/verify/add） |
| `openspec/legacy-registry.json` | 新增空登记（无真实 legacy 对象） |
| `scripts/flow_gate.py` | codebase-aware 门禁对 NEW 执行可信校验 |
| `scripts/verify.py` | `reuse-first` 对 NEW 执行可信校验；移除“必须有命中”的旧捷径 |
| `tests/test_trusted_evidence_and_legacy.py` | 新增 63 项正反样本与入口测试（含控制器入口反向样本） |
| `tests/_legacy_fixture.py` | 测试夹具登记 helper（替代自声明） |
| `tests/test_final_hardening.py` | 更新自声明 legacy 旧正向样本为拒绝 |
| `tests/test_codebase_aware_gate.py` | 更新自声明样本为拒绝；新增登记后正向 |
| `tests/test_flow_integration.py`、`test_workflow_runtime.py`、`test_context_governance.py`、`test_fault_injection.py`、`test_decision_wiring.py`、`test_cline_runtime.py` | 夹具改为可信登记 |
| `docs/testing/evidence/risk-profile-demo/.openspec.yaml`、`task-graph-demo/.openspec.yaml` | 显式 `decision_gate: false` 供登记夹具使用 |

## 3. 实际调用链核对（兜底命令 + 输出）

命令：`rg -n "verify_search_evidence|verify_applied|record_search|capabilities\.enabled|is_current_profile|_requirement_hardening|_codebase_aware" scripts/`

输出摘要（完整见 `evidence/structure-impact.txt`）：

- `record_search` 在 `code_assets.analyze` 4 处写入；
- `verify_applied` 由 `workflow_ctl.py:242` 调用；
- `verify_search_evidence` 由 `flow_gate.py:490` 与 `verify.py:5817` 调用；
- 能力解析由 `flow_gate.py:328/428/685` 调用；
- `capabilities.resolve` 是唯一解析入口。

## 4. 测试命令与结果

| 命令 | 结果 |
|------|------|
| `python3 -m unittest tests.test_trusted_evidence_and_legacy tests.test_code_assets tests.test_final_hardening tests.test_codebase_aware_gate` | Ran 111 / OK / exit 0 |
| `python3 -m unittest tests.test_trusted_evidence_and_legacy` | Ran 63 / OK / exit 0 |
| 原始反向样本 6 项（`evidence/reverse-samples.txt`） | Ran 6 / OK / exit 0（全部被拒） |
| 合法正向样本 6 项（`evidence/positive-samples.txt`） | Ran 6 / OK / exit 0（全部通过） |
| `python3 -m unittest discover -s tests -p 'test_*.py'` | Ran 543 / 通过 537 / 失败 0 / 跳过 6 / errors 0 / exit 0；`CI=1` 复跑同结果 |
| 裸 ZIP（无 `.git`）全量 | Ran 543 / 失败 0 / 跳过 11 / exit 0（5 个 git 依赖测试显式 skip） |
| `cd runtime/cline && node --test worker.test.mjs protocol.test.mjs` | 25 tests / 25 pass / 0 fail / exit 0 |

## 5. 未评估项与环境限制

| 项 | 状态 | 原因 | 所需环境 |
|---|---|---|---|
| `tests.test_intent_sandbox...` | NOT_EVALUATED（skip） | 真实 `probe_isolation` 未达 `VERIFIED`（sandboxed Python 无法 import `encodings`）；测试按探测结果 skip，不硬判失败 | 允许 sandboxed 读的主机（或关闭 DLP） |
| 5 个 git 工作区/历史测试 | 完整工作区 PASS；裸 ZIP 下 NOT_EVALUATED（skip） | worktree 脚本与 Java impact 需要 `.git`/`54a890f`；README §5 已注明用 `git clone` | 完整 `git clone` 工作区 |
| `tests.test_cline_real_sdk.RealModelTests`（3） | NOT_EVALUATED | 需真实模型端点与密钥 | `OPENSPEC_REAL_MODEL=1` + provider |
| `tests.test_docker_isolation.IntegrationTests`（2） | NOT_EVALUATED | 需 Docker | `OPENSPEC_DOCKER_TESTS=1` + Docker |
| requirement-ledger | NOT_EVALUATED | opt-in `requirement_hardening: true`，但无真实人类 `requirement_scope` 批准；harness 自造批准已删除，不得计为 PASS | 真实宿主弹窗 + 人类批准后重跑 |
| 真实远端宿主/真实用户访谈 | 不适用本 change | 本 change 不涉及宿主/访谈 | — |

## 6. 剩余风险

- 同机同权限者仍可读取本地 HMAC 密钥/登记并自行签名；HMAC 只证明受控密钥签发与未篡改，不证明用户身份。已通过环境变量优先、项目/工作区绑定与拒绝原因可读性缓解，未密码学消除，移交归档。

## 7. 提交 SHA

- 本轮补充修复的基线 = `e168234`；已推送提交 `4063c98`。sandbox/git-skip 补充尚未提交；不伪造 Commit SHA。

## 8. 补充验收（2026-12-01）

| 项 | 结论 | 证据 |
|----|------|------|
| 18 项全量回归 errors | **CLOSED**：17 = 测试夹具（bootstrap 外宿主重探测导致 BLOCKED/FileNotFound），1 = bwrap 未实现却 `enforced=True`；0 产品门禁缺陷 | `evidence/eighteen-errors-closure.md`；`host-binding-repro-before.txt`（修复前 17 errors）/ `host-binding-tests-ci.txt`（修复后 31 OK） |
| FH09 真实用户 A–I 访谈 | NOT_EVALUATED | `evidence/fh09-user-interview-status.md` |
| FH10 CodeGraph 真实消费 | PASS（Phase 2/4 注入，20 hits，1.6.4 pin match） | `evidence/fh10-codegraph.txt` |
| FH11 全宿主决策 | ZCode PASS（真实弹窗 APPROVED，`dec-1759baa6fe614e6a`）/ 多宿主 NOT_EVALUATED | `evidence/acceptance-2026-12-01/fh07-fh11-real-popup.txt`；`evidence/fh11-host-wiring-status.md` |
| FH12 OS 级 SIGKILL | PASS（新增真实 kill -9 测试；修复 stale worktree） | `evidence/fh12-os-kill.txt` / `evidence/fh12-os-kill-summary.md` |
| A01–A12 | NOT_EVALUATED（原文缺失，派生表不得冒充） | `evidence/a01-a12-source-status.md` |
| Docker / 真实模型 / sandbox | NE / NE / NOT_EVALUATED（真实探测未达 VERIFIED → skip） | `evidence/skipped-env-tests.txt` / `evidence/sandbox-tests.txt` |
| Windows / 无 fcntl 可移植性 | 已修复导入失败（msvcrt 回退）；未在 Windows 实测 | `scripts/wf/audit.py`；`test_file_lock_fallback_without_fcntl` |
| 门禁状态 | G2/G3 **drift**（本轮更新 `human-brief.md` 与 `evidence/**`）；G4 快照不含 `sandbox.py` 与新增测试；`verify.py all` = 41 PASS / 2 FAIL（workpad drift、requirement-ledger NE）/ 2 SKIP | `workpad.md`；`evidence/verifier-results.md`；`evidence/eighteen-errors-closure.md` §4 |
