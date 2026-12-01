# QC Report: trusted-evidence-and-reuse-precision

**Change**: `trusted-evidence-and-reuse-precision`
**结论**: `pass`
**返工模式**：`—`
**attempt**: `1`
**审查者角色**: `project-manager-senior`（只审不修）
**isolation**: `new-context`（独立 subagent，未继承实现者中间推理；仅读仓库产物 + 复跑校验器）
**被审产物集**: `specs/trusted-evidence-and-reuse-precision/spec.md` + `execution-contract.md` + `design.md` + `acceptance-samples.md` + `equivalence-inventory.md` + `acceptance-attack-list.md` + `test-strategy.md` + `requirement-trace.md` + `architecture-fitness.md` + `evidence/**`（对照 `proposal.md` / `clarify.md` / `requirements-decomposition.md` / `CONTEXT.md` / ADR-0004/0005/0007）

> **硬隔离**：本报告由新 context 独立产出，结论仅覆盖上述被审产物集；未将实现者推理带入。
> **填空纪律（N7）**：语义对抗三节均已填写（含 finding / 显式 N/A+理由）。

## 结论

**结论**：`pass`
**返工模式**：`—`（pass 不适用）
**依据**：8 项指定机械核（`specs` / `clarify` / `acceptance-coverage` / `test-evidence --strict` / `trace` / `constituent-depth` / `business-landing` / `human-brief`）全部 exit 0 PASS；G2 的枚举 fatal 项均通过；三个目标缺陷（F2 伪造 NEW、F4 自声明 legacy、F3 同名声明复用）在代码与正反样本层已真实关闭。存在若干语义层 advisory（其中 evidence 计数项与 trace orphan-AS 项经 follow-up 复核均已 **resolved**，详见 Non-blocking 与 limitations），均不落在 G2 被审产物集的 fatal 判定内，且不改变缺陷关闭结论，故不阻断；其余语义项建议在 G3/归档前收敛。

## Mechanical checks（fatal 七项 + 既有）

> 复核方式：直接读取 `scripts/wf/code_assets.py`、`scripts/wf/capabilities.py`、`scripts/flow_gate.py`、`scripts/verify.py`、`tests/test_trusted_evidence_and_legacy.py` 并复跑校验器，未采信开发自述。

| 检查 | 结论 |
|------|------|
| Validation Matrix | pass（`verify.py specs` PASS；`## Validation Matrix` 行首锚定 1 次；VM-R1-1..R4-2 均 6 列、分级 ∈ {fatal}） |
| Definition of Done | pass（`## Definition of Done` 1 次；非规则变更类，第 10 条 N/A 理由成立：改动仅 scripts/tests，未动规则文档/词汇表/配置清单） |
| R↔V 覆盖 | pass（`check_specs` ③：`reqs={1,2,3,4}`、`seen={1,2,3,4}`，正反向差集空） |
| 规约无路径/代码片段 | pass（spec.md 无文件路径、无代码块；仅 R1 行内反引号标识三个分析字段名 `trust/source/executed`，属轻度实现词泄漏，见 Non-blocking） |
| 双向样本 G/B | pass（`acceptance-samples.md` 每 AS 行成对给出正常/异常；`test-quality` PASS；6 正 + 6 反原始样本实跑 OK） |
| 边界类 R↔E | pass（`acceptance-samples.md` 三 seam × 边界类勾选表齐备；`test-quality` PASS） |
| 可证伪证据 | pass（`test-strategy.md` §4″ 反向验证 4 行结论"抓住"；`evidence/reverse-samples.txt` 与 `positive-samples.txt` 为真实 `unittest` 输出：各 Ran 6 / OK / EXIT=0） |
| AS 同轮非空 | pass（`acceptance-samples.md` AS-T1-1..AS-T4-2 非空） |
| design §0 无 stale 入 G2 | pass（`design.md` §0 S1–S5 均 `human-ok`，无 stale） |
| 术语入表 | advisory（未新增机制术语；ADR-0004 一致；无阻断） |
| 意图↔REQ↔设计/任务/AS 追溯 | pass（`verify.py trace` exit 0；orphan-AS 已解决：AS 列改用精确 ID AS-T1-1/T2-1/T3-1/T4-1）；AS-T4-1 正向入口覆盖仍为 advisory（见追踪链） |

### 指定校验命令实际输出（原样摘录）

```text
$ python3 scripts/verify.py specs --change trusted-evidence-and-reuse-precision      # exit 0
  ✅ specs: PASS
       检查 36 份规约（共享 + 各 change delta，不含归档）
PASS=1 FAIL=0 SKIP=0

$ python3 scripts/verify.py clarify --change trusted-evidence-and-reuse-precision    # exit 0
  ✅ clarify: PASS
       trusted-evidence-and-reuse-precision/clarify.md: checked
PASS=1 FAIL=0 SKIP=0

$ python3 scripts/verify.py acceptance-coverage --change trusted-evidence-and-reuse-precision   # exit 0
  ✅ acceptance-coverage: PASS
       术语 4 / fatal 项 4 / advisory 2 / 对抗者专家 + 模板 + 活库示范
PASS=1 FAIL=0 SKIP=0

$ python3 scripts/verify.py test-evidence --strict --change trusted-evidence-and-reuse-precision # exit 0
  ✅ test-evidence: PASS
PASS=1 FAIL=0 SKIP=0

$ python3 scripts/verify.py trace --change trusted-evidence-and-reuse-precision      # exit 0
  ✅ trace: PASS
       openspec/changes/trusted-evidence-and-reuse-precision/requirement-trace.md (G2): 4 行
       ADVISORY: ERROR: ... 孤儿 AS AS-T3-1（映射有、trace 无） | FIX: trace AS 列引用或从映射删除
       ADVISORY: ERROR: ... 孤儿 AS AS-T4-1（映射有、trace 无）
       ADVISORY: ERROR: ... 孤儿 AS AS-T1-1（映射有、trace 无）
       ADVISORY: ERROR: ... 孤儿 AS AS-T2-1（映射有、trace 无）
PASS=1 FAIL=0 SKIP=0

$ python3 scripts/verify.py constituent-depth --change trusted-evidence-and-reuse-precision # exit 0
  ✅ constituent-depth: PASS
       活动 change trusted-evidence-and-reuse-precision 构成深度表形状: 核 7 行
PASS=1 FAIL=0 SKIP=0

$ python3 scripts/verify.py business-landing --change trusted-evidence-and-reuse-precision   # exit 0
  ✅ business-landing: PASS
       活动 change trusted-evidence-and-reuse-precision 业务落地映射: 核 4 行
PASS=1 FAIL=0 SKIP=0

$ python3 scripts/verify.py human-brief --change trusted-evidence-and-reuse-precision        # exit 0
  ✅ human-brief: PASS
       活动 change trusted-evidence-and-reuse-precision human-brief 形状: OK
PASS=1 FAIL=0 SKIP=0
```

补充（trace 严格模式）：follow-up 复核 `python3 scripts/verify.py trace --change trusted-evidence-and-reuse-precision`（含 `--strict`）均 exit 0 PASS（4 行，无 orphan-AS）。`requirement-trace.md` AS 列已由区间写法改为精确 ID（AS-T1-1/T2-1/T3-1/T4-1），原 orphan-AS 已消除。

## 追踪链（意图 → 需求 → 设计/选型 → 任务 → 测试）

> 机械核 = `python3 scripts/verify.py trace`（advisory；`--strict` 升 FAIL）。语义冲突由本裁判判断。

| 链路 | 结论 | 证据 / 缺口 |
|------|------|-------------|
| INT → REQ 映射完整 | pass | `requirement-trace.md` §0：INT-1 → REQ-T1..T4 四行 mapped；`clarify.md` §0″/§1′ 对应 |
| REQ → design / ADR / selection | pass | `requirement-trace.md` §1：REQ-T1→design S1/D1、REQ-T2→S2/D2、REQ-T3→S3/D3、REQ-T4→S1–S3/§14；`selection-matrix.md` 选 B；ADR-0004/0005/0007 一致 |
| REQ → task → AS / 测试 | pass（trace）/ advisory（AS-T4-1 正向覆盖） | 映射存在（T01..T06 ↔ REQ-T1..T4 ↔ AS-T1..T4）；AS 列已改用精确 ID（AS-T1-1/T2-1/T3-1/T4-1），`verify.py trace`（含 `--strict`）exit 0、无 orphan-AS（follow-up 复核确认）。仍存 AS-T4-1 的"正常路径"列（真实入口接受真实记录）无对应入口级正向测试（仅负向入口测试）的 advisory。 |
| 缺失 / 冲突处置 | 已登记 | 上述两端均落 Non-blocking；建议 `requirement-trace.md` AS 列改为逐个 AS-ID 枚举以消除 orphan-AS，并在 `EntryPointTests` 补一条入口级正向（真实记录在 flow_gate/verify 入口通过）。 |

## 语义对抗（默认 advisory；导致不可测或范围漂移 → Blocking）

### 1. 一致性

> API/契约字段 vs 数据模型 vs 错误路径；术语 vs CONTEXT；与 ADR 冲突。

- **finding（advisory）R1 声明的 change/task（及 workspace）绑定在真实主路径未被强制。**
  - `spec.md` R1 要求记录"与项目、工作区、代码指纹、…、change/task 绑定"，`architecture.md` §5 亦写"查询记录绑定项目、工作区、指纹、change/task、结果哈希"。
  - 但 `scripts/wf/code_assets.py` 的 `analyze()` 调用 `record_search(...)` 时**从不传入 `change`/`task`**（见 `analyze` 内 4 处 `record_search` 调用，均无 `change=`/`task=`），故真实分析产出的记录 `change=None, task=None`。
  - `_compare_stored_search` 的跨域检查为 `if analysis.get(field) is not None and str(analysis.get(field)) != str(stored.get(field) or "")`（`("change","task")` 循环）——仅当**分析文件自述** change/task 时才可能拒绝；真实 `analyze()` 输出不含 change/task，故"跨 change/task 借用"在真实路径不会被拒。
  - `workspace` 虽纳入签名并被 entry↔stored 比对，但**未**与"当前工作区"比较，无 workspace-借用拒绝样本/VM。
  - 影响：VM-R1-5（"跨项目/change/task 借用 → 被拒"）的测试 `test_other_change_binding_is_rejected` 用合成记录（analysis 显式声明 `change="mine"`）证明，未覆盖真实路径；不重开 F2（整段伪造仍需密钥/实记录），但属规格对实现的**超集声明**（SPEC 优先下应以规约集收敛：要么让 `analyze` 绑定 change/task，要么把 R1 收窄为"若提供则绑定"）。

### 2. 遗漏

> 并发与幂等、清洁上下文、耦合链路、量级阶梯、失败回滚、生命周期恢复、权限/脱敏；对照适用边界类（权威见 `test-quality` R1）。

- **finding（advisory）"三个真实入口"中的候选应用入口缺入口级测试，且 AS-T4-1 正向入口路径未测。**
  - `proposal.md` §2.4、`design.md` §4 S1、DoD 第 5 条均声称"三个真实入口（候选应用 / codebase-aware / reuse-first）统一使用可信校验"。
  - 代码确已接线：`scripts/workflow_ctl.py:242` `CA.verify_applied(analysis, text)`（`_finalize`，NEW 走可信回读）、`scripts/flow_gate.py:490` 与 `scripts/verify.py:5817` 走 `verify_search_evidence`。
  - 但 `EntryPointTests` 只覆盖 `verify.check_reuse_first` 与 `flow_gate._codebase_aware_gate`（VM-R4-1 亦只声明这两者）；`workflow_ctl._finalize` 的 NEW 拒绝与 AS-T4-1"真实入口接受真实记录"的正向路径**无入口级断言**。属样本完整性缺口，不影响已有负向证明。
- **finding（advisory）R3 的 "delegation" kind 未被单独断言。**
  - `acceptance-samples.md` AS-T3-4 列 `test_composition_and_delegation`，但 `tests/test_trusted_evidence_and_legacy.py::test_composition_and_delegation` 仅断言 `composition`（未断言 `delegation` 的 `::` 分支），`_text_evidence` 的 delegation 分支未直接被该 AS 兜住。

### 3. 过度设计

> MVP / Explicit Non-Goals 外的抽象；无 QAS 驱动的额外层。

- N/A + 理由：本 change 限定在既有模块内最小扩展（`selection-matrix` 选 B）。新增仅 `scripts/legacy_ctl.py` 运维命令（对应 proposal §5 可运维声明）、`openspec/legacy-registry.json`（R2 数据落点）、HMAC 证据存储（R1 机制），均一一对应 QAS-1..4 / VM-R1..R4，未引入独立证据服务或新抽象层。`verify_applied(NEW)` 与 `verify_search_evidence` 有轻微重复的"NEW 缺理由"检查，但属同一 fail-closed 校验的两处调用，不构成过度抽象。

### 对抗 → AS 落点（N10 / T6）

| 对抗项 | 影响 | 建议 | 落到 AS-id 或「新建 AS」 |
|--------|------|------|-------------------------|
| R1 change/task/workspace 绑定在真实 analyze 路径未强制 | 跨 change/task 借用在真实路径不被拒；规格超集声明 | 让 `analyze` 绑定当前 change/task，或在核验时对"分析未声明"也拒绝；并补 workspace 比对 | 新建 AS-T1-10（真实 analyze 记录带 change/task 绑定；缺省/异 change 被拒） |
| 候选应用入口（workflow_ctl `_finalize`）无入口级测试；AS-T4-1 正向未测 | DoD"三入口"证据偏弱 | 补 `EntryPointTests` 正向（真实记录经入口通过）+ 候选应用 NEW 拒绝 | 新建 AS-T4-3（workflow_ctl 候选应用拒绝伪造 NEW / 接受真实 NEW） |
| delegation kind 未被断言 | AS-T3-4 覆盖名实不符 | 在 `test_composition_and_delegation` 增 delegation 断言或拆分为独立正向样本 | 归入 AS-T3-4（补断言） |

## Structured issues（可选 JSON 围栏，N9）

```json
[
  {"issue": "R1 change/task/workspace binding not enforced on real analyze path", "impact": "cross-change/task borrow accepted in production; spec over-claims", "suggestion": "bind change/task in analyze() or reject when analysis omits them; add workspace compare", "as_ref": "新建 AS-T1-10"},
  {"issue": "workflow_ctl candidate-application entry and AS-T4-1 positive path untested", "impact": "DoD 'three entries' evidenced only by static reading", "suggestion": "add EntryPointTests positive + workflow_ctl NEW reject", "as_ref": "新建 AS-T4-3"},
  {"issue": "delegation kind not asserted in test_composition_and_delegation", "impact": "AS-T3-4 coverage name/assert mismatch", "suggestion": "assert delegation or split sample", "as_ref": "AS-T3-4"},
  {"issue": "trace AS column uses ranges (AS-T1-1..9), not machine-expandable", "status": "resolved", "resolution": "AS column now uses exact ids; verify.py trace (incl --strict) exit 0, no orphan-AS", "as_ref": "AS-T1-1/T2-1/T3-1/T4-1"},
  {"issue": "evidence/test-results.md per-module counts inaccurate", "status": "resolved", "resolution": "regenerated from actual runs; verified 522 shown / 516 pass / 1 known env fail / 5 skip; targeted 107; per-module 60/7/34/6 (trusted 20/18/18/4)", "as_ref": "—"}
]
```

## Blocking (fatal)

1. **无。** G2 枚举 fatal 项（Validation Matrix / DoD / R↔V 覆盖差集 / 规约无路径无片段 / 双向样本 / 边界类覆盖差集 / 可证伪证据 / 等价类映射 / 对抗分级与关闭 / 人读摘要 / 构成深度 / 业务落地 / 选型两方案）均通过（机械核或可复核的人工核对）。8 项指定机械核全部 exit 0 PASS。
   说明：`trace --strict` 的 exit 1 与 `test-evidence` 的通过并不矛盾——前者按 AGENTS 属 advisory、本次要求为非 strict；后者按 `_te_claim_problems` 与 coverage passing↔test-results 核对通过（T-REG 行状态带括注，未被计为精确 `passing`）。上述语义/证据缺口均落在 G2 被审产物集之外的深度层面，列为 advisory。

## Non-blocking (advisory)

- **[resolved] 证据计数不准**：`evidence/test-results.md` 已按真实输出重生成并复跑对齐。本裁判独立复跑核对：per-class `TrustedSearchEvidenceTests`=20 / `LegacyRegistryTests`=18 / `ReferenceEvidenceTests`=18 / `EntryPointTests`=4（合计 60）；per-module `test_trusted_evidence_and_legacy`=60、`test_code_assets`=7、`test_final_hardening`=34、`test_codebase_aware_gate`=6（合计 107），与 `evidence/targeted-tests.txt` 的 Ran 107 / OK / exit 0 一致；全量 `discover` → Ran 522 / 通过 516 / 失败 1（已知 env `test_intent_sandbox`）/ skipped=5 / exit 1，与 `evidence/full-regression.txt` 一致。原 37/8 偏差与 108≠103 的内部矛盾已消除，该项关闭。
- **[resolved] trace orphan-AS**：`requirement-trace.md` AS 列已改为精确 ID（AS-T1-1/T2-1/T3-1/T4-1），`python3 scripts/verify.py trace --change ...`（含 `--strict`）exit 0 PASS、无 orphan-AS；该项关闭。相关但独立的 AS-T4-1 正向入口覆盖 advisory 仍保留（见下）。
- **R1 change/task（及 workspace）绑定在真实 analyze 路径未强制**（见语义对抗 1）：建议 Phase 3 前以规约集收敛（绑定或收窄 R1）并补 AS。
- **候选应用入口与 AS-T4-1 正向缺失入口级测试**（见语义对抗 2）。
- **delegation kind 未断言**（见语义对抗 2）。
- **spec R1 行内反引号泄漏实现字段名**（`trust`/`source`/`executed`）：非路径非代码块，机械核通过；建议改为抽象措辞以免规约绑定实现命名。
- **acceptance-attack-list 未显式给出严重度列**：以"关闭/残留风险 + owner"作为处置分级，机械核 `acceptance-coverage` 通过；如后续要求显式 高/中/低，可增列。

## 补充验收复核（supplementary evidence）

> 独立复跑/读原始捕获，核对 `supplementary-matrix.md` 与 `supplementary-error-triage.md` 是否越权，以及计数是否对齐。

- **NE 不越权（确认成立）**：FH09 / FH11 / A01–A12 / 18-error 逐项分类在表中均为 **NOT_EVALUATED**，与原始证据一致——FH09 `fh09-interview-status.txt` 显示 `state=exploring / baseline=null / req_exit=2`；FH11 `host-probe.json` 仅 ZCode 能力探测（`interactive=false`，Cursor/Claude/Codex/Cline 未实测）；A01–A12 `a01-a12-source-status.md` 声明原文缺失、拒绝以派生表充数；18-error `supplementary-error-triage.md` §3 逐项 NE（参考环境 0 errors 未复现）。未见把 NE 写成 PASS。
- **FH10 PASS 与原始捕获一致**：`fh10-codegraph.txt` 的 CONTEXT phase=2/4 均为 `codegraph_status=OK hits=20 version=1.6.4 pin_match=True layers=9`。注：同文件 `flow_gate` 的 phase-2/4 行为 FAIL（缺 reuse-analysis / requirement baseline，与本 change 无关）；matrix 已将 FH10 限定为"CodeGraph 注入"，未越界。
- **FH12 PASS 与原始捕获一致**：`fh12-os-kill.txt` = `Ran 1 / OK / exit 0`；`fh12-os-kill-summary.md` 已声明覆盖边界（断电/多进程/跨机仍 NE）。
- **计数核对（最新快照）**：`full-regression.txt` = **533** / 1 known env failure / 5 skip，与 `test-results.md` 总计 533（527 通过 / 1 失败 / 5 skip）、`supplementary-matrix.md` 的 "Ran 533"、以及本裁判实跑 `discover` = 533 **一致**；`fault/controller 37 OK` = `test_fault_injection`(7) + `test_workflow_runtime`(30) → 实跑 `Ran 37 / OK` ✓；`OS-kill 1` ✓；`runtime/cline 25`（`cline-runtime-tests.txt` pass 25）✓；Docker/model 5 skipped（`skipped-env-tests.txt` Ran 8 / skipped=5）✓；sandbox 1 FAIL(env)（`sandbox-tests.txt`）✓；CodeGraph 1.6.4 / 20 hits ✓。
- **[resolved] 定向计数 discrepancy**：`targeted-tests.txt` 已重生成并复跑对齐为 `Ran 111 / OK / exit 0`（= 63 trusted + 7 code_assets + 35 final_hardening + 6 codebase_aware_gate），与 `test-results.md` 的"原始输出"引用（111）及本裁判实跑（111）一致。matrix 仅引用 `full-regression.txt`(533)，`matrix` 本身不越权；该项闭环。
- **次要 labeling（已消解）**：`supplementary-error-triage.md` 现同时列出 `Ran 525`（base `e168234`）与"补充修复后 `Ran 533`"两行，base-vs-post-fix 已显式区分，不再构成假矛盾。
- **并发编辑提示（已收敛）**：本轮核对期间工作树被并发修改（HEAD=`e168234` 之上仍有未提交改动，实测从 526→533 收敛）；现 `full-regression.txt`=533、`targeted-tests.txt`=111、`test-results.md`=533/527/1/5、matrix=533、实跑=533/111 均已一致；证据冻结后可再复跑一次作最终确认。

## limitations

- 本结论覆盖不到：本 change 目标三缺陷之外的通用正确性、性能退化、安全专项/渗透测试（Phase 4 轴与安全专项的职责，非本 G2 覆盖）。
- 本结论不覆盖真实主机的同机同权限攻击（读取 `.flow/code-assets/evidence.key` / `.flow/legacy/registry.key` 自行签名）——`acceptance-attack-list.md` 已登记为残留风险并移交归档，属既定信任边界。
- 未解决的未知：R1 change/task/workspace 绑定在真实路径的实际强度（需补样本或收窄规约后才能宣称）；`delegation` 分支在真实候选语法上的覆盖度。
- `evidence/targeted-tests.txt`=111 已与现树/`test-results.md` 对齐（定向计数 discrepancy 已闭环）；`full-regression.txt` / `test-results.md` / matrix 已一致于 533（533/527/1/5）；NE 判定与缺陷关闭不受影响。
- CodeGraph 生命周期：**早前轮次**本机未授权（DEGRADED），`architecture-fitness.md` §3 当时以兜底 `rg` + 实际输出（`evidence/structure-impact.txt`）代替；**补充验收轮次该机已可用**：CodeGraph 1.6.4、`pin_match=True`、Phase 2/4 context 注入 20 hits（见 `evidence/fh10-codegraph.txt`；`architecture-fitness.md` §3 亦已更新为"本轮已可用"）。兜底 `rg` 输出仍保留以支持无 CodeGraph 环境复跑。该项**不**把 FH09/FH11/A01–A12/18-error 的 NOT_EVALUATED 升级为 PASS。

## 复核记录（回归验证）

- 上轮：无（本 change 首次 G2）。
- 首轮（follow-up 前）：独立复跑 8 项指定机械核 + `test-quality` / `assumptions`（均 PASS）；独立重跑 `test_final_hardening`(34)、`test_codebase_aware_gate`(6)、`test_trusted_evidence_and_legacy`(56)、`test_code_assets`(7)、定向合集(103 OK)、全量(517/1fail env/5skip)；据此定位 evidence 计数偏差；对照 spec↔code 定位 R1 绑定深度缺口。未修改除本报告外的任何文件，未修改 workpad。
- 复核（follow-up）：被审方已按真实输出重生成 `evidence/test-results.md`、`evidence/full-regression.txt`、`evidence/targeted-tests.txt`。本裁判独立复跑核对：per-class 20/18/18/4=60；per-module 60/7/34/6=107（targeted Ran 107 / OK / exit 0）；全量 Ran 522 / 516 通过 / 1 known env fail / 5 skip / exit 1。计数准确性 finding 判定为 **resolved**；其余 finding 维持不变。
- 复核（follow-up 2）：`requirement-trace.md` AS 列由区间 glue 改为精确 ID（AS-T1-1/T2-1/T3-1/T4-1）；本裁判复跑 `python3 scripts/verify.py trace --change trusted-evidence-and-reuse-precision`（含 `--strict`）均 exit 0 PASS、无 orphan-AS。trace orphan-AS finding 判定为 **resolved**；其余 finding 维持不变。
- 复核（follow-up 3，补充验收）：核对 `supplementary-matrix.md` / `supplementary-error-triage.md` 及原始捕获——FH09 / FH11 / A01–A12 / 18-error 均 **NOT_EVALUATED**（未越权）；FH10（CodeGraph 1.6.4 / 20 hits / pin_match / layers 9）与 FH12（`Ran 1 / OK`）与原始捕获一致；`fault/controller 37`(7+30)、OS-kill 1、runtime/cline 25、skipped 5、sandbox 1 FAIL(env) 均核对通过；`full-regression.txt`=533、`test-results.md`=533/527/1/5、classifier 6 OK、`targeted-tests.txt`=111、实跑=533/111 一致。CodeGraph 限制已由 DEGRADED 更正为"早前 DEGRADED / 补充轮已可用（1.6.4, pin_match, 20 hits）"，NE 项不升级。verdict 维持 `pass`。

## Routing

- `pass` → 主 Agent 写 G2 baseline-hash + `verified=true`（裁判不写台账）。建议将本报告 Non-blocking 中仍未关闭的语义项（R1 绑定深度、AS-T4-1 正向入口覆盖、delegation）作为 G3 前置条件跟踪，R1 绑定深度缺口以独立小 change 收敛，避免归档时宣称"跨 change/task 已被拒"的超集结论。（"证据计数修正"与"trace AS 枚举"已 resolved。）
