# Review Report: trusted-evidence-and-reuse-precision

**Change**: `trusted-evidence-and-reuse-precision`
**Fixed point**: `e168234 + working tree (uncommitted)`
**审核范围**: `git diff HEAD -- scripts/wf/code_assets.py scripts/wf/capabilities.py scripts/wf/audit.py scripts/legacy_ctl.py scripts/flow_gate.py scripts/verify.py scripts/workflow_ctl.py scripts/classify_unittest_errors.py tests/test_classify_unittest_errors.py tests/test_final_hardening.py tests/test_codebase_aware_gate.py tests/test_flow_integration.py tests/test_workflow_runtime.py tests/test_fault_injection.py tests/test_context_governance.py tests/test_decision_wiring.py tests/test_cline_runtime.py tests/test_trusted_evidence_and_legacy.py tests/_legacy_fixture.py docs/testing/evidence/risk-profile-demo/.openspec.yaml docs/testing/evidence/task-graph-demo/.openspec.yaml`；直接读取：`openspec/legacy-registry.json`、`openspec/changes/trusted-evidence-and-reuse-precision/evidence/`（含 `supplementary-error-triage.md`、`supplementary-matrix.md`、`a01-a12-source-status.md`、`fh12-os-kill-summary.md`、`fh12-os-kill.txt`、`sandbox-tests.txt`、`skipped-env-tests.txt`、`host-probe.json`）
**结论**: `pass`
**返工模式**：`—`
**attempt**: `6`
**被审产物集**: `scripts/wf/code_assets.py`、`scripts/wf/capabilities.py`、`scripts/wf/audit.py`、`scripts/legacy_ctl.py`、`scripts/flow_gate.py`、`scripts/verify.py`、`scripts/workflow_ctl.py`、`scripts/classify_unittest_errors.py`、`tests/test_classify_unittest_errors.py`、`openspec/legacy-registry.json`、`tests/test_trusted_evidence_and_legacy.py`、`tests/_legacy_fixture.py`、`tests/test_final_hardening.py`、`tests/test_codebase_aware_gate.py`、`tests/test_flow_integration.py`、`tests/test_workflow_runtime.py`、`tests/test_fault_injection.py`、`tests/test_context_governance.py`、`tests/test_decision_wiring.py`、`tests/test_cline_runtime.py`、`docs/testing/evidence/risk-profile-demo/.openspec.yaml`、`docs/testing/evidence/task-graph-demo/.openspec.yaml`、`openspec/changes/trusted-evidence-and-reuse-precision/evidence/fh12-os-kill-summary.md`

## 复核记录（attempt 4）

| 轮次项 | 状态 | 本轮证据 |
|--------|------|----------|
| 首轮 A1（`_verify_entry` 非对象 `signature` 抛 `AttributeError`） | 已关闭（attempt 2/3 确认，保持） | 类型守卫保留；探针三形态全启用 + JSON。 |
| 首轮 A2（存储非对象 `signature` 抛异常） | 已关闭（attempt 2/3 确认，保持） | `verify_search_evidence`/`verify_applied` 均 `ok=False` 不抛。 |
| 首轮 A3（只读目标密钥创建抛 `OSError` + 误导 pragma） | 已关闭（attempt 2/3 确认，保持） | `store_error` fail-closed；真实只读探针不抛。 |
| attempt 2 A7（登记密钥读取失败抛 `PermissionError`） | 已关闭（attempt 3 确认，保持） | 全启用 + `verify_registry ok=False` + `legacy_ctl` JSON。 |
| **attempt 4 A8：OS 级 `SIGKILL` 后旧 worktree 占用同一 task 分支，`recover_incomplete` 报 "already used by worktree"** | **已关闭（本轮独立复核）** | 代码：`Worktree._prune_stale()`（`workflow_ctl.py:135-166`）只清理**本 task 精确分支** `refs/heads/openspec/<change>/<task>` 或路径名前缀 `.openspec-wt-<change>-<task>-` 的 worktree，再 `git worktree prune`；`__enter__`（`:167-168`）在 `worktree add` 前调用。安全探针（真实 git 仓库，见下）证明不误删其他 task/change/target。新测试 `test_os_sigkill_after_candidate_then_resume_without_model` 用真实子进程 + `SIGKILL`（候选已应用、未 commit），恢复时 worker 被替换为"若调用即失败"，断言候选保留、任务到 `review`、目标树 `VALUE=1` 未污染、audit 哈希链有效。 |
| **attempt 4 A9：`scripts/wf/audit.py` 顶层 `import fcntl` 在 Windows 上是导入期失败** | **已关闭（本轮独立复核，协调方补入范围）** | 改为 `try: import fcntl / except ImportError: fcntl = None`；`file_lock` 在 POSIX 保持 `flock(LOCK_EX/LOCK_UN)`（字节级等价），Windows 回退 `msvcrt.locking`，其余平台降级为文档化的 best-effort（不锁、不抛）。新增 `tests.test_final_hardening.AuditEvidenceTests.test_file_lock_fallback_without_fcntl`（`patch AUDIT.fcntl=None`，断言上下文可进入且创建锁文件）。本轮实跑该测试 `ok`、`tests.test_final_hardening` → `Ran 35 / OK`。 |
| **attempt 5 A10：新增离线分类器 `scripts/classify_unittest_errors.py`（解析 ERROR/FAIL 块，给出 code/test/env/gate/assertion/unknown 候选）** | **已关闭（attempt 6）** | 离线纯解析：仅 `argparse/json/re/sys/pathlib`，无 `subprocess`/`exec`/`unittest.main`，不跑测试；未被 `verify.py` 或任何门禁导入（仅自身与其测试引用），不改变判定。classification 顺序已改为：env:platform → env:dependency → gate → sandbox（需 `sandbox-exec` 或 `not verified`+sandbox 测试/帧）→ **AssertionError 帧判定先于通用 env 关键词** → PermissionError → 二进制错误（shell/docker/git/codegraph）→ blob 兜底 → 帧/unknown。本轮探针：`AssertionError: response not verified`/`: docker tag missing`（scripts 帧）→ `code-candidate`；真实 sandbox FAIL → `env:sandbox`；缺失 `'git'` → `env:git`；普通断言（tests 帧）→ `test-candidate`。新增 `test_assertion_mentioning_env_word_stays_code`；分类器 6/6 OK；对真实 `full-regression.txt` 仍得 1 块 `env:sandbox`。 |
| **attempt 5 A11：SIGKILL 专项测试对无 `SIGKILL` 平台加守卫** | **已收** | `tests/test_fault_injection.py:194` `@unittest.skipUnless(hasattr(signal, "SIGKILL"), ...)`，`import signal` 在模块顶部；本机（macOS，有 SIGKILL）`tests.test_fault_injection` → `Ran 7 / OK`，未被跳过。 |
| **attempt 5 A12：`evidence/test-results.md` 源版本元数据由 `26ad2f9` 更正为 `e168234`** | **已收** | 第 3 行现为 `基于 e168234`；第 52 行 `26ad2f9` 仅作为"同一既存失败在旧基线 worktree 复现"的对照，非陈旧元数据。 |

本轮独立复跑（实际输出）：
- `python3 -m unittest tests.test_fault_injection tests.test_workflow_runtime` → `Ran 37 tests in 9.383s / OK`。
- `python3 -m unittest tests.test_fault_injection.ResumeTests.test_os_sigkill_after_candidate_then_resume_without_model -v` → `Ran 1 test in 1.312s / OK`。
- `python3 -m unittest tests.test_final_hardening` → `Ran 35 tests in 0.490s / OK`。
- `python3 -m unittest tests.test_classify_unittest_errors -v` → 6/6 `ok`，`Ran 6 / OK`。
- `python3 -m unittest tests.test_trusted_evidence_and_legacy tests.test_code_assets tests.test_final_hardening tests.test_codebase_aware_gate` → `Ran 111 tests in 3.833s / OK`。
- `python3 -m unittest tests.test_fault_injection` → `Ran 7 tests in 3.473s / OK`（SIGKILL 用例在有 SIGKILL 的本机实跑、未跳过）。
- `python3 -m unittest tests.test_final_hardening.AuditEvidenceTests.test_file_lock_fallback_without_fcntl -v` → `ok` / `Ran 1 / OK`。

`_prune_stale` 安全性独立探针（临时 git 仓库，未改仓库文件）：

| 场景 | 结果 |
|------|------|
| 存在 `c1/T01` 与 `c1-x/T01` 两个 worktree，执行 `Worktree(repo,"c1","T01")._prune_stale()` | `c1/T01` 被清、`c1-x/T01` **保留**（不误删同前缀 change） |
| 存在 `c1/T01` 与 `c1/T010`，执行 `T01` 的 prune | `T01` 被清、`T010` **保留**（尾随 `-` 使零填充 task id 不互相命中） |
| 主 target worktree + `c1/T02`，执行 `T02` 的 prune | target **保留**、`T02` 被清；`git worktree list` 仅剩 target |
| `git -C self.target worktree list` 作用域 | 只列该 repo 的 worktree，天然不触及**其他 target** |

全量与环境记录（提交方提供，本审查未重跑全量，仅引用）：`test-results.md` → 533 / 527 / 1（已知 sandbox 环境项，基线 worktree 同失败）/ 5 / errors=0；`supplementary-error-triage.md` 对用户报告的 18 errors 判为 **NOT_EVALUATED** 并给出可复现的环境差异矩阵（git 不在 PATH、无 `.git`、Python 3.9 等），未把环境问题误记为产品缺陷；`error-classifier-nogit.txt`（36 块）与 `error-classifier-full.txt`（1 块 sandbox）为分类器对上述日志的离线演示输出。

**结论**：attempt-4 的 A8（SIGKILL 陈旧 worktree 恢复）与 A9（audit 导入期 fcntl 可移植性）均已闭环；attempt-5 的 A11（SIGKILL 平台守卫）与 A12（证据元数据）已收；attempt-6 关闭 A10（离线分类器 `AssertionError` 帧判定前移，env 分支需二进制异常或 sandbox 信号；6/6 OK）。`_prune_stale` 在本轮安全探针下不误删其他 task/change/target，`audit.file_lock` 在 POSIX 行为不变。无剩余阻断缺陷。

## Standards

无配置的存在性硬违规（仓库无 lint 门禁文件；`ruff` 未安装，不以外部规则断言"违反"）。判断项（advisory，均已登记保留理由与触发条件，不阻断）：

- **重复代码（坏味道 #1）**：`code_assets.py` 与 `capabilities.py` 各自实现 `_canon`/`_key_id`/签名/`_load_key` 同类原语（信任域不同；触发条件 = 第三个使用方）。
- **过长函数 / 高复杂度**：`_text_evidence`、`_compare_stored_search` 偏长（规则密集、逐行断言）。
- **死代码**：`_reuse_evidence` 无调用点，作为 backward-compatible 视图保留。
- **宽泛异常吞并**：入口接线 `except Exception ... # noqa: BLE001` 实现 fail-closed，消息保留异常类型。
- **新增恢复代码质量**：`_prune_stale` 用 `entries` 解析 `--porcelain`、失败静默（`capture_output`）并以 `shutil.rmtree(..., ignore_errors=True)` 兜底；`git worktree remove` 与 `rmtree` 组合可能重复但幂等。无硬违规。
- **未闭合文件句柄（既有）**：`flow_gate.py:476` / `verify.py:5792` 旧 `open(...).read()` 仍触发 `ResourceWarning`，非本次引入、未加重。

### 本轴未覆盖

- **正确性缺陷**不由 Standards 轴判定；本流水线中该类**无归属角色**（规约集登记的已知空白），不可据本轴推断正确性。
- **安全专项测试 / 渗透测试**不由本轴判定，且**不被** Architecture & Risk 的架构级检查替代。
- **性能退化**不由本轴判定；唯一通道是性能基准支援角色（只出证据、不评判）。

## Spec

逐条核对 `specs/trusted-evidence-and-reuse-precision/spec.md`：

- **R1（VM-R1-1..9）**：签名记录 + `query_id` 回读 + 指纹/哈希/绑定/change-task 校验；损坏记录（含非对象 `signature`）`ok=False` 不抛。三入口可达。**通过。**
- **R2（VM-R2-1..6）**：仓库级签名登记 + 按 change/工作区/能力子集授权；"不可验证登记"与"密钥不可读"两类降级均保持强制能力启用、`verify_registry`/`legacy_ctl` JSON。**通过。**
- **R3（VM-R3-1..4）**：`ast` + 保守语法；声明优先拒绝、弱引用/歧义转人工复核；正反样本齐备。**通过。**
- **R4（VM-R4-1..2）**：三入口统一可信校验；能力解析单一 `capabilities.resolve`。**本轮新增的 `_prune_stale` 属"恢复命令"路径的可靠性加固**：它只清理本 task 的陈旧 worktree，不改变预算/审批/审计/隔离语义，符合 R4"恢复与校验命令一致、既有机制行为不回退"。另有 `scripts/wf/audit.py` 的可移植性修复（`import fcntl` 降级为可选，POSIX 加锁行为逐调用等价），仅消除 Windows 导入期失败，不改审批/审计语义。`verify.py` 删除旧"全空命中即 FAIL"捷径为语义正确且已有样本覆盖。**通过。**
- **scope creep**：`workflow_ctl.py` 的 `_prune_stale` 由 FH12 OS-kill 实证驱动（`evidence/fh12-os-kill-summary.md`），属恢复路径的必要修复，非范围外功能；`scripts/classify_unittest_errors.py` 为**离线辅助诊断**（未接入 `verify.py`/任何门禁，不改变 R1–R4 判定，也不改变既有预算/审批/审计/隔离语义），其输出仅作人工分类参考；证据文件为补充取证，不改变规约集。未发现无关改动。

### 追踪链核对

> 权威 = `evidence/requirement-trace.md`；机械核 = `python3 scripts/verify.py trace`（advisory）。

| 链路 | 结论 | 证据 / 缺口 |
|------|------|-------------|
| INT → REQ | pass | §0 将 INT-1 映射 REQ-T1..T4（4 行，mapped）。 |
| REQ → design / ADR / selection | pass | 每条 REQ 指向 design §4/§5 与 `selection-matrix`；`architecture-fitness.md` §4 不新增 ADR。 |
| REQ → task → AS / 测试 | pass | AS 列精确 ID（attempt 3 已清全角括号粘连）；本轮 `verify.py trace` 对本 change 无孤儿 AS。 |
| 测试证据 → REQ | pass | 定向（本轮）110/OK 与 37/OK、SIGKILL 单测 1/OK；`test-results.md` 更新为 526/520/1/5；`supplementary-error-triage.md` 将不可复现的 18 errors 如实登记为 NOT_EVALUATED，未冒充通过。 |

### 本轴未覆盖

- **编码规范与坏味道**不由 Spec 轴判定；通道为三轴中的 Standards 轴。
- **正确性缺陷**不由本轴判定，本流水线中**无归属角色**（已知空白）；本轴只判"是否满足已写规约"。
- **安全专项测试 / 渗透测试**不由本轴判定，也不被任何架构级检查替代；未定义具体角色时属已知空白。
- **性能退化**判定不由本轴承担；唯一通道是性能基准支援角色（只出证据、不评判）。

## Architecture & Risk

> 已引用同 change 的 `architecture-fitness.md`（约束 C1–C4 / QAS-1..4 / Seam S1–S3 / ADR-0004/0005/0007）与 `evidence/fh12-os-kill-summary.md`。

### architecture-fitness 引用

| 项 | 结论 | 证据指针 / N/A 理由 |
|----|------|---------------------|
| 适应度表存在或合法 N/A | pass（存在） | `architecture-fitness.md` §1–§4 齐备。 |
| 高优 QAS fitness | pass | QAS-1..4 命令可跑（本轮定向 110/OK、37/OK）；QAS-2 覆盖不可验证登记与不可读密钥两类降级。 |
| Seam 影响面 | pass | S1/S2/S3 触发。**CodeGraph 现状 = 可用**（`evidence/fh10-codegraph.txt`：`codegraph_status=OK / hits=20 / version=1.6.4 / pin_match=True`；`codegraph status` = 1.6.4，pin_match=True），Phase 2/4 已注入 9 层上下文。早前 DEGRADED（未授权）期间以 `rg` 兜底并落 `evidence/structure-impact.txt` 的结论**保留为历史证据**，当前不再是唯一依据；`workflow_ctl:242` 调用 `verify_applied`。本轮新增的 `Worktree` 属恢复 seam，仅清理本 task worktree。 |
| ADR 一致性 | pass | ADR-0004/0005/0007 一致，不新增 ADR；未新增机制术语、未改派发/决策语义。 |

### Finding

| # | 类别 | 位置 | 发现 | 依据（ADR/design/QAS/architecture-fitness） | 建议 |
|---|------|------|------|------------------------|------|
| A1 | 失败模式 | `capabilities.py:181-185` | 非对象 `signature` 抛异常。**已关闭**。 | R2 / VM-R2-4 | 无。 |
| A2 | 失败模式 | `code_assets.py:531-546` | 存储非对象 `signature` 抛异常。**已关闭**。 | R1 / AS-T1-8 | 无。 |
| A3 | 失败模式 | `code_assets.py:501-509` | 只读目标密钥创建 `PermissionError`。**已关闭**。 | design §6 | 无。 |
| A7 | 失败模式 | `capabilities.py:233/:279/:313` | 登记密钥读取失败抛 `PermissionError`。**已关闭（attempt 3）**。 | R2 / VM-R2-4 | 无。 |
| **A8** | **失败模式 / 隔离（恢复路径）** | `scripts/workflow_ctl.py:135-168` | `SIGKILL` 绕过 `cleanup()`，旧 worktree 仍占用 `refs/heads/openspec/<change>/<task>`，恢复报 "already used by worktree"。**已关闭（attempt 4）**：`_prune_stale` 在 `worktree add` 前只清理本 task 精确分支/路径前缀的 worktree 并 `prune`。安全探针证明不误删 `c1-x/T01`、`T010` 或主 target。 | design §6（失败模式）；R4（恢复命令一致）；`fh12-os-kill-summary.md`。 | 无阻断。可选加固：把"路径前缀"兜底限定为 `branch` 缺失的条目，并对 `change`/`task_id` 两侧加边界匹配，以消除"名称内嵌 `-<change>-<task>-`"的极端碰撞（见 limitations）。 |
| **A9** | **可移植性 / 边界** | `scripts/wf/audit.py:12-21,72-95` | 顶层 `import fcntl` 在 Windows 为导入期失败（整个 audit/控制器不可用），非运行时可控。**已关闭（attempt 4）**：`fcntl` 改为 `try/except ImportError → None`；`file_lock` POSIX 仍 `flock(LOCK_EX/LOCK_UN)`（逐调用等价），Windows 回退 `msvcrt.locking`，其余平台降级为文档化 best-effort（不锁、不抛），`locked` 状态保证 finally 不误调用 `None.flock`。测试 `test_file_lock_fallback_without_fcntl` 通过（35 OK）。 | spec R4（既有行为不回退）；`evidence/supplementary-error-triage.md`（环境差异矩阵）；可移植性。 | 无阻断。建议后续在 Windows CI 上补测 `msvcrt` 分支（本机无法覆盖，已标 `# pragma: no cover - Windows`）。 |
| **A10** | **辅助诊断质量** | `scripts/classify_unittest_errors.py:79-133` | 分类器为**离线、纯解析、未被任何门禁/`verify.py` 导入、不改变判定**（无 `subprocess`/`exec`，仅自身与其测试引用）。attempt 5 曾存在"断言消息含 env 关键词被降级为 env"的误报。**已关闭（attempt 6）**：`AssertionError` 的帧判定前移到通用 env 关键词之前，且通用 env 分支现要求 `binary_error`（`FileNotFoundError`/`CalledProcessError`/`OSError`）或明确的 sandbox 测试/帧信号。本轮探针：`AssertionError: response not verified` 与 `: docker tag missing`（scripts 帧）→ `code-candidate`；真实 sandbox FAIL → `env:sandbox`；缺失 `'git'` → `env:git`；普通断言（tests 帧）→ `test-candidate`。新增 `test_assertion_mentioning_env_word_stays_code`；6/6 OK；对真实 `full-regression.txt` 仍为 1 块 `env:sandbox`。 | 辅助工具契约；无 spec 强制；不改变 verdict。 | 已关闭。残余（advisory）：`OSError`/`CalledProcessError` 等二进制异常若消息含 `git`/`docker` 仍归 env（合理但非绝对）；`env:git` 建议文案仍含"do not count as product defect"，可改为"确认后再降级"。 |
| **A11** | **可移植性 / 证据元数据** | `tests/test_fault_injection.py:194`、`evidence/test-results.md:3` | SIGKILL 专项测试加 `@unittest.skipUnless(hasattr(signal,"SIGKILL"), ...)`（无 SIGKILL 平台跳过、有则实跑；本机 `tests.test_fault_injection` → 7/OK 未跳过）；`test-results.md` 源版本由 `26ad2f9` 更正为 `e168234`（第 52 行 `26ad2f9` 仅作既存失败基线对照）。**已收。** | 跨平台健壮性 / 证据诚实。 | 无。 |
| A4 | 复杂度 / 行为变更（advisory） | `capabilities.py:364-371` | `is_current_profile` 按登记子集收紧，已补测。 | R2/R4 | 保留。 |
| A5 | 复杂度 / 重复（advisory） | 两模块 | HMAC/canon/key 原语双份。 | 可维护性 | 保留（触发条件 = 第三个使用方）。 |
| A6 | 数据所有权 / 容量（advisory） | `code_assets.py:422-428` | 证据存储只追加无轮转。 | 可运维性 | 保留（触发条件 = >10 MiB）。 |

### 逐项 N/A

| 项 | 结论 | 理由 |
|----|------|------|
| ADR 一致性 | 已核（pass） | `architecture-fitness.md` §4：ADR-0004/0005/0007 一致，未新增 ADR。 |
| 边界与耦合 | 已核（pass） | 三 seam 在既有 `wf` 包内；恢复 seam 仅本 task worktree；未跨进程/网络。 |
| 数据所有权 | 已核（pass，A6 advisory） | 本地文件受项目/工作区绑定；同机可读密钥剩余风险已登记。 |
| 跨端契约 | N/A | design §7：无跨端契约，仅仓库内 Python 模块契约。 |
| 性能 | N/A | 无性能 QAS；性能判定不属本轴。 |

### 隔离状态

- 独立 sub-agent：是（未参与实现的独立 Phase 4 reviewer context；本轮为第 4 次复查）。
- 只读工具：是（仅读取文件、运行定向测试与临时 git 仓库安全探针，未修改实现/测试/台账）。
- 未隔离时不得宣称独立验证：本报告为独立验证，不适用降级声明。

### 本轴未覆盖

- **正确性缺陷**不由本轴判定；本流水线中该类**无归属角色**（已知空白）。
- **安全专项测试 / 渗透测试**：本轴仅做架构级安全检查，**不替代**安全专项测试或渗透测试。
- **编码规范与坏味道**通道为 Standards 轴；**规约符合度 / scope creep** 通道为 Spec 轴。
- **性能退化判定**不由本轴承担；唯一通道是性能基准支援角色（只出证据、不评判）。

## 代码质量度量

> 本 change 无 `evidence/quality-metrics`，仓库根级亦无；按规则写 **N/A + 理由**，不虚构结果。

| 度量 | 结论 | 证据指针 / N/A 理由 |
|------|------|---------------------|
| lint | N/A | 仓库无 lint 配置，`ruff` 未安装；不以未声明规则断言违规。 |
| 复杂度 | N/A | 无复杂度工具输出；人工观察见 Standards（已登记保留理由）。 |
| 重复率 | N/A | 无重复率工具；人工观察见 A5。 |
| 公共 API 文档 | N/A | 无文档覆盖工具；新增公共函数均有 docstring。 |
| 依赖/安全 | N/A | 未新增第三方依赖（标准库 `ast/hmac/secrets/fcntl/shutil/subprocess`）；安全视角见 Architecture 与 `security-analysis.md`。 |

## Operations Readiness

| 项 | 结论 | 证据 / 理由 |
|----|------|-------------|
| Rollout | pass | 当前 profile 无行为变化；自声明 legacy 一律被拒（registry 空）；历史 change 需 `legacy_ctl add` 精确登记。`_prune_stale` 只在恢复时清理本 task 陈旧 worktree，不影响正常运行。 |
| Rollback | pass | design §9：恢复旧代码即可；新增文件被旧代码忽略；`_prune_stale` 只删本 task 的陈旧 worktree，不删分支/提交。 |
| Observability | pass | 拒绝原因可读；不可验证登记/不可读密钥时 `verify_registry`/`legacy_ctl verify` 输出 JSON（exit=1）不 traceback；FH12 记录了 OS-kill 恢复断言。 |
| Capacity | partial（A6 advisory） | 证据存储只追加无轮转（>10 MiB 触发轮转）。 |
| Failure modes | pass | 缺失/损坏/不可读密钥、非对象签名、只读目标、OS 级 `SIGKILL` 后恢复均 fail-closed/可恢复；审计锁在无 `fcntl` 平台不再导入期崩溃；A1/A2/A3/A7/A8/A9 全部关闭。 |
| Runbook | partial（advisory） | `legacy_ctl.py` docstring + `security-analysis.md` + `defect-closure-report.md` + `fh12-os-kill-summary.md` 提供用法/信任边界/恢复说明；缺密钥轮换专门 runbook（后续可补）。 |

## limitations

- 本结论基于本轮实际复跑的定向测试（110/OK、37/OK、SIGKILL 单测 1/OK）与独立安全探针；**未**由本审查重跑全量回归（引用提交方 526/1/5/errors=0 与 `verify.py all` PASS=43 记录）。
- `_prune_stale` 的"路径前缀"兜底为 OR 条件：对**极端命名**（如 change 名内嵌 `-<task>-` 片段）存在理论碰撞；零填充 task id（T01 与 T010）与常规 change 名（c1 与 c1-x）已实测不误删。属 advisory，可在后续把路径兜底限定为 `branch` 缺失条目并加边界。
- `evidence/test-results.md` 源版本已更正为 `e168234`（第 52 行 `26ad2f9` 仅作既存失败基线对照）；此前 attempt-4 记录的"头部仍写 26ad2f9"已关闭。
- 离线分类器（A10）为辅助诊断，非门禁输入；attempt-5 的"断言消息含 env 关键词被降级"误报已在 attempt 6 修复（`AssertionError` 帧判定前移，env 分支需二进制异常或 sandbox 信号）。残余 advisory：`OSError`/`CalledProcessError` 消息含 `git`/`docker` 仍归 env；`env:git` 文案可改"确认后再降级"。
- `supplementary-error-triage.md` 将用户报告的 18 errors 判为 NOT_EVALUATED（未提供原始 `ERROR:` 行，无法逐项分类）；如实登记，未冒充通过。
- `scripts/wf/audit.py` 的 `msvcrt`（Windows）分支在 macOS 上无法实跑（已标 `# pragma: no cover - Windows`）；有测试覆盖的是"无 fcntl 的 best-effort"分支与 POSIX 原路径（既有审计测试），POSIX 行为逐调用未变。
- 同机同权限可读取本地 HMAC 密钥并自行签名/登记属已知剩余风险，未密码学消除。
- `tasks.md` T06 声明的 `qc-report.md` 仍未出现在 change 目录（Phase 2 产物缺口，非本轴判定）。
- A5/A6/Runbook 为已登记 advisory（保留理由 + 触发条件），不阻断本次结论。

## 结论声明

本结论只对上述覆盖范围成立；`pass` 不等于"代码没有问题"。本次三轴在覆盖范围内成立：首轮 A1/A2/A3、attempt 2 的 A7、attempt 4 的 A8/A9、attempt 5 的 A11（SIGKILL 平台守卫）与 A12（证据元数据）均已闭环；attempt 6 关闭 A10（离线分类器断言误降级：`AssertionError` 帧判定前移，通用 env 分支需二进制异常或 sandbox 信号；实测 docker/git 关键词不再降级，真实 sandbox/缺失 git 仍正确分类，6/6 测试 OK）。`_prune_stale` 经独立安全探针验证不误删其他 task/change/target，`audit.file_lock` POSIX 行为不变。advisory 项（重复原语、存储增长、密钥轮换 runbook、极端命名兜底、Windows 分支未实跑、分类器残余二进制异常措辞）已如实登记，不阻断。CodeGraph 现状为可用（1.6.4，pin_match=True，Phase 2/4 codegraph_status=OK/20 hits）；早前 DEGRADED 的 `rg` 兜底结论保留为历史证据。
