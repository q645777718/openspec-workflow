# Review Report: trusted-evidence-and-reuse-precision（最新实现增量）

**Change**: `trusted-evidence-and-reuse-precision`
**Fixed point**: `bb47935`（HEAD）
**审查范围**: 本轮聚焦最新实现与测试增量：
- `scripts/decision_ctl.py`（`present --format zcode`、`init` 宿主探测、option 守卫）
- `scripts/flow_gate.py`（`NEEDS_DECISION` 与 `next_action` 接线）
- `scripts/wf/sandbox.py`（`implemented` / `enforced` 诚实化）
- `eval/intent/runner/zcode_sandbox.py`（profile 的运行时只读放行）
- `tests/test_fh09_scenarios.py`、`tests/test_fault_injection.py`（并发恢复）、`tests/test_unified_decision.py`
- `scripts/wf/audit.py`、`scripts/workflow_ctl.py`（近期修复，按相关读取）

**审查者**: `engineering-code-reviewer`（review-only；未改任何代码 / 测试 / 规约 / 证据 / workpad；仅写本报告）
**隔离**: `isolation=new-context`（独立 subagent）
**结论**: **`return-to-phase-3`**
**返工模式**: **`微调回流`**（目标与范围不变；保留已完成调查与可用产物；把派发 prompt 写明“从当前状态续做，不要重做已完成的调查”）

---

## 复跑证据（命令 + 实际输出）

| # | 命令 | 实际输出 |
|---|------|----------|
| 1 | `python3 -m unittest tests.test_fh09_scenarios tests.test_unified_decision tests.test_fault_injection tests.test_intent_sandbox` | `Ran 68 tests in 10.010s / OK` |
| 2 | `CI=1 python3 -m unittest tests.test_fh09_scenarios tests.test_unified_decision tests.test_fault_injection tests.test_intent_sandbox` | `Ran 68 tests in 9.083s / OK` |
| 3 | `python3 -m unittest tests.test_trusted_evidence_and_legacy tests.test_code_assets` | `Ran 70 tests in 3.200s / OK`（有 `ResourceWarning`，见 Standards） |
| 4 | `python3 -m unittest tests.test_sandbox_probe tests.test_identity_verifier tests.test_workflow_runtime tests.test_flow_integration tests.test_final_hardening tests.test_intent_gate tests.test_classify_unittest_errors` | `Ran 121 tests in 13.501s / OK` |
| 5 | `python3 -m unittest tests.test_fault_injection.ResumeTests.test_two_concurrent_resumes_do_not_double_apply`（连续 5 次） | 5/5 `OK` |
| 6 | `python3 -m unittest tests.test_intent_sandbox -v` | `Ran 4 in 0.052s / OK`（`test_probe_blocks_absolute_and_relative_label_reads` 为本机真实 `VERIFIED`，未 skip） |
| 7 | `python3 -m unittest tests.test_workflow_runtime.TestRunTests.test_sandbox_confines_writes_and_denies_network -v` | `ok`（macOS，`probe()` = `enforced:True`，测试实跑未 skip） |
| 8 | `python3 -m py_compile scripts/decision_ctl.py scripts/flow_gate.py scripts/wf/sandbox.py eval/intent/runner/zcode_sandbox.py scripts/wf/audit.py scripts/workflow_ctl.py` | `COMPILE OK` |

> 上述绿测**不能**抵消本报告 R-01 / R-02：它们一个证明“并发恢复的行为契约未被测试真正钉住”，另一个证明“默认决策形状无法经 `--format zcode` 呈现”。这正是“pass 不等于没有 bug”的实例。

---

## Findings

| ID | 轴 | 严重度 | 位置 | 结论 |
|----|----|--------|------|------|
| R-01 | Architecture & Risk / 正确性 | **Blocker** | `scripts/workflow_ctl.py:761-817`（`recover_incomplete`）、`:260-262`、`:316-317` | 并发恢复存在 TOCTOU：两个进程可同时 finalize 同一候选（double apply）。测试仅靠 git worktree 时序偶然通过。 |
| R-02 | Standards / Architecture & Risk | **High** | `scripts/decision_ctl.py:301-313`、`scripts/wf/decision/broker.py:37-45`、`scripts/flow_gate.py:705-713` | 默认决策有 5 个 option，而 `present --format zcode` 只接受 2–4；`UNSUPPORTED` 分支无 `next_action` ⇒ 门禁给出的唯一补救命令自锁死。 |
| R-03 | Architecture & Risk / 安全 | **Medium** | `eval/intent/runner/zcode_sandbox.py:64-70` | 运行时只读放行直接 `(subpath "<prefix>")`，未排除 `/`、未校验与受保护 deny 目标不重叠；异常安装前缀可重新打开整盘/家目录读取。 |
| R-04 | Architecture & Risk | **Low** | `scripts/flow_gate.py:687-704` | 能力解析 `except Exception: pass` 后落入 `verdict.ok`；对 current-profile + unconfigured 存在潜在 fail-open，与注释“must not weaken”不符。 |
| R-05 | Standards / 可运维性 | **Low** | `scripts/wf/testrun.py:46-51` | 未实现的 bwrap 被 `readable_under_sandbox`→`NotEvaluated` 捕获后，报“host security agent blocks ...” ，原因文案与真实原因（后端未实现）不符。 |
| R-06 | Architecture & Risk / 测试可信 | **Low**（与 R-01 同源） | `tests/test_fault_injection.py:259-313` | 并发用例把“恰好一个 finalize”当作断言，但实现无锁；该测试通过依赖调度运气，属 flaky 风险。 |

### R-01（Blocker）并发恢复 double-finalize —— 可复现

**代码路径**：`recover_incomplete` 在 `:769` 一次性 `graph = load_graph(change)`，随后对每个 `running/blocked` 任务直接调用 `_finalize`（`:809`）；`_finalize` 只在 `task.status == "ready"` 时做转移（`:260-262`），对 `running` 不设防；`save_graph`（`:317`）是原子替换但不是 compare-and-swap。整个恢复过程**没有** `DAG.LeaseStore`/`file_lock` 串行化（对比 `run_phase3` 在 `:430` 用了 lease）。

**复现（/tmp 独立探针，未改仓库文件）**：复刻 `tests/test_fault_injection.ResumeTests` 的崩溃现场（1 个候选，任务 `running`），起两个进程调用 `recover_incomplete`，其中让一个进程在 `_finalize` 前延迟 3s（等价于一次 OS 调度延迟），另一个即时完成。结果：

```
results: [{'recovered': 1}, {'recovered': 1}]
total recovered: 2
target a.py: VALUE=1
applied records: 2 resumed records: 2
```

即：**两个进程都 finalize 了同一候选**，audit 里出现 2 条 `applied`、2 条 `resumed`；主线 `src/a.py` 未污染只因两次 apply 各自落在独立 worktree。这与 `tests/test_fault_injection.py:259-264` 的契约“Exactly one may finalize the task”**直接矛盾**。该测试连跑 5 次通过，靠的是两进程几乎同时抵达 `git worktree add -B <branch>` 使一方被 git 拒绝，而非实现本身保证。真实多进程 `resume`（FH12 覆盖对象）在机器负载/调度延迟下可违反该契约。

**要求**：恢复路径必须与主流程同源串行化 —— 例如在 `recover_incomplete` 每任务外层持有 `wf.audit.file_lock(run_dir/"recovery.lock")` 或 `DAG.LeaseStore` 租约，并在锁内**重新加载图谱再判定**状态；`_finalize` 对 `running` 也必须是“仅在锁内且状态仍为 running 时才推进”。同时把并发用例改成用可控延迟/屏障**稳定**复现竞争，而不是靠时序运气。

### R-02（High）`present --format zcode` 对默认决策自锁死

**代码路径**：`broker.default_options` 在未显式给 options 时生成 **5** 个选项（`recommended/alternative/reject/research/comment`，`scripts/wf/decision/broker.py:37-45`）；`cmd_present` 的守卫只允许 `2 <= len(options) <= 4`，否则 `UNSUPPORTED` 返回 2 且**不输出 `next_action`**（`scripts/decision_ctl.py:307-313`）。而 `flow_gate._decision_check` 的补救指令让 agent 以 `decision_ctl request --type ... --question ...` 创建决策，**未带 `--option`**（`scripts/flow_gate.py:709-711`）。

**复现（临时 change，未改仓库）**：

```
stored option count: 5
rc= 2
{ "status": "UNSUPPORTED",
  "reason": "AskUserQuestion supports 2-4 options per question",
  "decision_id": "dec-...", "option_count": 5 }
```

即：门禁 `next_action` 唯一的“先创建再 present”链路，创建出 5 选项 → zcode 呈现被拒 → 无 `next_action` ⇒ 宿主模型无既定下一步，工作流停摆（安全上仍 blocked，不会误放行）。`tests/test_unified_decision.py::test_present_zcode_rejects_options_outside_host_limit` 只是把该死路固化，未断言存在补救。

**要求（满足其一即可）**：① `default_options` 生成 ≤4 个选项（如合并 `reject/research/comment` 到 2–4 个）；或 ② `UNSUPPORTED` 分支补 `next_action`（明确回退 `present --format json` 并按宿主能力人工择项，或重发 `request` 时带 2–4 个 `--option`）；或 ③ 在 `request` 层对 zcode 目标强制 2–4 选项。并补一个“默认决策 → zcode 可呈现/或给出确定补救”的正向用例。

### R-03（Medium）sandbox profile 的运行时常量放行未做边界校验

`zcode_sandbox.py:67-70` 取 `dirname(realpath(sys.executable))`、`sys.base_prefix`、`sys.prefix` 直接拼 `(subpath "<p>")`，仅过滤“非空且绝对”。若某解释器的 `sys.prefix`/`base_prefix` 为 `/`（部分静态/嵌入式构建）或位于家目录根部，则该 `allow` 会覆盖并**重新打开**前面 `(deny file-read* ...)` 的 `/Users`、`~/.zcode`、`~/.ssh`、Keychain 等受保护子树，而 `test_intent_sandbox.py::test_profile_denies_user_data_and_key_material` 仅做文本包含检查，无法发现。本轮本机 `prefix=/Users/amireux/yes` 且标签在仓库内，故 `VERIFIED` 成立、隔离未破；但这是 latent 安全弱化。

**要求**：构造时排除 `/` 及任何覆盖 deny 目标的前缀（或对 runtime 只放行 `<prefix>/lib/python*`、`/bin` 等最小子目录），并加一条“runtime 放行集 ∩ 受保护路径 = ∅”的断言型测试。

### R-04（Low）能力解析异常被吞导致潜在 fail-open

`flow_gate.py:687-704` 的 `try/except Exception: pass` 在 `capabilities.resolve` 抛错时直接落到 `return verdict.ok, payload`；对 current-profile + `mode=="unconfigured"` 且无 pending 的 change，`verdict.ok` 为 `True` ⇒ 放行，与注释“resolver failure must not weaken the gate”相反。当前 `resolve` 内部各读取均防御性捕获，实际触发概率低，故列 Low；但应改为 `except` 时返回 `False, {status: NEEDS_DECISION, notes:[...]}`。

### R-05（Low）未实现后端的失败文案

`testrun.py:46-51` 把 `readable_under_sandbox` 的所有 `ok=False` 统一报成“host security agent blocks sandboxed file reads”。bwrap 未实现时也会走这里，文案误导排障。建议区分 `implemented=False` 与“DLP 阻塞”。

---

## Standards

- **无仓库内 lint/静态规则门禁**（无 `ruff`/`.flake8` 等强制配置），故不以外部规则判“违规”。编译（`py_compile`）通过。
- **新增代码风格**：`decision_ctl.cmd_present`、`flow_gate._decision_check` 与既有 `cmd_*` 风格一致（`argparse` + `emit` + 退出码 0/1/2）；`_prune_stale`/`file_lock` 可读。
- **坏味道 / 一致性**：R-02 的“默认 5 选项 vs zcode 2–4”是**同一事实两处不一致**的典型；`present` 的 `--format zcode` 与 `--json` 两条输出分支结构重复（可抽公共 `_rows`），非阻断。
- **既有 `ResourceWarning`**：`scripts/flow_gate.py:476`、`scripts/verify.py:5792` 的 `open(...).read()` 未关闭，非本次引入、未加重（复跑第 3 条可见）。
- **测试诚实性**：`test_identity_verifier` 用 `setUpModule` 固定宿主、并新增“bootstrap 后换宿主 ⇒ BLOCKED”负样本（`tests/test_identity_verifier.py:244-260`）——这是**加强**而非削弱身份/宿主校验；本轴确认**未**为过测而稀释身份或宿主检查。

### 本轴未覆盖

- **正确性缺陷**不由 Standards 轴判定；本流水线中该类**无归属角色**（规约集登记的已知空白），不得据本轴推断正确性（R-01/R-02 属正确性/契约，不在本轴负责范围）。
- **安全专项测试 / 渗透测试**不由本轴判定，且不被 Architecture & Risk 的架构级检查替代。
- **性能退化**不由本轴判定；唯一通道是性能基准支援角色（只出证据、不评判）。

## Spec（逐条核对 `specs/trusted-evidence-and-reuse-precision/spec.md`）

- **R1 可信查询证据（VM-R1-1..9）**：`flow_gate._codebase_aware_gate` 与 `verify.check_reuse_first` 均改为调用 `code_assets.verify_search_evidence`（fail-closed），复跑 `test_trusted_evidence_and_legacy/test_code_assets` 70 项全绿。**通过**。
- **R2 可信历史兼容授权（VM-R2-1..6）**：能力解析单点 `capabilities.resolve`，未自声明放行；`test_identity_verifier` 新增宿主切换负样本。**通过**。
- **R3 可解释引用证据（VM-R3-1..4）**：`test_trusted_evidence_and_legacy` 全绿。**通过**。
- **R4 入口一致与行为不回退（VM-R4-1/2）**：三入口一致使用可信校验；sandbox `implemented/enforced` 修正消除了“bwrap 存在即判 enforced”的**假 PASS**（属于诚实化，不回退）。但 R4 的“隔离机制行为不回退”在本轮 **R-03** 下有条件成立：运行时放行扩大了可读面，属对隔离 profile 的实质变更，需按 R-03 收敛并补断言。**附条件通过**。
- **scope creep 评估**：`test_fh09_scenarios.py`（A–I）测试既有 `wf.requirements`，与 R1–R4 无直接映射，属“补充验收证据”而非产品面改动（未改 `wf/requirements.py`），记为 advisory 观察，不阻断。`zcode_sandbox.py` 运行时放行为使隔离自检可运行所必需，属范围相关，但须按 R-03 收紧。

### 本轴未覆盖

- 规约**未定义** `decision_ctl present --format zcode`、`NEEDS_DECISION`、并发 `resume` 语义；R-01/R-02 只能以“既有机制行为不回退/入口一致”这一 R4 条款与工程正确性追责，**不构成**对规约的越界指摘。规约层面**无新增缺口登记**，但**建议**在归档前把“多进程恢复的恰好一次语义”与“宿主弹窗选项上限”补入已知边界或 R4 的验收说明（属 advisory）。
- 规约集未声明“并发恢复”验证项；本轴不能据此判 pass 覆盖并发安全性。

## Architecture & Risk

- **隔离诚实化（正向）**：`scripts/wf/sandbox.py` 的 `implemented = backend=="sandbox-exec"`、`enforced = available and implemented`，以及 `test_workflow_runtime.py` 从 `probe()["enforced"]` 改读 `info["enforced"]` 并带 `note` skip，均**提升了诚实度**；本机 macOS `enforced:True`、confine 测试实跑通过；Linux bwrap 由假 PASS 变为 NOT EVALUATED。此项**确认无需返工**。
- **数据所有权 / 失败模式**：`recover_incomplete`（R-01）是唯一写入图谱的恢复路径，却未纳入 lease/锁，违反“控制器是唯一写者”的并发前提 → 见 R-01，Blocker。
- **安全**：R-03 为隔离边界上的实质放行，需边界校验。
- **可运维性**：R-02 使“按提示执行”可停在无出口的 `UNSUPPORTED`；`present` 的 `UNSUPPORTED` 两分支都应给 `next_action`。R-05 文案误导排障。
- **回归面**：`audit.file_lock` 的 Windows 回退（`msvcrt.locking` + 文档化 best-effort）在 POSIX 路径字节级不变，`test_final_hardening` 全绿；`_prune_stale` 只按“精确分支/路径前缀”清理，既有 attempt-4 安全探针结论在本次复跑中未观察到反例。

### 本轴未覆盖

- **正确性缺陷**在本流水线**无归属角色**（已知空白）——本轴仅从“并发契约/失败模式”角度指出 R-01；不据此声明已覆盖正确性。
- **安全漏洞**：本轴做的是架构级检查（R-03 的放行边界），**不替代**安全专项测试/渗透测试。
- **性能退化**：本轴不评判；性能基准支援角色只出证据。
- **进程/OS 级真并发压测**：本轮只做了双进程可复现探针（R-01），未做长时间/多核压力与跨机验证。

---

## 结论与返工注入

**Verdict: `return-to-phase-3`**（`mode = 微调回流`，`attempt` 递增）

理由：R-01 是可复现的并发正确性缺陷，直接推翻本轮 `tests/test_fault_injection.py` 所声称的“恰好一次”契约；R-02 使门禁给出的唯一补救命令对默认决策自锁死。二者均位于本轮明确要求审查的代码面（`workflow_ctl.recover_incomplete` / `decision_ctl present` / `flow_gate next_action`），不是环境噪声，也不是“仅测试瑕疵”。

**返工须完成（最小集）**：
1. R-01：给 `recover_incomplete` 加跨进程串行化（`file_lock`/lease），锁内重载图谱并重判状态；`_finalize` 对 `running` 状态在锁内做 CAS 式推进；并发用例改为可控延迟/屏障稳定复现，并断言 `applied` 记录恰为 1。
2. R-02：`default_options` ≤4 或 `UNSUPPORTED` 补 `next_action`（回退 `--format json` / 带 `--option` 重建），并把 `flow_gate` 的 `request` 补救命令补齐选项约束；补默认决策的 zcode 正向/补救用例。
3. R-03：runtime 放行排除 `/` 与受保护前缀，补“放行集 ∩ deny 集 = ∅”断言测试。
4. R-04/R-05：resolver 异常 fail-closed；修正 bwrap 未实现的失败文案。

**独立性声明**：本报告 `isolation=new-context`；结论只对上述覆盖范围成立；**`pass`（若后续复审给出）不表示“代码没有问题”**，仅表示三轴范围内未发现阻断缺陷。本报告不修改任何代码/测试/规约/证据/workpad。

**本次仅覆盖** 增量实现与测试的正确性/契约/隔离/一致性与 R1–R4 对照；**未**覆盖性能、渗透测试、长时间并发压测。
