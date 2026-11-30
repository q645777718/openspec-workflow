# 独立验收报告（Independent Acceptance Report）

**Change**: `workflow-final-hardening-and-acceptance`
**验收 Agent 身份**: 独立验收 Agent，**全新上下文，未参与本 change 的开发/修复/自查**。
**权限边界**: 只读源码与证据，**未修改任何源码**；本报告是本 Agent 唯一写入的文件。
**验收时间**: 2026-11-30
**源码版本**: 工作区 = `66d909fe41bb`（HEAD）+ 本 change 未提交改动（`git status` 显示 M/新增文件）。
**口径**: PASS / FAIL / NOT_EVALUATED（三态互斥；NE 不转 PASS；不继承开发自述，无证据一律 NE）。

---

## 0. 独立结论（头条）

> **整体发布验收：FAIL（含 NOT_EVALUATED 项）** —— 不是 PASS。

理由（本 Agent 独立复核，非照抄开发结论）：

1. **已发现一处开发自述为“部分 PASS”的问题是实际可复现的门禁旁路**：`agent-mediated` 来源可批准 **L2** 人工决策并使 `DecisionGate.require_clear` 返回 `ok=True`（见 §2-F1）。这直接违反 R8/规格“代理伪造审批…被拒”与本 change 自己登记的信任模型“agent-mediated 不得批准 L2/L3”。故 **FH07 由“部分 PASS”独立下调为 FAIL**。
2. **三项关键能力缺环境**：FH09（真实用户 A–I）、FH10（CodeGraph 真实查询消费）、FH11（Cursor/Claude/Codex/Cline 宿主）均 **NOT_EVALUATED**。
3. **A01—A12 原始条款文本缺失**：只能凭开发提供的派生子表，无法逐条独立判定 ⇒ **NOT_EVALUATED**（§5）。
4. 同机同权限审批剩余风险如实存在，未消除（§6）。

其余缺陷修复（FH01–FH06、FH08、FH12、FH13）在**可复跑证据**范围内成立，但 FH04/FH05 另发现未经测试覆盖的旁路（§2-F2/F3），不改变“必需反向样本已通过”的判定，但属残余风险。

---

## 1. FH01—FH13 逐项结论（引用 `evidence/` 实际文件 + 本 Agent 实跑）

| 编号 | 项 | 独立结论 | 依据（实际文件 / 本 Agent 实跑） |
|------|----|---------|----------------------------------|
| FH01 | 金额/token 双预算 | **PASS** | `evidence/cost-governance-results.json`（exit 0/OK）；`evidence/defect-reproduction.json` 的 `BUG-01-cost` 记录修复前 `verify=true`；本 Agent 反向样本 RS2 → `(False, ['committed cost exceed budget'])`；正向 `test_cost_within_budget_passes` 通过 |
| FH02 | 空审计证据不得通过 | **PASS** | `evidence/negative-test-results.json`（exit 0/OK）；本 Agent RS1：空 run-dir → `exit=1 / status=NOT_STARTED / verified=False`；正向 `test_verify_command_reports_integrity`（`tests/test_workflow_runtime.py:446`）跑通 `cmd_run`→`verify` 退出 0 |
| FH03 | 新能力默认强制 | **PASS**（带残余旁路，见 §2-F4） | `evidence/mandatory-gate-results.json`（exit 0/OK）；`CapabilityPolicyTests` 8 项在 `tests.test_final_hardening` 中通过；`scripts/new_change.py:188-192` 默认写 `capability_profile: current-2026-11` |
| FH04 | 代码复用真实性 | **PASS**（必需反向样本成立；另有未覆盖假阳性，见 §2-F3） | `evidence/reuse-verification-results.json`（exit 0/OK）；本 Agent RS3：注释/字符串样本均 `ok=False`；但 `def 同名(` 被误判为 `method_call` 仍 `ok=True`（§2-F3） |
| FH05 | 复用查询证据 | **PASS**（必需反向样本成立；另有自证旁路，见 §2-F2） | `evidence/reuse-verification-results.json`；本 Agent RS4：`[{"executed":true},{"executed":true}]` → `ok=False`；但手工构造全字段 `trust="tool"` 的伪造记录可 `ok=True`（§2-F2） |
| FH06 | 需求对齐门禁不可关 | **PASS**（带残余旁路，见 §2-F4） | `evidence/mandatory-gate-results.json`；`RequirementGateTests` 2 项通过；`flow_gate._requirement_hardening` 对缺配置/显式 false 均返回 True |
| FH07 | 人工审批可信边界 | **FAIL**（本 Agent 下调；原开发记“部分 PASS”） | `evidence/host-interaction-results.json` 声明“agent-mediated 不得批准 L2/L3”，但代码 `templates/decision-matrix.json:17` 的 `L2_allowed` 含 `agent-mediated`；本 Agent 实跑：L2 决策经 `agent-mediated` 批准后 `require_clear` 返回 `ok=True`（§2-F1） |
| FH08 | 强制独立评审隔离 | **PASS** | `evidence/context-isolation-results.json`（exit 0/OK）；本 Agent RS5：`strategy_for(4, reviewer, explicit=ARTIFACT_ONLY)` → `Rejected`；真实 Phase 2/4 路径 `flow_gate._phase_project_context → GOV.assemble → strategy_for(phase=4)` 接线成立 |
| FH09 | 主动需求访谈（A–I） | **NOT_EVALUATED** | `evidence/requirement-interview-e2e.json`：`status=NOT_EVALUATED`（缺真实用户多轮场景）；`evidence/requirement-baseline.json` 有签名基线，但仅覆盖本次范围决定，不构成 A–I 证据 |
| FH10 | CodeGraph 全阶段消费 | **NOT_EVALUATED** | `.flow/codegraph-lifecycle.json`：`status=DEGRADED`（`codegraph consent absent`）；无真实查询消费证据 |
| FH11 | 全宿主人工决策接线 | **NOT_EVALUATED**（ZCode 单宿主部分 PASS） | `evidence/host-interaction-results.json`：仅 `zcode` PASS；`cursor/claude-code/openai-codex/cline` 全 `NOT_EVALUATED` |
| FH12 | 故障恢复与幂等 | **PASS**（含子项 NE） | `evidence/fault-recovery-results.json`（exit 0/OK）；`evidence/concurrency-analysis.md`；但 OS 级 `SIGKILL` 崩溃注入未执行 ⇒ 该子项 NE（`evidence/defect-closure-report.md` 第 19 行已如实登记） |
| FH13 | 正式回归 + 独立验收 | **PASS**（含 NE 项；归档原始输出陈旧，见 §2-F7） | 本 Agent 实跑全量：`Ran 459 tests / failures=1 / skipped=5`，唯一失败 `test_intent_sandbox` 经基线 worktree 复核为**既存环境项**；`evidence/test-results.md` 与本次实跑一致（459/453/1/5）；但 `evidence/regression-results.json` 记录的是 452 测试（陈旧） |

**FH 汇总**：PASS = FH01/02/03/04/05/06/08/12/13；FAIL = FH07；NOT_EVALUATED = FH09/10/11。

---

## 2. 源码审计发现（含绕过程序化门禁的路径）

> 下列均由本 Agent 读取 `scripts/` 实际源码并**独立实跑**，非引用开发自述。

### F1（高）`agent-mediated` 可批准 L2 决策，绕过审批门禁
- 位置：`templates/decision-matrix.json:17`（`L2_allowed` 含 `agent-mediated`）、`scripts/wf/decision/policy.py:140-145`（`trust_ok` 对该值返回 True）、`scripts/decision_ctl.py:39`（`source→agent-mediated` 映射）。
- 实跑（本 Agent）：提交 `plan_scope_change`（L2）→ 用 `source="agent-mediated", trust="agent-mediated"` 批准 → `broker.respond` 返回 `APPROVED`，`DecisionGate.require_clear(...)` 返回 `Verdict(ok=True, mode='enforced', ...)`。
- 影响：L2 类型包含 `plan_scope_change / architecture_selection / design_tradeoff / sdd_engineering_decision / expert_conflict / design_impl_deviation / test_strategy_change / high_risk_defect / unrecoverable_failure` 等**人工决策**，代理可自行批准。二者矛盾：`evidence/host-interaction-results.json` 的 `trust_model` 明确写“agent-mediated 不得批准 L2/L3”；现有测试 `tests/test_unified_decision.py:303` **只**验证了 L3 拒绝，未覆盖 L2。
- 结论：R8“代理伪造审批…被拒”在 L2 上不成立 ⇒ FH07 FAIL。

### F2（中）NEW 复用证据可“自证”，未绑定执行层
- 位置：`scripts/wf/code_assets.py:349` —— 判定为
  `if s.get("source") != "code_assets.record_search" and s.get("trust") not in ("tool","human_review")`。
  由于 `trust == "tool"` 使第二个操作数为 False，整个 `and` 为 False，**不报问题**。
- 实跑：手工构造两条“全字段齐全 + `trust="tool"` + `source="not-record_search"` + 64 位 `result_sha256` + 目标/指纹匹配”的伪造记录，`verify_applied(...NEW...)` 返回 `ok=True / reason='NEW evidence present'`，证明**无需真实 `record_search` 执行**即可通过 NEW 证据门。
- 影响：R6“必须引用真实查询记录，不得仅以执行标记作为证据”被弱化为“字段齐全即可”。现有测试 `test_new_with_only_executed_flag_is_rejected` 只覆盖空字段的 `{"executed":true}`，未覆盖此伪造形态。

### F3（中）复用校验将“同名函数定义”误判为复用
- 位置：`scripts/wf/code_assets.py:417` 的 `method_call` 分支 `(?<![\w.]){esc}\s*\(`。
- 实跑：候选文本 `def CurrencyFormatter(x): return x` 被识别为 `kinds=['method_call']`，`verify_applied` 返回 `ok=True`。
- 影响：R5/FH04“本地声明不算复用”只对 `class X {}` 形态成立；以函数/方法形式**重声明同名符号**即被当作真实复用，属假阳性。

### F4（中）强制能力可经“自声明 legacy”配置关闭
- 位置：`scripts/wf/capabilities.py:85-117`（`_legacy_valid` 只要 `profile=legacy` + 非空 `legacy_reason` + `legacy_source` 落在白名单前缀）；`scripts/flow_gate.py:320-328`（`_requirement_hardening` 直接吃 `capabilities.enabled`）。
- 实跑：change 写入 `capability_profile: legacy` + `legacy_source: docs/adr/0001-...md` + `legacy_reason: anything` + 四个强制能力全 `false` ⇒ `CAP.enabled` 四项全 False，且 `flow_gate._requirement_hardening` 返回 False（需求门禁被关闭）。
- 影响：白名单（`openspec/changes/archive/`、`docs/adr/`、`docs/testing/evidence/`）确实挡住了 `README.md`，但 change 作者仍可**自选**任一归档/ADR 路径 + 任意理由来关闭强制能力。这与 clarify“禁止通过配置关闭强制门禁”、R1/R7“普通配置不得覆盖/关闭”存在张力；虽经 Phase 4 审查（`review-report.md` B1）以白名单形式接受，但“强制”在 self-declared legacy 下仍可失效，属残余旁路。

### F5（低）能力字段解析为行级正则，存在误读面
- 位置：`scripts/wf/capabilities.py:28-32` `_field` 用 `^name\s*:\s*(...)$`（`re.M`）。
- 影响：嵌套/重复键或别名行可能被误取；当前模板下未触发，但解析器脆弱（`review-report.md` S3 已提及）。

### F6（低·流程）台账基线哈希可能陈旧
- 位置：`workpad.md` G4 三次门禁（attempt 1/2/3）baseline-hash 均为 `d7d53f18b826`，期间两次 `return` 后实现产物（`capabilities.py`/`tests`）确有修改。
- 影响：若被审产物集变化而 baseline 未重算，则 `reconcile` 的“一次字符串比较”会退化为假阴性。此点以归档台账为据，属流程观测，非源码缺陷（归档态不可复算已在 `Confusions` 登记）。

### F7（低·证据）归档原始回归输出陈旧
- `evidence/regression-results.json` 记 `Ran 452 tests`（exit 1）；`evidence/test-results.md` 与 `evidence/acceptance-matrix.md`（部分处）记 459/452 混用；`evidence/coverage-matrix.md` 将 REQ-FH13 标 `passing`，但其指向的 `regression-results.json` 退出码为 1。本 Agent 实跑为 459，与 `test-results.md` 一致，但与 `regression-results.json` 不一致，说明后者为较早快照，存在“证据与最终态不一致”的追溯缺口。

### 其它已核对且**未发现旁路**的接线
- `scripts/workflow_ctl.py:562-664` `_verify_run`：不存在目录→NOT_STARTED、`run.json` 缺失→NOT_STARTED、坏 JSON→INCOMPLETE、必需文件缺失/空→INCOMPLETE、审计链/证据哈希/账本校验并入 problems；`cmd_verify` 退出码 `0/1/2` 正确（RUNNING=2，其余非 VERIFIED=1）。
- `scripts/wf/audit.py` `CostLedger.verify`：令牌和金额均入校验；`budget=0` 视为不受限（约定）；幂等 keyset 防双记账。
- `scripts/wf/context_governance.py:70-99` 强制分支：`explicit`、`task.context_strategy` 非 FRESH_CONTEXT 时 `Rejected`；真实 Phase 2/4 经 `assemble()`（`flow_gate._phase_project_context`）走到该分支。
- `scripts/wf/code_assets.py` `record_search` 为执行层生成的带哈希/指纹记录；`analyze` 真实调用 3 策略。`verify_applied` 已接入 `workflow_ctl.py:242`。

---

## 3. 已执行命令 + 实际输出摘要

1. **定向 33 项**
   `python3 -m unittest tests.test_final_hardening`
   → `Ran 33 tests in 0.483s` / `OK` / **exit 0**。

2. **全量回归**
   `python3 -m unittest discover -s tests -p 'test_*.py'`
   → `Ran 459 tests in 50.847s` / `FAILED (failures=1, skipped=5)` / **exit 1**。
   - 通过 = 453（459 − 1 − 5）。
   - 唯一失败：`tests.test_intent_sandbox.SandboxExecTest.test_probe_blocks_absolute_and_relative_label_reads`，断言 `'NOT VERIFIED' != 'VERIFIED'`（本机 sandbox 读探测被拦）。
   - 5 跳过均为环境 opt-in：
     - `test_cline_real_sdk.RealModelTests`（3 项，需 `OPENSPEC_REAL_MODEL=1`）
     - `test_docker_isolation.IntegrationTests`（2 项，需 `OPENSPEC_DOCKER_TESTS=1`）

3. **基线复核（worktree 66d909fe41bb）**
   `git worktree add /tmp/wf-baseline-66d909f 66d909fe41bb`
   → `cd /tmp/wf-baseline-66d909f && python3 -m unittest tests.test_intent_sandbox`
   → `Ran 4 tests` / `FAILED (failures=1)`，**同一断言 `'NOT VERIFIED' != 'VERIFIED'`** ⇒ 确认该失败 **既存、非本 change 引入**。
   → `git worktree remove /tmp/wf-baseline-66d909f --force`（已删除，`git worktree list` 仅剩主工作树）。
   > 注：沙箱基线执行 shell 返回码显示为 `EXITCODE=0` 是 zsh 管道末命令码，实际 unittest 输出为 `FAILED (failures=1)`，以输出文本为准。

4. **反向样本抽查（本 Agent 独立脚本，非复用测试模块）**

   | 编号 | 场景 | 期望 | 实测 |
   |------|------|------|------|
   | RS1 | 空/不存在 run-dir `workflow_ctl verify` | 退出 1、非通过 | `exit=1, status=NOT_STARTED, verified=False` ✅ |
   | RS2 | 账本 budget_cost=1、committed=2 的 `verify` | False | `(False, ['committed cost exceed budget'])` ✅ |
   | RS3 | 注释/字符串冒充复用 | `ok=False` | 注释：`ok=False`；字符串：`ok=False` ✅ |
   | RS4 | NEW 仅 `executed=true` | 拒绝 | `ok=False`（缺字段 + 需两策略） ✅ |
   | RS5 | phase4 显式 `ARTIFACT_ONLY` | 拒绝 | `Rejected: explicit context strategy 'ARTIFACT_ONLY' cannot override mandatory FRESH_CONTEXT` ✅ |

5. **额外反向探针（本 Agent 新增，暴露 §2 旁路）**
   - `agent-mediated` 批准 L2 → `APPROVED`，`require_clear → ok=True`（F1）。
   - 全字段伪造 `trust="tool"` NEW → `ok=True`（F2）。
   - `def CurrencyFormatter(` → `ok=True, kinds=['method_call']`（F3）。
   - legacy 自声明关闭四能力 → 需求门禁 False（F4）。

---

## 4. 不继承开发自述：无证据即 NOT_EVALUATED 的断言

以下断言**本 Agent 无法独立复核**，一律标 **NOT_EVALUATED**，不因开发声称而转 PASS：

| 断言（开发自述） | 独立状态 | 原因 |
|------------------|---------|------|
| FH07 “真实 ZCode 弹窗批准”确实由真人点选 | NOT_EVALUATED | 证据 `host-interaction-results.json` 为开发记录的文本，`identity_verified=false`；本 Agent 无独立宿主会话可复现“真人点击”这一事件 |
| FH09 场景 A–I 需求访谈 | NOT_EVALUATED | `requirement-interview-e2e.json` 自述 NE |
| FH10 CodeGraph 真实查询被各阶段消费 | NOT_EVALUATED | 生命周期 DEGRADED，无真实 query 证据 |
| FH11 Cursor/Claude/Codex/Cline 宿主接线 | NOT_EVALUATED | 均未安装/未实测 |
| FH12 OS 级 `SIGKILL` 崩溃注入 | NOT_EVALUATED（子项） | 仅进程内异常注入 |
| A01—A12 逐条通过 | NOT_EVALUATED | 原始条款缺失（§5） |
| `evidence/defect-reproduction.json` 中“修复前”输出 | 采信为“修复前存在缺陷”的间接证据 | 本 Agent 无法回到修复前源码复跑；但“修复后反向样本失败”已由本 Agent 实跑独立确认 |

---

## 5. 明确声明：A01—A12 原文缺失

- 全仓检索 `A0x/A1x`：仓库**不存在** A01—A12 的**原始冻结条款文本**。唯一可定位的是一份**派生映射表** `docs/ext/cline-runtime.md` §8「冻结验收对照（A01–A12）」，其每行只有一句标签 + 结论（如“A01 审计与复用 / PASS”），**不是**原始可判定条款。
- 因此 `acceptance-matrix.md` 将 A 系列整列为 **NOT_EVALUATED** 是诚实的；本 Agent 亦**不**逐条编造结论。
- 触发条件（沿用并确认）：用户提供 A01—A12 原文后补核。
- 附带更正：`acceptance-matrix.md` 与 `README.md` 称“原文不在本仓库”**基本正确但不完全精确** —— 仓库内存在上述派生表；判定仍为 NE，因为派生表不能替代原文。

---

## 6. 明确声明：缺环境项与同机审批剩余风险

### 6.1 FH09 / FH10 / FH11 缺环境（NOT_EVALUATED）
- **FH09**：缺真实用户参与的 A–I 多轮访谈；仅完成审批通道与本次需求范围的真实决定，不足以证明“主动访谈能力”。
- **FH10**：CodeGraph 本机 `consent absent` → `DEGRADED`，无真实查询被各阶段消费的可复算证据。
- **FH11**：仅 ZCode 实测（且其“真人点击”本 Agent 亦无法独立复现，见 §4）；Cursor/Claude/Codex/Cline 未安装/未实测 ⇒ 全宿主接线 NE。
- 上列均**不得**转 PASS；触发条件 = 具备真实用户 / CodeGraph 授权 / 对应宿主环境后复跑。

### 6.2 同机同权限审批剩余风险（如实登记，未消除）
- 来源：`evidence/host-interaction-results.json` 的 `trust_model.residual_risk` 与 `evidence/defect-closure-report.md` 第 23 行。
- 内容：同机同权限者可读取本地审批凭据或直接调用 Worker/Decision 接口；无宿主签名或 OS 权限分离时**无法密码学排除**伪造。以 nonce 单次、多哈希绑定、决策库事件链、验收侧证据缺失检测缓解。
- **本 Agent 额外证实**：该剩余风险在 L2 上进一步退化为“**可直接用 `agent-mediated` 批准**”（§2-F1），不只是“读取凭据”。这是比开发登记更强的风险，应作为遗留风险移交。

---

## 7. 建议（不修改源码，仅建议）

1. **F1（必修）**：从 `templates/decision-matrix.json` 的 `L2_allowed` 移除 `agent-mediated`（或对 L2 也强制 `host-native/host-mediated/terminal`），并补 L2 的 `agent-mediated` 拒绝测试。否则 R8/FH07 无法成立。
2. **F2（必修）**：`_search_evidence_problems` 应要求 `source == "code_assets.record_search"` 或提供不可由调用方填写的执行层签名/时间戳，禁止 `trust="tool"` 自证；补“全字段伪造”反向样本。
3. **F3（建议）**：`method_call` 正则应排除定义关键字（`def/function/void/etc` 后的同名标识符），补“同名函数定义不算复用”反向样本。
4. **F4（建议）**：自声明 legacy 需绑定不可伪造证据（如 change 创建时间早于策略生效、或归档 commit 哈希白名单），并把“legacy 可关闭强制能力”显式登记为已知边界/触发条件。
5. **F7（建议）**：刷新 `evidence/regression-results.json` 为 459 测试最终态，并修正 `coverage-matrix.md` 对 REQ-FH13 的 `passing` 标注与其证据退出码的表述。
6. 保持 FH09/FH10/FH11 为 NE，不得为凑 PASS 而放宽。

---

## 8. 结论摘要（一句话）

> 在可复跑证据范围内，FH01–FH06、FH08、FH12、FH13 **成立**；但 **FH07 存在可复现的 L2 审批旁路（FAIL）**，FH09/FH10/FH11 与 A01—A12 **缺环境/原文（NOT_EVALUATED）**，同机审批剩余风险未消除；故**整体发布验收 = FAIL（不应发布）**。本结论**只对本报告列明的覆盖范围成立**，不表示“代码没有其它问题”（正确性/安全专项/性能退化在本流水线无归属角色或未被本验收覆盖）。
