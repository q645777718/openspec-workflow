# Review Report: a09-audit-closure-and-review-delegation

**Change**: `a09-audit-closure-and-review-delegation`
**Fixed point**: `ceccd63` + Phase 3 返工（工作树未提交修复：`scripts/wf/decision/broker.py`、`scripts/decision_ctl.py`、`tests/test_unified_decision.py`）
**审核范围**: `git show ceccd63 -- scripts templates tests eval` 原始改动 + `git diff` 本轮返工（broker / decision_ctl / test）+ 只读复跑（`unittest discover`、`verify.py revision|copies|archive|reports|commands`、临时目录内 A1/A2 复现脚本）
**结论**: `pass`
**返工模式**：`—`
**attempt**: `2`
**被审产物集**: `scripts/decision_ctl.py`、`scripts/verify.py`、`scripts/wf/decision/store.py`、`scripts/wf/decision/model.py`、`scripts/wf/decision/broker.py`、`eval/intent/runner/identity_verifier.py`、`templates/decision-matrix.json`、`templates/qc-report.md`、`templates/review-report.md`、`tests/test_unified_decision.py`、`tests/test_identity_verifier.py`、`tests/test_flow_integration.py`；对照 `proposal.md` / `design.md` / `specs/a09-.../spec.md` / `execution-contract.md` / `architecture-fitness.md` / `evidence/*` 与 `qc-report.md`
**review_mode**: `fresh-session`
**delegation_decision**: `—`（fresh-session，不适用）
**context_inheritance**: `none`
**shared_inputs**: `—`（fresh-session，不适用）
**identity_verified**: `false`（未做密码学身份验证，如实记录）

> **硬隔离声明**：本次仍为全新 Session / 新上下文，未参与该 change 实现、未继承实现者中间推理；仅读取仓库产物（含返工 diff）并执行只读命令/临时目录复现。未修改除本报告外任何文件，未 commit / push。

---

## Standards

**硬违规（不可接受）**：无（与 attempt 1 结论一致；返工未引入新硬违规）。

**判断项（作者处置，非致命；本轮作为已知债务保留）**：

| # | 类别 | 位置 | 观察 | 本轮状态 |
|---|------|------|------|----------|
| S1 | Duplicated Code（逻辑三处分散） | `broker.py:186-192`、`store.py:208-216`、`decision_ctl.py:464-472` | challenge 绑定判定仍分散三处。**功能缺陷已修**（见 A1/SP1），但实现尚未收敛为单一 helper。 | 债务保留 |
| S2 | 跨模块私有 API | `decision_ctl.py:35` `from wf.decision.store import _atomic_write` | 仍直接 import 下划线私有函数。 | 债务保留 |
| S3 | 副作用 / 隐式全局 | `verify.py:2421-2422` | 仍 `sys.path.insert(...)` + 延迟 import。 | 债务保留 |
| S4 | Long Method | `decision_ctl.py:446-520` `cmd_resign` | 返工后略增长（新增空 store 守卫），仍多职责。 | 债务保留（可拆） |
| S5 | 非密闭测试 | `tests/test_flow_integration.py:374` | 仍读真实归档 change；归档变化即误红。 | 债务保留 |
| S6 | 命名/语义 | `decision_ctl.py` `meta["resigned_at"]` | **已修为 `now_iso()`**（A3），S6 关闭。 | **已修** |
| S7 | 资源泄漏（既存） | `verify.py:1447` | `_contract_landing_files` 未关闭文件句柄（`ResourceWarning`）。非本 change 行。 | 债务保留 |

### 本轴未覆盖

- **性能/复杂度实测** —— 通道：性能基准支援角色（`testing-performance-benchmarker`，只出证据、不评判）。
- **安全专项测试 / 渗透** —— 通道：架构体检（独立流程）做架构级安全；**专项渗透无归属角色**（已知空白）。

---

## Spec

**规约符合度（attempt 2 复核）**

- **REQ-1（旧 store 可外部 key 重签并验证）**：`cmd_resign` 实现完整，本轮 A2/A3 修复后行为更 fail-closed；`evidence/a09-decision-resign.json` 显示 13 条 `signed:true`、`problems:[]`；只读复跑 `verify.py revision/copies` 均 exit 0。**成立**。
- **REQ-2（归档 change 有显式 verify 入口）**：`verify.py archive` 实测 `archive: PASS`（G0 `e52b1b837423` / G2 `8159759b0b6d` / G3 `f6130e682301` / G4 N/A / G5 `09b0dc6a6fab`）；`verify.py commands` PASS（子命令 49 / 命令表 49 行）。**成立**。
- **A09-4（delegated 报告字段）**：`check_reports` 强制 delegated 四字段且 `context_inheritance==none`；`verify.py reports` PASS。**成立**。
- **A09-5（supersession overlay）**：`a09-supersession.{md,json}` 以 G0/G2/G3/G5 基准复算为完整性证据；`verify.py archive` PASS。**成立**。

**发现（attempt 2 状态）**

| # | 严重度 | 类别 | 位置 | 状态 |
|---|--------|------|------|------|
| **SP1/A1** | ~~Blocking~~ → **resolved** | challenge 绑定写读两端不一致 | `broker.py` respond | **已修并复核**。`broker.respond` 现 `challenge=challenge or expected or ""`：presentation 期望 challenge 时，非宿主源（terminal/CLI）缺 challenge 回填 `expected`，与 `store.verify()` 口径一致。L3 仍强制回显、host 源仍强制回显、错 challenge 仍拒绝（未放宽）。见下方 A1 复核。 |
| SP2 | Minor（advisory） | 追溯映射错位（REQ-1→D1 标签失准） | `requirement-trace.md`、`design.md §5` | 未变，advisory。 |
| SP3 | Minor（advisory） | 证据计数 581 vs 584 | `a09-acceptance-summary.md` vs `test-results.md` | 未变；返工后全量为 585，建议一并统一单一真值。 |
| SP4 | Minor（advisory） | 判据可达性入口 ② | Phase 4 检查项未显式指向 `archive` | 未变，已知限制（AGENTS.md 自述）。 |

**A1 复核（独立复现，认可）**

```text
# 临时目录，make_broker/make_change/spec 取自 tests.test_unified_decision
submit design_tradeoff (L2) → PRESENTED
respond action=accept, source=terminal, 缺 challenge
  → status: APPROVED
  → response.challenge == expected: True
  → store.verify() ok: True  problems: []
```
结论：**A1 修复被本审核认可**。原先「L2+terminal+缺 challenge 落库后 store.verify 报 missing challenge binding」的回归已消除。新增回归测试 `tests/test_unified_decision.py::test_l2_terminal_missing_challenge_backfills_and_store_verifies` 覆盖该路径（含 `response.challenge==expected` 与 `store.verify()` 双断言），本审实测 `Ran 50 / OK`。安全面未回退：`test_l3_without_challenge_rejected`、host 源缺 challenge 拒绝、错 challenge 拒绝均仍通过。

**A2 复核（核心已修，残留 1 处低危）**

- 核心「假 PASS」已消除：空/无记录 store 运行 `resign` 现返回 `status: FAIL`、`rc=1`，且**不写** `signed=true` 的 meta（`problems` 非空分支短路）——fail-closed 成立。
- **残留（Non-blocking，低危）**：`DecisionStore(...)` 构造函数（`decision_ctl.py:454` → `store.py:59-65`）在 `meta_path` 不存在时仍会创建 `.decisions/store.json`（`signed: bool(hmac_key)=True`）。实测：空 change 跑 `resign` 后 `rc=1`、`status=FAIL`，但 `.decisions/store.json` 仍被创建且 `signed:true`；随后该空 store 的 `verify()` 会返回 `true`（既有设计：初始化空 store 合法）。因此 problem 文案「refusing to create a phantom store.json」与行为不符（文件确实被构造器创建）。
- **最小修订建议**：在构造 `DecisionStore` **之前**判定「无记录/无 `.decisions`」，或先 glob `store_root(change)/decisions/dec-*.json` 再构造；或修 problem 文案为「refusing to sign/verify an empty store」。**不列为 Blocking**：resign 命令已不再产生误导性 PASS，空签名 store 是既有合法初始化态。

**A3 复核（已修）**：`meta["resigned_at"] = now_iso()`，从 `wf.decision.model` 导入 `now_iso`；实测返工后空 store 守卫路径已不写 meta，正常路径写入时间戳。**关闭**。

### 追踪链核对

> 权威 = `evidence/requirement-trace.md`；已归档 change 下 `verify.py trace` 报 `change-filter: FAIL`，以下为人工核对。

| 链路 | 结论 | 证据 / 缺口 |
|------|------|-------------|
| INT → REQ | pass | `INT-1 → REQ-1, REQ-2`，与签名基线一致；A09-4/A09-5 标「衍生」。 |
| REQ → design / ADR / selection | pass（advisory SP2） | REQ-1→D1 标签失准（D1 实为 overlay），机制在 design §2；建议订正。 |
| REQ → task → AS / 测试 | pass | T-A09-1..5 全 done；A1 回归测试补入 `tests/test_unified_decision.py`。 |
| 测试证据 → REQ | pass（advisory SP3） | 本审实测 full `Ran 585 / OK (skipped=5)`，与 test-results 的 584+N 一致；581 vs 584/585 计数待统一。 |

### 本轴未覆盖

- **正确性缺陷判定** —— 无归属角色（规约集登记的已知空白）。
- **安全漏洞可利用性 / 渗透** —— 通道：Architecture & Risk 轴做架构级检查；**专项渗透无归属角色**（已知空白）。
- **性能退化判定** —— 通道：性能基准支援角色（只出证据、不评判）。

---

## Architecture & Risk

> 首轮 advisory 口径；Blocking A1 已于 attempt 2 关闭。

### architecture-fitness 引用

| 项 | 结论 | 证据指针 / N/A 理由 |
|----|------|---------------------|
| 适应度表存在或合法 N/A | pass（存在） | `architecture-fitness.md` §1–§5 齐全（4 seam）。 |
| 高优 QAS fitness | pass | QAS-1（resign→verify true）、QAS-2（verify.py archive PASS）；本审实测 `revision/copies/archive` 均 PASS。 |
| Seam 影响面 | pass | 无反向依赖/无环；**A1 seam 不一致已修复**（broker 与 store 口径对齐）。 |
| ADR 一致性 | pass | 决策证据链 + 身份验证方向一致；archive 只读、不引入第二状态源（`gate_files` 剔 `workpad.md`）。 |

### Finding

| # | 类别 | 位置 | 发现 | 依据 | 状态 / 建议 |
|---|------|------|------|------|-------------|
| A1 | 失败模式（seam 策略不一致） | `broker.py` / `store.py:208-216` | 写入端与校验端 challenge 口径相反，使合法 L2 决策落库后库不可验。 | design §2 QAS-1；A09-2/INV-2 | **已修并复核**（见 Spec/A1 复核）。 |
| A2 | 数据所有权 / fail-open | `decision_ctl.py:446-520` | `resign` 对空/无记录 store 曾报 PASS；核心已修（FAIL/rc=1，不写 signed meta）。残留：构造器仍创建 `signed:true` 空 `store.json` + 文案不符。 | data-migration-plan §1；rollback-plan §2 | **核心 resolved；残留 Non-blocking**（最小修订见上）。 |
| A3 | 可运维性 / 可观测性 | `decision_ctl.py` `resigned_at` | 非时间戳。 | rollback-plan §3 | **已修（now_iso）**。 |
| A4 | 安全（信任链收紧，已补测试） | `identity_verifier.py:71` | `reviewer==runner` 收紧 + `ClaimsEqualityTest` 正/反样本；实测 12 OK，未发现新增放行。 | security-analysis §2/§5 | pass，建议归档 sync 报告登记。 |

### 逐项 N/A

| 项 | 结论 | 理由 |
|----|------|------|
| 数据所有权（跨卡改造） | pass | 仅本地文件 store + 只读 archive 校验。 |
| 复杂度爆炸 | pass | 无新抽象层；S1 三处重复属实现未收敛（债务）。 |
| 第三方依赖/供应链 | N/A | 无新增第三方依赖。 |

### 隔离状态

- 独立 sub-agent：是（fresh-session，全新上下文）。
- 只读工具：是（`git show/diff` / `unittest` / `verify.py` 只读子命令 / 临时目录复现；未改实现、未 commit）。
- 未隔离时不得宣称独立验证：不适用（已隔离）。

### 本轴未覆盖

- **正确性缺陷** —— 无归属角色（已知空白）。
- **安全专项测试 / 渗透** —— 架构级检查已做（A4）；**专项渗透无归属角色**（已知空白）。
- **性能退化** —— 通道：性能基准支援角色（只出证据、不评判）。

---

## 代码质量度量

**N/A（理由）**：change 内无 `quality-metrics.md`，亦无根级文件；本 change 未设覆盖率/复杂度/重复率门禁（`evidence/test-results.md` 明示覆盖率/变异分/属性用例 N/A）。人工观察：`cmd_resign` 仍为 Long Method（S4）、challenge 判定仍三处重复（S1）——均作已知债务保留。

| 度量 | 结论 | 证据指针 / N/A 理由 |
|------|------|---------------------|
| lint | N/A | 未跑独立 linter，未附 lint 结果。 |
| 复杂度 | N/A | 无工具度量；观察见 S4。 |
| 重复率 | N/A | 无工具度量；观察见 S1。 |
| 公共 API 文档 | N/A | `cmd_resign`/`check_archive` 有 docstring；无独立度量。 |
| 依赖/安全 | N/A | 无新增依赖；安全见 `security-analysis.md`（架构分析，非 SCA/渗透）。 |

---

## Operations Readiness

> 本 change 触数据迁移（decision store 重签），必填。

| 项 | 结论 | 证据 / 理由 |
|----|------|-------------|
| Rollout | pass | `resign --dry-run` → 正式 `resign`（逐条原子写 + 事件）；幂等成立；空/无记录 store 现 fail-closed（rc=1，不写 signed meta）。 |
| Rollback | 条件 pass | 依赖 runtime bundle `__decisions__/` 快照 + `decision-resigned` 事件（before/after sha）；无就地反签名入口（有意）。限制：bundle 与 `.decisions` 被 `.gitignore` 忽略，跨机复现依赖本地状态（`rollback-plan §2-§4`）。 |
| Observability | pass（修复后） | `resigned_at` 现为 `now_iso()` 时间戳；per-record `decision-resigned` 事件含 before/after sha、backfilled、key_id，迁移时序/批次可追溯。 |
| Capacity | N/A | 本地文件 store，单 change 十余条决策，无容量预算。 |
| Failure modes | pass | `record_sha256` 不符 → 跳过+problem（fail-closed）；challenge 不一致 → problem；**L2 缺 challenge → 回填后 store 可验**（A1 已修）；空 store → FAIL（A2 核心）。 |
| Runbook | 条件 pass | `rollback-plan §3`：resign 后 `verify()` 失败即停 → bundle 恢复 → 复核哈希。建议补一条：「遇 `missing challenge binding` 先查 broker 回填是否生效，再决定回滚」。 |

**证据路径**：`evidence/data-migration-plan.md`、`evidence/rollback-plan.md`、`evidence/a09-decision-resign.json`、`evidence/runtime-copy-status.md`。

---

## Review-Routing

- 结论 `pass`（attempt 2）：Blocker A1/SP1 **已修并经本审独立复现认可**；A3 已修；A2 核心已修（残留 1 项 Non-blocking 低危，见 Spec/A2）。
- **可进入 Phase 5（归档 & 规约同步）**：`engineering-technical-writer`。进入时须如实登记：S1–S7 为已知债务、A2 残留（空 store 幻影 `store.json` 文案不符）、SP2/SP3/SP4 advisory 残留，作为遗留风险随归档保留。
- 本 `pass` 的覆盖范围 = 上述被审产物集的三轴（Standards / Spec / Architecture & Risk）+ Ops 数据迁移面；**不**包含正确性缺陷、安全专项测试/渗透、性能退化判定（见各轴「本轴未覆盖」）。

---

## limitations

- 本结论覆盖 commit `ceccd63` 原始改动 + 本轮工作树返工 diff（未提交）。`verify.py trace/intake/coverage` 对已归档 change 报 `change-filter: FAIL`，追踪链为人工核对。
- 已复跑：`python3 -m unittest discover -s tests` → `Ran 585 / OK (skipped=5)`；`tests.test_unified_decision` → `Ran 50 / OK`；`verify.py revision|copies|archive|reports|commands` 全部 exit 0；A1/A2 以临时目录只读脚本复现。
- **未执行** A09-3/A09-5 的破坏性负样本（篡改归档产物使 baseline 漂移 → FAIL），不改只读归档，仅按 `check_archive` 逻辑判定其可证伪。
- 未评估：正确性缺陷（无归属角色）、安全可利用性/渗透（无归属角色）、性能退化（性能基准支援角色只出证据不评判）。
- 治理背景（沿用 QC/前序独立复审）：carrier change 自身 workpad 门禁记录为空、`gate-bindings.json` 的 G2/G4/G5 为 `PENDING`；运行时副本已同步 `668283ec7367` 但无单独用户 L3 授权留痕（`runtime-copy-status.md` 已披露）。本 Phase 4 `pass` **不**宣称 carrier 存在有效 G0–G5 记录。

---

## 结论声明

本结论只对上述覆盖范围成立；`pass` 不等于“代码没有问题”。本次判定 **`pass`（attempt 2）**：原 Blocking A1/SP1（challenge 写读两端不一致致审计库可被合法写操作变为不可验）已修复并经独立复现认可，A3 已修，A2 核心（空 store 假 PASS）已修；S1–S7 判断项、A2 残留、SP2/SP3/SP4 作为已知债务/advisory 如实移交归档阶段。可进入 Phase 5。
