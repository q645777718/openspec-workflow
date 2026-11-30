# Review Report: trusted-evidence-and-reuse-precision

**Change**: `trusted-evidence-and-reuse-precision`
**Fixed point**: `26ad2f9 + working tree (uncommitted)`
**审核范围**: `git diff HEAD -- scripts/wf/code_assets.py scripts/wf/capabilities.py scripts/flow_gate.py scripts/verify.py tests/test_final_hardening.py tests/test_codebase_aware_gate.py tests/test_flow_integration.py tests/test_workflow_runtime.py tests/test_context_governance.py tests/test_fault_injection.py tests/test_decision_wiring.py tests/test_cline_runtime.py docs/testing/evidence/risk-profile-demo/.openspec.yaml docs/testing/evidence/task-graph-demo/.openspec.yaml`；新增未跟踪文件（直接读取）：`scripts/legacy_ctl.py`、`tests/test_trusted_evidence_and_legacy.py`、`tests/_legacy_fixture.py`、`openspec/legacy-registry.json`
**结论**: `pass`
**返工模式**：`—`
**attempt**: `3`
**被审产物集**: `scripts/wf/code_assets.py`、`scripts/wf/capabilities.py`、`scripts/legacy_ctl.py`、`scripts/flow_gate.py`、`scripts/verify.py`、`openspec/legacy-registry.json`、`tests/test_trusted_evidence_and_legacy.py`、`tests/_legacy_fixture.py`、`tests/test_final_hardening.py`、`tests/test_codebase_aware_gate.py`、`tests/test_flow_integration.py`、`tests/test_workflow_runtime.py`、`tests/test_context_governance.py`、`tests/test_fault_injection.py`、`tests/test_decision_wiring.py`、`tests/test_cline_runtime.py`、`docs/testing/evidence/risk-profile-demo/.openspec.yaml`、`docs/testing/evidence/task-graph-demo/.openspec.yaml`

## 复核记录（attempt 3）

| 轮次项 | 状态 | 本轮证据 |
|--------|------|----------|
| 首轮 A1 `capabilities._verify_entry` 非对象 `signature` 抛 `AttributeError` | 已关闭（attempt 2 确认，保持） | 类型守卫保留；探针三形态 `enabled=True`/`verify_registry ok=False`/`legacy_ctl` JSON。 |
| 首轮 A2 `code_assets` 存储非对象 `signature` 抛异常 | 已关闭（attempt 2 确认，保持） | 探针 `verify_search_evidence`/`verify_applied` 均 `ok=False` 不抛。 |
| 首轮 A3 只读目标密钥创建抛 `OSError` + 误导 pragma | 已关闭（attempt 2 确认，保持） | `record_search` `store_error` fail-closed；真实只读目标探针不抛。 |
| attempt 2 A7 登记密钥**读取失败**抛 `PermissionError`，违反 R2「密钥不可用 ⇒ 全启用」 | **已关闭（本轮独立复核）** | 代码：`capabilities._legacy_authorization`（`capabilities.py:233`）与 `verify_registry`（`:313`）均 `except (OSError, ValueError) as exc` 降级为"key unavailable"；`register_legacy`（`:279`）包装 key 载入并抛 `ValueError`。探针：`registry.key` `chmod 000` ⇒ 四项强制能力全 `True`，`verify_registry ok=False problem="registry key unavailable (PermissionError)"`，`legacy_ctl verify` exit=1、输出 JSON、无 traceback；`OPENSPEC_LEGACY_HMAC_KEY_FILE` 指向 `chmod 000` 文件 ⇒ 同上；`register_legacy` 遇不可读密钥 ⇒ `ValueError: registry key unavailable (PermissionError)`。新增 `test_unreadable_registry_key_enforces_and_cli_stays_json`、`test_unreadable_env_key_file_enforces`、`test_register_with_unreadable_key_returns_value_error`。 |
| attempt 2 advisory：`verify.py trace` 4 个孤儿 AS（全角括号紧贴 ID） | **已修复** | `requirement-trace.md` AS 列已改为精确 ID（`AS-T1-1` 等，无全角括号粘连）；本轮 `python3 scripts/verify.py trace` 对本 change **无孤儿 AS** 报错。 |

本轮定向复跑（实际输出）：`python3 -m unittest tests.test_trusted_evidence_and_legacy tests.test_code_assets tests.test_final_hardening tests.test_codebase_aware_gate` → `Ran 110 tests in 3.885s / OK`。

全量与环境记录（由提交方提供，本审查未重跑全量，仅引用）：`python3 -m unittest discover -s tests -p 'test_*.py'` → 525 / failures=1（已知 sandbox 环境项，基线 worktree 同失败）/ skipped=5 / exit 1；`OPENSPEC_REQUIREMENT_HMAC_KEY_FILE=.flow/req-hmac.key python3 scripts/verify.py all` → PASS=43 FAIL=0 SKIP=2 / exit 0。

**结论**：attempt-2 的阻断项 A7 已闭环，无剩余阻断缺陷。

## Standards

无配置的存在性硬违规（仓库无 `pyproject.toml` / `setup.cfg` / `tox.ini` / `.flake8` 的 lint 门禁；`ruff` 未安装，不以外部规则断言"违反"）。以下为判断项（advisory，均已登记保留理由与触发条件，不阻断）：

- **重复代码（坏味道 #1）**：`code_assets.py` 与 `capabilities.py` 各自实现 `_canon`/`_key_id`/签名/`_load_key` 同类原语。登记为保留项（信任域不同，合并会扩大耦合；触发条件 = 出现第三个使用方）。
- **过长函数 / 高复杂度**：`_text_evidence`、`_compare_stored_search` 偏长，规则密集、逐行断言；保留并登记抽取触发条件。
- **死代码**：`_reuse_evidence` 无调用点，作为 backward-compatible 视图保留。
- **宽泛异常吞并**：入口接线 `except Exception ... # noqa: BLE001` 实现 fail-closed，消息保留异常类型，方向正确。
- **测试质量**：`test_read_only_key_creation_fails_closed` 以 `patch.object` 模拟 OSError，但 attempt 2/3 我已用真实 `chmod 0555` 目标与 `chmod 000` 密钥独立验证同一分支，结论一致；本轮新增的不可读密钥样本亦为真实文件权限。
- **未闭合文件句柄（既有问题，非本次引入）**：定向运行仍见 `ResourceWarning`，来自 `flow_gate.py:476` / `verify.py:5792` 旧 `open(...).read()`；新增代码未加重。

### 本轴未覆盖

- **正确性缺陷**不由 Standards 轴判定；本流水线中该类**无归属角色**（属规约集登记的已知空白），不可据本轴结论推断正确性。
- **安全专项测试 / 渗透测试**不由本轴判定，且**不被** Architecture & Risk 的架构级检查替代；本轴仅覆盖编码规范与坏味道。
- **性能退化**不由本轴判定；如需性能证据，唯一通道是性能基准支援角色（只出证据、不评判）。

## Spec

逐条核对 `specs/trusted-evidence-and-reuse-precision/spec.md`：

- **R1 可信查询证据（VM-R1-1..9）**：执行层签名记录 + `query_id` 回读 + 指纹/哈希/绑定/change/task 校验已实现；记录损坏（含非对象 `signature`）返回 `ok=False` 而非抛出。三入口（`workflow_ctl`、`flow_gate`、`verify.py`）可达，控制器入口有真实反向样本。**通过。**
- **R2 可信历史兼容授权（VM-R2-1..6）**：仓库级签名登记 + 按 change/工作区/能力子集授权；`signature` 非对象与**密钥不可读**两种"不可验证"形态均降级为"强制能力全部保持启用"，`verify_registry`/`legacy_ctl verify` 输出 JSON 而不 traceback。**通过。**
- **R3 可解释引用证据（VM-R3-1..4）**：Python `ast` + 保守语法；声明优先拒绝、弱引用/歧义转人工复核；正反样本齐备。**通过。**
- **R4 入口一致与行为不回退（VM-R4-1..2）**：三入口统一可信校验；能力解析单一 `capabilities.resolve`；`is_current_profile` 按登记子集收紧已补测试并在 trace/设计明示；`verify.py` 删除旧"全空命中即 FAIL"捷径属语义正确的行为变更且有正/反向样本。**通过。**
- **scope creep 检查**：仅两个测试夹具 `.openspec.yaml` 增 `decision_gate: false`（保留夹具既有语义所需）+ `requirement-trace.md` 证据修正；未发现无关改动。

### 追踪链核对

> 权威 = `evidence/requirement-trace.md`；机械核 = `python3 scripts/verify.py trace`（advisory）。

| 链路 | 结论 | 证据 / 缺口 |
|------|------|-------------|
| INT → REQ | pass | §0 将 INT-1 映射到 REQ-T1..T4（4 行，mapped）。 |
| REQ → design / ADR / selection | pass | 每条 REQ 指向 design §4/§5 与 `selection-matrix`；`architecture-fitness.md` §4 声明不新增 ADR。 |
| REQ → task → AS / 测试 | pass | AS 列已改为精确 ID（无全角括号粘连）；本轮 `verify.py trace` 对本 change 无孤儿 AS 报错。 |
| 测试证据 → REQ | pass | 定向 110 / OK；`test-results.md` 已更新为 525/1/5 与 110 定向（提交方记录，本轮实际复跑 110）；各 AS 映射到具体测试，含不可读密钥三样本。 |

### 本轴未覆盖

- **编码规范与坏味道**不由 Spec 轴判定；通道为三轴中的 Standards 轴。
- **正确性缺陷**不由本轴判定，本流水线中**无归属角色**（已知空白）；本轴只判"是否满足已写规约"。
- **安全专项测试 / 渗透测试**不由本轴判定，也不被任何架构级检查替代；本流水线未定义具体角色时属已知空白，**不得**以三轴"看起来审过"替代。
- **性能退化**判定不由本轴承担；唯一通道是性能基准支援角色（只出证据、不评判）。

## Architecture & Risk

> 首轮 advisory：给出结论与证据，不把判断写成硬性违规。
> 已引用同 change 的 `architecture-fitness.md`（约束 C1–C4 / QAS-1..4 / Seam S1–S3 / ADR-0004/0005/0007）。

### architecture-fitness 引用

| 项 | 结论 | 证据指针 / N/A 理由 |
|----|------|---------------------|
| 适应度表存在或合法 N/A | pass（存在） | `architecture-fitness.md` §1–§4 齐备。 |
| 高优 QAS fitness | pass | §2 QAS-1..4 命令可跑（本轮定向 110 / OK）；QAS-2"授权可审计"现覆盖"不可验证登记"与"密钥不可读"两类降级。 |
| Seam 影响面 | pass | §3 S1/S2/S3 触发；CodeGraph 未授权 → 兜底 `rg` + `evidence/structure-impact.txt`，符合"不可用 ⇒ 兜底命令 + 实际输出 + 登记遗留风险"；`workflow_ctl:242` 调用 `verify_applied`，S3 无需改 `workflow_ctl` 即生效。 |
| ADR 一致性 | pass | §4：ADR-0004/0005/0007 一致，不新增 ADR；未新增机制术语、未改派发/决策语义。 |

### Finding

| # | 类别 | 位置 | 发现 | 依据（ADR/design/QAS/architecture-fitness） | 建议 |
|---|------|------|------|------------------------|------|
| A1 | 失败模式 / 边界 | `capabilities.py:181-185` | 非对象 `signature` 抛 `AttributeError`。**已关闭**（attempt 2）。 | spec R2 / VM-R2-4 / QAS-2 | 无。 |
| A2 | 失败模式 / 可运维性 | `code_assets.py:531-546` | 存储非对象 `signature` 抛异常。**已关闭**（attempt 2）。 | spec R1 / AS-T1-8 / design §6 | 无。 |
| A3 | 失败模式 / 可运维性 | `code_assets.py:501-509` | 只读目标 `PermissionError` + 误导 pragma。**已关闭**（attempt 2）。 | design §6 | 无。 |
| **A7** | **失败模式** | `capabilities.py:233`、`:313`、`:279` | 登记密钥读取失败（不可读 `registry.key` / 不可读 env `_FILE`）抛 `PermissionError`。**已关闭（attempt 3，本轮复核）**：两处解析路径降级为"key unavailable"、四项强制能力全启用；`register_legacy` 包装为 `ValueError`。 | spec R2 / VM-R2-4「密钥不可用 ⇒ 全启用」/ QAS-2 / design §6 | 无。 |
| A4 | 复杂度 / 行为变更（advisory） | `capabilities.py:364-371` | `is_current_profile` 按登记子集收紧。已补 `test_decision_gate_semantics_follow_registered_scope` 并明示。 | spec R2/R4 | 保留（已补测）。 |
| A5 | 复杂度 / 重复（advisory） | `code_assets.py`、`capabilities.py` | HMAC/canon/key 原语双份实现。 | 可维护性 | 保留（触发条件 = 第三个使用方）。 |
| A6 | 数据所有权 / 容量（advisory） | `code_assets.py:422-428` | 证据存储只追加无轮转。 | 可运维性 | 保留（触发条件 = 存储 > 10 MiB）。 |

### 逐项 N/A

| 项 | 结论 | 理由 |
|----|------|------|
| ADR 一致性 | 已核（pass） | `architecture-fitness.md` §4：ADR-0004/0005/0007 一致，未新增 ADR。 |
| 边界与耦合 | 已核（pass） | 三 seam 均在既有 `wf` 包内，未跨进程/网络；能力解析单入口收紧。 |
| 数据所有权 | 已核（pass，A6 advisory） | 新增本地文件受项目/工作区绑定；同机可读密钥的剩余风险已在 `security-analysis.md` 登记，未宣称消除。 |
| 跨端契约 | N/A | design §7：无 FE/BE、HTTP/MQ/事件跨端契约；仅仓库内 Python 模块契约。 |
| 性能 | N/A | 无性能 QAS；正则回溯在 128KiB 截断文本上，风险低，未做基准（性能判定不属本轴）。 |

### 隔离状态

- 独立 sub-agent：是（本报告由未参与实现的独立 Phase 4 reviewer context 产出；本轮为同一独立审查位第 3 次复查）。
- 只读工具：是（本轮仅读取文件、运行定向测试与临时目录探针，未修改实现/测试/台账）。
- 未隔离时不得宣称独立验证：本报告为独立验证，不适用降级声明。

### 本轴未覆盖

- **正确性缺陷**不由本轴判定；本流水线中该类**无归属角色**（已知空白，触发条件 = 为其设立角色的 change 被提出时）。
- **安全专项测试 / 渗透测试**：本轴仅做架构级安全检查（信任边界、fail-closed、数据所有权），**不替代**安全专项测试或渗透测试；后者不由三轴任何一轴承担。
- **编码规范与坏味道**通道为 Standards 轴；**规约符合度 / scope creep** 通道为 Spec 轴。
- **性能退化判定**不由本轴承担；唯一通道是性能基准支援角色（只出证据、不评判）。

## 代码质量度量

> 本 change 无 `evidence/quality-metrics`，仓库根级亦无 `quality-metrics` 文件；按规则写 **N/A + 理由**，不虚构结果。

| 度量 | 结论 | 证据指针 / N/A 理由 |
|------|------|---------------------|
| lint | N/A | 仓库无 lint 配置，`ruff` 未安装；不以未声明规则断言违规。 |
| 复杂度 | N/A | 无复杂度工具输出；人工观察见 Standards（已登记保留理由）。 |
| 重复率 | N/A | 无重复率工具；人工观察见 A5（已登记触发条件）。 |
| 公共 API 文档 | N/A | 无文档覆盖工具；新增公共函数均有 docstring。 |
| 依赖/安全 | N/A | 未新增第三方依赖（标准库 `ast/hmac/secrets/fcntl`）；安全视角见 Architecture 与 `evidence/security-analysis.md`。 |

## Operations Readiness

| 项 | 结论 | 证据 / 理由 |
|----|------|-------------|
| Rollout | pass | 对当前 profile 无行为变化；自声明 legacy 一律被拒（`openspec/legacy-registry.json` 无条目）；历史 change 需例外须 `legacy_ctl add` 精确登记。 |
| Rollback | pass | design §9：回滚只需恢复旧代码；新增 `.flow/code-assets/*` 与 `legacy-registry.json` 被旧代码忽略。 |
| Observability | pass | 拒绝原因可读；不可验证登记与不可读密钥时 `verify_registry`/`legacy_ctl verify` 输出 JSON（exit=1），不 traceback（本轮实测）。 |
| Capacity | partial（A6 advisory） | 证据存储只追加无轮转，长期无界（已登记 > 10 MiB 触发轮转）。 |
| Failure modes | pass | 缺失/损坏/不可读密钥、非对象签名、只读目标均 fail-closed；A1/A2/A3/A7 全部关闭。 |
| Runbook | partial（advisory） | `legacy_ctl.py` docstring + `security-analysis.md` + `defect-closure-report.md` 提供用法与信任边界；缺密钥轮换/丢失的专门 runbook（后续可补，不阻断）。 |

## limitations

- 本结论基于本轮实际复跑的定向测试（110 / OK）与独立探针；**未**由本审查重跑全量回归（引用提交方记录 525/1/5 与 `verify.py all` PASS=43 FAIL=0 SKIP=2，以及 `evidence/test-results.md`）。
- 全量回归的 1 项失败为已知 OS sandbox 环境项（基线 worktree 同失败），记为 NOT_EVALUATED（环境），未计入通过。
- 同机同权限者可读取本地 HMAC 密钥并自行签名/登记属已知剩余风险，未密码学消除（`security-analysis.md` 已登记，移交归档）。
- A5/A6/Runbook 为已登记 advisory（保留理由 + 触发条件），不阻断本次结论。
- `tasks.md` T06 声明的 `qc-report.md` 仍未出现在 change 目录（Phase 2 产物缺口，非本轴判定，登记待主 Agent 核对）。

## 结论声明

本结论只对上述覆盖范围成立；`pass` 不等于"代码没有问题"。本次三轴在覆盖范围内成立；首轮 A1/A2/A3 与 attempt 2 的 A7 均已闭环，advisory 项已登记且不阻断。`pass` 仅表示：编码规范/坏味道、规约符合度（R1–R4）、架构与风险（约束/QAS/Seam/ADR、失败模式 fail-closed）在本报告覆盖范围内未被发现阻断性问题。
