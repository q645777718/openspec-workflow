# Review Report: trusted-evidence-and-reuse-precision（最新实现增量 · 复核）

**Change**: `trusted-evidence-and-reuse-precision`
**Fixed point**: `004177c`（HEAD，`bb47935` 的修复提交）
**审查范围**: 本轮复核上一轮 `return-to-phase-3` 的四项阻断/高风险，并回归最新实现与测试增量：
- `scripts/workflow_ctl.py`（`recover_incomplete` 并发 lease + 重载图谱）、`scripts/wf/dag.py`（lease `pid` + 死进程回收）
- `scripts/wf/decision/broker.py`（`default_options` 4 项）
- `scripts/decision_ctl.py`（`present --format zcode`、`init` 宿主探测、option 守卫）
- `scripts/flow_gate.py`（`NEEDS_DECISION` / `next_action` / capability 解析 fail-closed）
- `eval/intent/runner/zcode_sandbox.py`（runtime 放行的保护根校验）
- `scripts/wf/sandbox.py`（`implemented` / `enforced` 诚实化）
- `tests/test_fh09_scenarios.py`、`tests/test_fault_injection.py`、`tests/test_unified_decision.py`（回归）

**审查者**: `engineering-code-reviewer`（review-only；本轮**未**改代码 / 测试 / 规约 / 证据 / workpad；仅覆盖写本报告）
**隔离**: `isolation=new-context`（独立 subagent）
**结论**: **`pass`**
**返工模式**: **`—`**
**attempt**: `7`

> **`pass` 的含义** = 五门（证据 / 独立 / 自洽 / 完整 / 对齐）在本门禁覆盖范围内同时成立；**不等于“代码没有问题”**。正确性、安全专项、性能退化不在本审查判定范围（见各轴「本轴未覆盖」）。

---

## 复核记录（R-01..R-04 → 本轮结论）

| ID | 上一轮问题 | 本轮状态 | 复核证据 |
|----|-----------|---------|---------|
| R-01 | 并发 `recover_incomplete` 无锁 ⇒ double finalize | **已关闭** | 代码：`workflow_ctl.py:761-845` 每任务 `DAG.LeaseStore.acquire`，获取后 `load_graph` 重载并重判状态；`dag.py:134-139` 按 `pid` 回收死租约、`:159-163` acquire 写 `pid`。受控探针（下方）`total recovered=1 / applied=1`，上一轮同探针为 `2 / 2`。 |
| R-02 | 默认 5 选项 ⇒ `present --format zcode` UNSUPPORTED 死路 | **已关闭** | `broker.py:37-45` 默认选项收敛为 **4**；探针：默认决策 `stored=4` → `present --format zcode` 返回 `NEEDS_DECISION`、`tool_args.questions[0].options=4`、含 `next_action` 与 `--challenge` 的 `respond_command`。 |
| R-03 | runtime 放行可直接覆盖 `/`、受保护根 | **已关闭** | `zcode_sandbox.py:48-63` 新增 `_safe_runtime_path`；探针：`safe("/")=False`、`safe("/Users")=False`、`safe(home)=False`、`safe("/private/etc")=False`、`safe("/Users/amireux/yes")=True`、`safe("/usr")=True`；profile 不含 `(subpath "/")`。 |
| R-04 | 能力解析异常被吞 ⇒ 潜在 fail-open | **已关闭** | `flow_gate.py:703-708` 改为返回 `False` + `status=NEEDS_DECISION` + `mode=error`；探针（monkeypatch `is_current_profile` 抛 `RuntimeError`）→ `ok=False / status=NEEDS_DECISION / mode=error`。 |
| R-05 | bwrap 未实现的失败文案误导 | **未关闭（Low，不阻断）** | `testrun.py:46-51` 仍把 `NotEvaluated` 归到 “host security agent blocks…”。不影响隔离诚实性（`enforced=False`），只影响排障文案。 |
| R-06 | 并发用例靠时序运气 | **改为 advisory（不阻断）** | 实现已因 lease 而**与调度无关地**成立（受控探针证实）；但 `004177c` **未新增**确定性回归测试，现有用例仍不注入延迟/屏障。触发条件 = 下次修改 `recover_incomplete` 时补延迟/屏障用例。 |

---

## 复跑证据（命令 + 实际输出）

| # | 命令 | 实际输出 |
|---|------|----------|
| 1 | `python3 -m unittest tests.test_fh09_scenarios tests.test_unified_decision tests.test_fault_injection tests.test_intent_sandbox` | `Ran 68 tests in 9.352s / OK` |
| 2 | `python3 -m unittest tests.test_trusted_evidence_and_legacy tests.test_code_assets` | `Ran 70 tests in 3.073s / OK`（含既有 `ResourceWarning`，非本次） |
| 3 | `CI=1 python3 -m unittest tests.test_fh09_scenarios tests.test_unified_decision tests.test_fault_injection tests.test_intent_sandbox` | `Ran 68 tests in 8.891s / OK` |
| 4 | `python3 -m unittest tests.test_sandbox_probe tests.test_identity_verifier tests.test_workflow_runtime tests.test_flow_integration tests.test_final_hardening tests.test_intent_gate tests.test_classify_unittest_errors` | `Ran 121 tests in 13.279s / OK` |
| 5 | `python3 -m unittest tests.test_fault_injection.ResumeTests.test_two_concurrent_resumes_do_not_double_apply`（连续 5 次） | 5/5 `OK` |
| 6 | `python3 -m unittest tests.test_intent_sandbox -v` | `test_probe_blocks_absolute_and_relative_label_reads ... ok`（本机真实 `VERIFIED`，未 skip）；`Ran 4 / OK` |
| 7 | `python3 -m py_compile scripts/workflow_ctl.py scripts/wf/dag.py scripts/wf/decision/broker.py scripts/flow_gate.py eval/intent/runner/zcode_sandbox.py` | `COMPILE_OK` |

**受控并发探针（/tmp 独立脚本，未改仓库；复刻上一轮相同的双进程竞争）**：

```
{"mode":"finalize","results":[{"recovered":1},{"recovered":0}],"total":1,"applied":1,"resumed":1,"target":"VALUE=1"}
{"mode":"loadgraph","results":[{"recovered":0},{"recovered":1}],"total":1,"applied":1,"resumed":1,"target":"VALUE=1"}
```

- `finalize` 模式：让持租约进程在 `_finalize` 前延迟 3s（模拟调度延迟）；另一进程即时尝试 → 被 lease 拒绝（`recovered:0`）；**合计 1、`applied` 记录恰为 1**。
- `loadgraph` 模式：让某进程在顶层 `load_graph`（读到 `running`）后、进入 lease/重载前延迟 3s；另一进程先取租约并完成；延迟进程取租约后**重载图谱见 `review` 而跳过** ⇒ **合计 1**。
- 对照：上一轮同探针在 `bb47935` 得 `total 2 / applied 2 / resumed 2`。→ **R-01 闭环**。

**默认选项 / zcode 探针**：`stored option count: 4` → `present --format zcode` → `rc=2 status=NEEDS_DECISION tool=AskUserQuestion`，`questions=1 / options_in_q0=4`，`next_action` 非空，`respond_command` 含 `--challenge` → **R-02 闭环**。

---

## Standards

- 无仓库内 lint/静态规则门禁（无 `ruff`/`.flake8` 强制配置），不以外部规则判“违规”；`py_compile` 通过。
- 新增/修改代码风格与既有 `cmd_*`、`LeaseStore`、`sandbox` 一致；`_safe_runtime_path`、lease reclaim 逻辑可读、含注释与失败分支。
- **同一事实唯一权威落点**：R-02 由“默认 5 vs zcode 2–4”两处不一致收敛为单一默认 4，消除了重复真相。
- 机器事实：`004177c` 仅 8 个文件（含 2 份报告、1 份 attack-list），**未新增测试文件**；因此本轮修复的正确性由**受控探针 + 既有套件**共同取证（见上），非新增单测。
- 既有 `ResourceWarning`（`flow_gate.py:476`、`verify.py:5792`）非本次引入、未加重。

### 本轴未覆盖

- **正确性缺陷**不由 Standards 轴判定；本流水线中该类**无归属角色**（规约集登记的已知空白），不可据本轴推断正确性。
- **安全专项测试 / 渗透测试**不由本轴判定，且不被 Architecture & Risk 的架构级检查替代。
- **性能退化**不由本轴判定；唯一通道是性能基准支援角色（只出证据、不评判）。

## Spec（逐条核对 `specs/trusted-evidence-and-reuse-precision/spec.md`）

- **R1 可信查询证据（VM-R1-1..9）**：三入口（候选应用 / codebase-aware / reuse-first）统一调用 `code_assets.verify_search_evidence`（fail-closed）；`test_trusted_evidence_and_legacy`+`test_code_assets` 70 项全绿。**通过**。
- **R2 可信历史兼容授权（VM-R2-1..6）**：能力解析单点，未自声明放行；`test_identity_verifier` 保留“bootstrap 后换宿主 ⇒ BLOCKED”负样本。**通过**。
- **R3 可解释引用证据（VM-R3-1..4）**：声明/局部变量/导入/注释/字符串/测试名不算复用，构造/调用/注入/继承/组合给证据类型。**通过**。
- **R4 入口一致与行为不回退（VM-R4-1/2）**：三入口一致使用可信校验；`sandbox` `enforced = available and implemented` 消除“bwrap 存在即 PASS”的假判定（诚实化，不回退）；`flow_gate` capability 解析失败改 fail-closed；`zcode_sandbox` runtime 放行加保护根。R4 的“隔离机制行为不回退”**通过**（放行面被收窄到特定解释器前缀，且 `/,/Users,home,受保护根` 被拒）。**通过**。
- **scope creep**：`test_fh09_scenarios.py`（A–I）覆盖既有 `wf.requirements`（未改该模块），属补充验收证据而非产品面扩张；`zcode_sandbox` runtime 放行为使隔离自检可运行所必需。未发现越界改动。

### 本轴未覆盖

- 规约**未定义** `present --format zcode`、`NEEDS_DECISION` 与“多进程恢复恰好一次”语义；R-01/R-02 只能以 R4“既有机制行为不回退 / 入口一致”与工程正确性追责，**不构成**对规约的越界指摘。**建议**（advisory）归档前把“并发恢复恰好一次”与“宿主弹窗选项上限”补入已知边界或 R4 验收说明。
- 规约集未声明“并发恢复”验证项；本轴不据此声明已覆盖并发安全性（由 Architecture & Risk 的受控探针承担）。

## Architecture & Risk

- **并发正确性（已修复）**：`recover_incomplete` 纳入 `LeaseStore` 串行化并在锁内重载图谱，`_finalize` 不再可能对同一候选被两进程各执行一次；受控探针两模式均 `total=1`。租约按 `pid` 回收死进程，避免 SIGKILL 后永久卡死。**通过**。
- **剩余风险（Low，已登记，不阻断）**：① lease `ttl=300s`；若单次 `apply+test+commit` 超过 5 分钟，过期租约可被第二次进程回收 → 理论 double finalize 窗口；触发条件 = 单任务 finalize > 5 分钟。② `recover_incomplete` 的 `finally: leases.release(...)` 未包 `try/except Rejected`；若租约在 finalize 期间过期被改写，release 会抛错（发生在 finalize 成功之后）。建议下轮加固，不阻断本轮。
- **隔离诚实化（正向）**：`sandbox.probe()` 的 `implemented/enforced` 分离与 `zcode_sandbox._safe_runtime_path` 共同确保“未实现/过宽放行不得判 PASS”；本机 macOS `enforced:True`、confine 测试实跑通过；`/`、`/Users`、home、`/private/etc` 均被拒。
- **数据所有权 / 失败模式**：恢复路径现与主流程同源（均用 lease），“控制器是唯一写者”的并发前提恢复成立。
- **可运维性**：`present` 两分支遗留的 `UNSUPPORTED`（如 >4 决策或显式 5+ 选项）仍无 `next_action`；但默认路径（4 选项）已可用，属边缘分支 **Low/advisory**，触发条件 = 单 change 待决 >4 条或专家显式给 5+ 选项时补回退指令。

### 本轴未覆盖

- **正确性缺陷**在本流水线**无归属角色**（已知空白）——本轴仅从并发契约/失败模式角度复核 R-01；不据此声明已覆盖全部正确性。
- **安全漏洞**：本轴做架构级检查（runtime 放行边界），**不替代**安全专项测试/渗透测试。
- **性能退化**：本轴不评判；性能基准支援角色只出证据。
- **长时间/多核压测**：本轮仅双进程受控探针；未做 >5 分钟 finalize 的租约过期压力与跨机验证（见剩余风险①）。

---

## 结论

**Verdict: `pass`**（`attempt = 7`，无返工模式）

- R-01 并发 double-finalize：**已修复并经受控探针证实**（同探针 `2→1`）。
- R-02 zcode 5 选项死路：**已修复**（默认 4 → zcode `NEEDS_DECISION` 可呈现）。
- R-03 runtime 放行过宽：**已修复**（保护根/home/`/` 均被拒）。
- R-04 能力解析 fail-open：**已修复**（异常 → fail-closed）。
- 两批指定测试与扩展回归全绿；`CI=1` 与普通一致；身份/宿主校验**未**为过测而稀释（`test_identity_verifier` 负样本保留）。
- 遗留 Low/Advisory（R-05 文案、R-06 缺确定性回归测试、租约 TTL/release 边界、`UNSUPPORTED` 无 `next_action`）已登记并附触发条件，**不构成**本轮阻断。

**独立性声明**：`isolation=new-context`；本结论只对本报告覆盖范围成立；**`pass` 不表示“代码没有问题”**，仅表示三轴范围内未发现阻断缺陷。本报告未修改任何代码/测试/规约/证据/workpad。
