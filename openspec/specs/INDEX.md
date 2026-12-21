# 共享规约索引（openspec/specs/INDEX.md）

> 本目录是**共享规约目录** —— Phase 5 的同步目标，与 Phase 1 的**变更局部规约目录**（`openspec/changes/{name}/specs/`）是**两个不同的落点**（配置清单分开声明）。
> 本文件是该目录的**索引**：只登记「有哪些 capability、从哪个 change 同步而来、同步时点与内容指纹」，**不承载任何 change 的运行状态**。
> **状态权威落点 = 各 change 的 workpad（台账）**；本文件与 workpad 冲突时，一律以 workpad 为准。

## 同步记录

| change | 归档路径 | 同步时间 | 新增 | 更新 | 标注（deprecated） | 冲突 | 结果 |
|--------|----------|----------|------|------|--------------------|------|------|
| `a09-audit-closure-and-review-delegation` | `openspec/changes/archive/2026-12-01-a09-audit-closure-and-review-delegation/` | 2026-12-01 | **1**（`a09-audit-closure-and-review-delegation`） | 0 | 0 | **无** | 已同步（证据载体；未单独过 G0–G5） |
| `trusted-evidence-and-reuse-precision` | `openspec/changes/archive/2026-12-01-trusted-evidence-and-reuse-precision/` | 2026-12-01 | **1**（`trusted-evidence-and-reuse-precision`） | 0 | 0 | **无** | 已同步 |
| `acceptance-coverage-anti-lazy` | `openspec/changes/archive/2026-11-12-acceptance-coverage-anti-lazy/` | 2026-11-12 | **1**（`acceptance-coverage-completeness`） | **2**（`criterion-authorship` R6 / `gate-quality` R9） | 0 | **无** | 已同步 |
| `test-quality-depth-ladder` | `openspec/changes/archive/2026-11-12-test-quality-depth-ladder/` | 2026-11-12 | 0 | **1**（`test-quality` 7→10） | 0 | **无** | 已同步 |
| `symphony-design-adoption` | `openspec/changes/archive/symphony-design-adoption/` | 2026-09-15T00:24+08:00 | 5 | 0 | 0 | **无** | 已同步 |
| `bidirectional-criterion-samples` | `openspec/changes/archive/bidirectional-criterion-samples/` | 2026-09-19T02:20+08:00 | 0 | **1**（`gate-quality` 新增 R7） | 0 | **无** | 已同步 |
| `declaration-integrity` | `openspec/changes/archive/declaration-integrity/` | 2026-09-23T10:20+08:00 | **1** | 0 | 0 | **无** | 已同步 |
| `criterion-authorship` | `openspec/changes/archive/criterion-authorship/` | 2026-09-23T10:34+08:00 | **1** | **4**（`gate-quality` / `doc-config-governance` / `progress-observability` / `pipeline-declaration-integrity`：判据数字与样本小节） | 0 | **无** | 已同步 |
| `scope-closure` | `openspec/changes/archive/scope-closure/` | 2026-09-23T10:58+08:00 | **1** | 0 | 0 | **无** | 已同步 |
| `criterion-reachability` | `openspec/changes/archive/criterion-reachability/` | 2026-09-23T14:25+08:00 | **1** | 0 | 0 | **无** | 已同步 |
| `edge-case-test-quality` | `openspec/changes/archive/edge-case-test-quality/` | 2026-10-10T02:20+08:00 | **1**（`test-quality`） | **1**（`gate-quality` 新增 R8） | 0 | **无** | 已同步 |
| `completion-verification` | `openspec/changes/archive/completion-verification/` | 2026-10-10T04:00+08:00 | **1**（`completion-verification`） | 0 | 0 | **无** | 已同步 |
| `completion-integrity-judge` | `openspec/changes/archive/completion-integrity-judge/` | 2026-10-10T06:00+08:00 | 0 | **1**（`completion-verification` 新增 R5） | 0 | **无** | 已同步 |
| `sdd-spec-acceleration` | `openspec/changes/archive/sdd-spec-acceleration/` | 2026-10-22 | **1**（`spec-acceleration`） | 0 | 0 | **无** | 已同步（补登记） |
| `sdd-agent-delivery-chain` | `openspec/changes/archive/sdd-agent-delivery-chain/` | 2026-10-22 | **1**（`agent-delivery-chain`） | 0 | 0 | **无** | 已同步 |
| `implementation-depth-adjudication` | `openspec/changes/archive/2026-11-16-implementation-depth-adjudication/` | 2026-11-16 | **1**（`implementation-depth`） | **1**（`gate-quality` R10） | 0 | **无** | 已同步 |
| `acceptance-gap-closure` | `openspec/changes/archive/2026-11-24-acceptance-gap-closure/` | 2026-11-24 | **2**（`intent-blind-evaluation` / `java-integration-evidence`） | **2**（`test-effectiveness-and-readability` R7/R8；`order-export` R9） | 0 | **无** | 已同步 |

本次（`implementation-handoff-actions-redo`）为 **D 归档收口**：无新增 capability；原 #20 保留；嵌套污染已隔离；原 D 遗留已登记。commands 40/40；**未**改上游 implement 技能。

原「本次（`implementation-handoff-actions`）为第 20 号 capability 登记」叙述已承接——以本段与上表为准。

原「本次（`requirement-ambiguity-mapping` → 收口 …）为第 19 号」叙述已过时——以本段与上表为准。

原「本次（`implementation-depth-adjudication`）为第 12 次同步」叙述已过时（表内已续增至 #20）—— 以本段与上表为准。

原第 12 次同步（`implementation-depth-adjudication`）：新增 1 个 capability（`implementation-depth`），更新 1 个（`gate-quality` 构成深度 fatal 接线）。

原第 10 次同步（`sdd-spec-acceleration`，补登记）：新增 1 个 capability（`spec-acceleration`）。

原第 9 次同步（`completion-integrity-judge`）为：无新增 capability，**更新 1 个**（`completion-verification` 新增 R5：完整性对账的机械判据 + 申报载体），无废弃标注。

原第 8 次同步（`completion-verification`）：新增 1 个 capability（完成判定：五门合取 + 独立验证位 `verified` + 完整性对账），无更新、无废弃标注。

原第 7 次同步（`edge-case-test-quality`）：新增 1 个 capability（`test-quality`）+ **更新 1 个**（`gate-quality` 新增 R8：Phase 2 清单承接 test-quality 的两项 fatal 核对），无废弃标注。

原第 6 次同步（`criterion-reachability`）：新增 1 个 capability，无更新、无废弃标注。

原第 5 次同步（`scope-closure`）：：新增 1 个 capability，无更新、无废弃标注。

原第 4 次同步（`criterion-authorship`）：：新增 1 个 capability + **更新 4 个**（按 diff 合并，仅判据数字与新增的双向样本小节变化），无废弃标注。

原第 3 次同步（`declaration-integrity`）：：新增 1 个 capability（`pipeline-declaration-integrity`），按「**新增能力 → 追加**」写入，无 diff 合并、无废弃标注。

合并策略按 `openspec-sync-specs` 技能：**新增能力 → 追加** / 更新能力 → diff 合并 / 废弃能力 → 标注不删除。
本次为**首个 change**（主规约目录此前不存在）⇒ 5 个 capability 全部按「**新增能力 → 追加**」写入，无 diff 合并、无废弃标注。

| `constituent-depth-exploration-loop` | `openspec/changes/archive/2026-11-16-constituent-depth-exploration-loop/` | 2026-11-16 | **1**（`business-landing-depth`） | **1**（`gate-quality` R11） | 0 | **无** | 已同步 |
| `tdd-readability-hardening` | `openspec/changes/archive/2026-11-17-tdd-readability-hardening/` | 2026-11-17 | **1**（`tdd-loop-readability`） | **4**（`doc-config-governance` R2 / `gate-quality` R12 / `criterion-reachability` R4 / `human-readable-layer` HB-R4-1） | 0 | **无** | 已同步 |
| `verify-honesty-and-scope` | `openspec/changes/archive/2026-11-22-verify-honesty-and-scope/` | 2026-11-22 | **1**（`verify-honesty`） | 0 | 0 | **无** | 已同步 |
| `capability-completeness` | （direct landing，非 archive change；规约直接落入共享目录） | 2026-11-22 | **1**（`capability-completeness`） | 0 | 0 | **无** | 已同步（非归档路径；R7 presence 增补） |

| `requirement-ambiguity-mapping` | `openspec/changes/archive/2026-11-22-requirement-ambiguity-mapping/` | 2026-11-22 | **1**（`requirement-ambiguity-mapping`） | 0 | 0 | **无** | 已同步（收口 change `requirement-ambiguity-mapping-sync-fix` 补登记） |
| `requirement-ambiguity-mapping-sync-fix` | `openspec/changes/archive/2026-11-22-requirement-ambiguity-mapping-sync-fix/` | 2026-11-22 | 0 | **1**（共享规约 status/VM/DoD + INDEX + selftest 三样本） | 0 | **无** | 已同步 |
| `implementation-handoff-actions` | `openspec/changes/archive/2026-11-22-implementation-handoff-actions/` | 2026-11-22 | **1**（`implementation-handoff-actions`） | 0 | 0 | **无** | 已同步 |
| `implementation-handoff-actions-redo` | `openspec/changes/archive/2026-11-22-implementation-handoff-actions-redo/` | 2026-11-22 | 0 | 0 | 0 | **无** | 已同步（D 台账/证据收口；嵌套污染已隔离） |
| `evidence-based-selection-order` | `openspec/changes/archive/2026-11-23-evidence-based-selection-order/` | 2026-11-23 | **1**（`evidence-based-selection-order`） | 0 | 0 | **无** | 已同步（收口见 redo） |
| `evidence-based-selection-order-redo` | `openspec/changes/archive/2026-11-23-evidence-based-selection-order-redo/` | 2026-11-23 | 0 | 0 | 0 | **无** | 已同步（B 台账/证据收口；L-B-* 已登记） |
| `topology-fault-derivation` | `openspec/changes/archive/2026-11-23-topology-fault-derivation/` | 2026-11-23 | **1**（`fault-derivation`） | 0 | 0 | **无** | 已同步（Change C；advisory 机械核 + Phase 3 fatal 形状第 6 项） |
| `order-export-dogfood` | `openspec/changes/archive/2026-11-24-order-export-dogfood/` | 2026-11-24 | **1**（`order-export`） | 0 | 0 | **无** | 已同步（Change E 狗粮；19 测试 + 定向变异 + 四判据） |
| `verify-summary-not-evaluated` | `openspec/changes/archive/2026-11-24-verify-summary-not-evaluated/` | 2026-11-24 | 0 | **2**（`verify-honesty` / `verify-json-summary`：分组三态 + NOT EVALUATED + 退出码 0/1/2 + JSON segments） | 0 | **无** | 已同步 |

本次（`verify-summary-not-evaluated`）为**校验器汇总出口修复**：新增分组三态（pass / fail / not_evaluated）；空组或全 SKIP ⇒ NOT EVALUATED 且退出 2；FAIL 优先退出 1；JSON 增加 overall/segments 并与文本同返回码。未新增子命令（42/42）。

原「本次（`order-export-dogfood`）为 Change E 狗粮归档」叙述已承接——以本段与上表为准。

## capability 清单

| # | capability | 规约文件 | frontmatter `status` | 来源 change | sha256（前 12 位） |
|---|-----------|----------|----------------------|-------------|--------------------|
| 1 | `state-machine-semantics` | `openspec/specs/state-machine-semantics/spec.md` | `synced` | `symphony-design-adoption` | `df9d10c48a17` |
| 2 | `gate-quality` | `openspec/specs/gate-quality/spec.md` | `synced` | … → **`edge-case-test-quality`** → **`implementation-depth-adjudication`**（R10；最近一次同步） | `36ca1c2fba42` |
| 3 | `progress-observability` | `openspec/specs/progress-observability/spec.md` | `synced` | `symphony-design-adoption` | `63f6cb1194db` |
| 4 | `doc-config-governance` | `openspec/specs/doc-config-governance/spec.md` | `synced` | `symphony-design-adoption` | `5cbe2e428c04` |
| 5 | `glossary-and-contract-precedence` | `openspec/specs/glossary-and-contract-precedence/spec.md` | `synced` | `symphony-design-adoption` | `b28be4c2c6e9` |
| 6 | `pipeline-declaration-integrity` | `openspec/specs/pipeline-declaration-integrity/spec.md` | `synced` | `declaration-integrity` | `692177a98b3a` |
| 7 | `criterion-authorship` | `openspec/specs/criterion-authorship/spec.md` | `synced` | `criterion-authorship` | `8d80800b2fcc` |
| 8 | `scope-closure` | `openspec/specs/scope-closure/spec.md` | `synced` | `scope-closure` | `8019aaeff038` |
| 9 | `criterion-reachability` | `openspec/specs/criterion-reachability/spec.md` | `synced` | `criterion-reachability` | `56f05cd236ec` |
| 10 | `test-quality` | `openspec/specs/test-quality/spec.md` | `synced` | `edge-case-test-quality` | `562e9efaf1a7` |
| 11 | `completion-verification` | `openspec/specs/completion-verification/spec.md` | `synced` | `completion-verification` → **`completion-integrity-judge`**（最近一次同步） | `a0da1af6e002` |
| 12 | `spec-acceleration` | `openspec/specs/spec-acceleration/spec.md` | `synced` | `sdd-spec-acceleration` | （见文件） |
| 13 | `agent-delivery-chain` | `openspec/specs/agent-delivery-chain/spec.md` | `synced` | `sdd-agent-delivery-chain` | `59f3a6fc1b7b` |
| 14 | `implementation-depth` | `openspec/specs/implementation-depth/spec.md` | `synced` | `implementation-depth-adjudication` | `4ed481e43325` |

| 15 | `business-landing-depth` | `openspec/specs/business-landing-depth/spec.md` | `synced` | `constituent-depth-exploration-loop` | `e8044a61b41a` |
| 16 | `tdd-loop-readability` | `openspec/specs/tdd-loop-readability/spec.md` | `synced` | `tdd-readability-hardening` | `c0c4d191ea7b` |
| 17 | `verify-honesty` | `openspec/specs/verify-honesty/spec.md` | `synced` | `verify-honesty-and-scope` → **`verify-summary-not-evaluated`**（分组三态 + R8） | `990be581ce7e` |
| 18 | `capability-completeness` | `openspec/specs/capability-completeness/spec.md` | `synced` | `capability-completeness`（direct landing；R7 presence 增补） | `2edddf11ad14` |
| 19 | `requirement-ambiguity-mapping` | `openspec/specs/requirement-ambiguity-mapping/spec.md` | `synced` | `requirement-ambiguity-mapping` → **`requirement-ambiguity-mapping-sync-fix`**（收口） | `315ed32ff8de` |
| 20 | `implementation-handoff-actions` | `openspec/specs/implementation-handoff-actions/spec.md` | `synced` | `implementation-handoff-actions` | `9215761037ba` |
| 21 | `evidence-based-selection-order` | `openspec/specs/evidence-based-selection-order/spec.md` | `synced` | `evidence-based-selection-order` | `23051f50d177` |
| 22 | `fault-derivation` | `openspec/specs/fault-derivation/spec.md` | `synced` | `topology-fault-derivation` | `276edc8ede54` |
| 23 | `order-export` | `openspec/specs/order-export/spec.md` | `synced` | `order-export-dogfood` | `325509c41355` |
| 24 | `verify-json-summary` | `openspec/specs/verify-json-summary/spec.md` | `synced` | `verify-json-summary` → **`verify-summary-not-evaluated`**（overall/segments + 退出码 0/1/2） | `e584c9f28adc` |
| 25 | `intent-blind-evaluation` | `openspec/specs/intent-blind-evaluation/spec.md` | `synced` | `acceptance-gap-closure` | `d693d3217143` |
| 26 | `java-integration-evidence` | `openspec/specs/java-integration-evidence/spec.md` | `synced` | `acceptance-gap-closure` | `5731473462e4` |

> 同步后指纹更新：`test-effectiveness-and-readability`=`f346373f6ce6`（新增 R7/R8）· `order-export`=`325509c41355`（R9 已并入）。
> 同步后指纹更新：`doc-config-governance`=`f9d761715503` · `gate-quality`=`add7352f7a34` · `criterion-reachability`=`6ebae886caa7` · `human-readable-layer`=`640e6a56ab26`（以本表登记时为准）。  
> `verify-honesty` sha256 前 12 位 = `c705ae4c1171`；`capability-completeness` sha256 前 12 位 = `2edddf11ad14`（R7 presence 增补后复算；direct landing，非 archive）。
> `requirement-ambiguity-mapping` sha256 前 12 位 = `315ed32ff8de`（sync-fix 收口后复算）。
> `implementation-handoff-actions` sha256 前 12 位 = `9215761037ba`。
> `evidence-based-selection-order` sha256 前 12 位 = `23051f50d177`。

## 说明

- **frontmatter 保留原值**：各规约的 `capability` 与 `change` 字段原样保留（`change` 指向其来源 change，供追溯）；仅 `status` 由 `spec'd` 更新为 `synced`（已同步）。
- **`status` 取值约定**：技能族（`openspec-propose` / `openspec-apply-change` / `openspec-archive-change` / `openspec-sync-specs`）只定义了 `proposed` / `designed`（变更清单）、`spec'd`（变更局部规约）与 `archived`（变更清单）三处取值，**未定义**写入主规约目录后的取值；本目录采用 `synced` 作为「已同步到共享规约目录」的标记，**取值待后续 change 或规则层收口**（已作为观察项上报）。
- **只读语义**：change 归档后其目录为**只读**；本目录中的规约以**合并**方式承接（追加 / diff 合并），不是对已归档 spec 的改写。若需修订，须由新的 change 提案承接，不得就地改写已归档语义。
- **内容指纹**：上表 sha256 为该文件**同步落盘时**的内容哈希（全 64 位见 `shasum -a 256 openspec/specs/*/spec.md`），用于后续 change 的 drift / 一致性核对。

## 已知遗留（requirement-ambiguity-mapping · 归档只读，禁止就地改）

> 归属：历史产物形状缺口（非能力本体缺陷）。登记方 = 收口 change `requirement-ambiguity-mapping-sync-fix` 之后补登；**不得**静默省略。

| ID | 问题类别 | 落点（只读） | 缺口事实 | 触发条件（何时必须处理） |
|----|----------|--------------|----------|--------------------------|
| L-A-QC | QC 报告形状不合模板 | `openspec/changes/archive/2026-11-22-requirement-ambiguity-mapping/qc-report.md` | 约 25 行缩写版：缺 Mechanical checks 表、语义对抗三节、对抗→AS、limitations、Routing | 下一次打开该归档做审计/复盘，或提出「历史 QC 回填」类 change 时；**禁止**就地改归档 |
| L-A-EV | 证据缺完整命令行 | 同归档 `evidence/verify-all.txt`、`evidence/ambiguity/scan-out.txt`、`evidence/ambiguity/commands-out.txt` 等 | 多数文件只有输出、无 `COMMAND:` 行；无法单凭证据文件复跑 | 下一次引用该归档证据做复跑验收，或提出「历史证据回填」类 change 时；收口 change 的新证据已带命令，**不**替代本条 |

处理通道：新 change 提案（可复制合规 QC/证据到新目录或写对照说明）；**不是**未定义的「普通修补」。

## 已知遗留（implementation-handoff-actions · 原归档只读）

> 归属：原 D 归档台账/证据/形状缺口（能力本体仍有效）。登记方 = `implementation-handoff-actions-redo`；**不得**静默省略。

| ID | 问题类别 | 落点（只读） | 缺口事实 | 触发条件 |
|----|----------|--------------|----------|----------|
| L-D-EV | 证据 FAIL 却台账 pass | `openspec/changes/archive/2026-11-22-implementation-handoff-actions/evidence/verify-all.txt` | PASS=36 FAIL=1（workpad drift） | 审计该归档或引用其证据时；以 redo 证据为准 |
| L-D-WP | 多套哈希 / fixture 戳 | 同归档 `workpad.md` | fixture:local@local；与证据/progress 哈希互斥 | 同上；禁止就地改 |
| L-D-SHAPE | 产物形状不合模板 | 同归档 proposal/tasks/qc/review | 缺 1.0/1.1、扫读清单、QC/review 必填节 | 同上 |
| L-D-SHA | archive-report sha12 错 | 同归档 `archive-report.md` | 曾写错指纹；正确 = INDEX #20 / `9215761037ba` | 同上 |
| L-D-NEST | 嵌套污染（已迁出） | `openspec/changes/archive/_quarantine-2026-11-22-d-nested-pollution/` | 曾嵌套 A sync-fix 混合目录 | 已隔离；勿迁回 D 归档 |

处理通道：`implementation-handoff-actions-redo`（已交付）；原归档保持只读。



## 已知遗留（evidence-based-selection-order · 原归档只读）

> 归属：原 B 归档台账/证据冻结顺序缺口（能力本体仍有效）。登记方 = `evidence-based-selection-order-redo`；**不得**静默省略。  
> **审计入口**：原归档 `archive-report.md` 仍可能写「以归档前 PASS=38 为准」（与 L-D-SHA 同类：原归档只读不就地改）。**下一轮审计应先读本表 L-B-\***，再读 redo 证据；权威口径 = **以 redo 证据为准**，不以原归档报告自述为准。

| ID | 问题类别 | 落点（只读） | 缺口事实 | 触发条件 |
|----|----------|--------------|----------|----------|
| L-B-EV | 先冻 G3 后写 evidence ⇒ drift | `openspec/changes/archive/2026-11-23-evidence-based-selection-order/evidence/verify-all.txt` vs `workpad.md` G3 | 证据 FAIL=1（G3 台账≠复算）却台账 pass；「归档前 PASS=38」无落盘 | 审计该归档或引用其证据时；以 redo 证据为准；禁止就地改 |
| L-B-ISO | isolation=degraded | 同归档 qc-report / review-report | Phase 2/4 串演自我确认 | 有独立编排时可重跑；禁止就地改 |

处理通道：`evidence-based-selection-order-redo`（本收口）；原归档保持只读。

## 已知遗留（topology-fault-derivation · 归档只读）

> 归属：Change C 归档后的语义层/命名层备注（能力本体仍有效）。登记方 = C 收尾；归档正文只读，**不得**就地改。
> `L-C-TARGET` 的说明：workpad 首行是**规则集 revision**（AGENTS + WORKFLOW + 词汇表），`target=` 行是**目标项目版本**（templates + 配置清单）的聚合，两者 key 集不同，数值不同属预期；workpad 机判不覆盖该语义。

| ID | 问题类别 | 落点（只读） | 缺口事实 | 触发条件 |
|----|----------|--------------|----------|----------|
| L-C-PROP | proposal 小节名与模板字面不一致 | `openspec/changes/archive/2026-11-23-topology-fault-derivation/proposal.md` | 实际为「1.0 模板与样本指针 / 1.1 校验器与规则接线 / 1.2 运行时副本」；模板 1.0/1.1 为「源材料条目清单 / 全量映射表」。`scope` 闭包 PASS，仅逐字命名不一致 | 下一轮统一 proposal 模板命名时；禁止就地改归档 |
| L-C-TARGET | workpad 首行 revision 与 target 行数值不同 | 同归档 `workpad.md` | 首行规则集 revision=`e5bb02328ae8`；target=`34e39afac347` 是目标项目版本聚合，与规则集 revision 不同源 | 下次审计该台账或复用 target 聚合算法时；按上方 key 集说明区分 |
| L-C-S3 | 校验器少量死代码/空操作 | `scripts/verify.py` | `na_hit/na_reason` 未使用；`if high_risk ...: pass` 空操作 | 下次重构 `check_fault_derivation` 时 |
| L-C-N1 | test-results 未列第 4 条变异 | 同归档 `evidence/test-results.md` | 只登记 T-FD-1..4；N/A 并存负样本仅在 `selftest-catch.txt` | 下次改测试矩阵时 |
| L-C-N2 | 「拓扑故障推导」未单独入词汇表 | `docs/glossary.md` | 已有「故障推导表 / 七信号」，但无同名条目 | 下次术语同步时 |
| L-C-A2 | `high_risk` 正则过严 | `scripts/verify.py` | 风险分层表中任意「高」即算高风险 | 下次调整风险解析时 |
| L-C-A3 | architecture-fitness §4 整格 N/A | 同归档 `architecture-fitness.md` | ADR-0001 在 change 目录，未落 `docs/adr`；§4 标 N/A | 下次架构体检或补 `docs/adr` 时 |

处理通道：新的 change 提案（语义层修复或模板统一）；**不得**就地改 C 归档正文。

## 已知遗留（order-export-dogfood · 归档只读）

> 归属：Change E 归档后的非阻断备注（能力本体有效）。登记方 = E 收口；归档正文只读，**不得**就地改。

| ID | 问题类别 | 落点（只读） | 缺口事实 | 触发条件 |
|----|----------|--------------|----------|----------|
| L-E-ISO | 最终 Review isolation=degraded | `openspec/changes/archive/2026-11-24-order-export-dogfood/review-report.md` | 独立审查 attempt 3 流式/网络失败，主 Agent 回归复核并披露 | 有独立编排时重跑第三轴；禁止就地改归档 |
| L-E-COV | coverage 未单列 T-ENC-03 / 400 审计行 | 同归档 `coverage-matrix.md` | 测试已存在并在 test-results 登记；coverage 15 条数据行未单列 T-ENC-03 与 T-AUDIT-05（400 审计） | 下次改测试矩阵时 |
| L-E-VM | `OE-R8-1` 判据未含「成功/拒绝均写审计」 | 同归档 `specs/order-export/spec.md` | VM 判据只写「审计无 PII 正文」 | 下次改 R8 验证项时 |
| L-E-R6 | `OE-R6-1` 混装超时与状态单调 | 同上 | 一个验证项覆盖两语义 | 下次拆分验证项时 |
| L-E-PROP | proposal 源材料小节名为 5/5.1，非模板 1.0/1.1 | 同归档 `proposal.md` | `scope` 闭包 PASS，仅命名不一致 | 下一轮统一 proposal 模板命名时 |

处理通道：新的 change 提案；**不得**就地改 E 归档正文。

## 已知遗留（verify-summary-not-evaluated · 归档只读）

> 归属：校验器分组三态修复归档后的口径纠偏与流程缺口登记。登记方 = 收尾审计；归档正文只读，**不得**就地改。
> **口径纠正优先**：`L-VS-EXIT` 下方给出**现行正确语义**；归档 workpad 与 archive-report 中的旧句一律以本条为准。

| ID | 问题类别 | 落点（只读） | 缺口事实 | 触发条件 |
|----|----------|--------------|----------|----------|
| L-VS-EXIT | 单检查退出码的归档表述与实测相反 | 同归档 `workpad.md`「已知风险」/ `archive-report.md`「已知风险」 | 原文称「单检查因业务组为空而返回 2」；实测 OpenSpec 段单检查（`commands` / `revision` / `copies` / `specs`）检查 PASS ⇒ **退出 0**；仅**业务段**单检查在无对象而 SKIP 时 ⇒ **退出 2**。正确口径 = 规则/执行/引导文档的「单检查只聚合实际产生检查行的那一段」 | 引用该归档退出码结论时；以本条纠正为准，禁止就地改归档 |
| L-VS-G0 | G0 门禁记录缺失 | 同归档 `workpad.md` 门禁表 / `archive-report.md` 门禁表 | 仅有 G2/G3/G4/G5；Phase 0 进度行存在且 clarify/assumptions/open-questions 齐备，但**未写 G0 行**。归档只读，**不补造历史门禁**；不得据本归档宣称 G0 已通过 | 审计该台账或复用其 G0 结论时；后续 change 须在 Phase 0 出口当场写 G0 |
| L-VS-WIRE | 空闲态仅核仓库接线 | 同归档 `design.md` §架构决策 5 | 无活动 change 时 5 个混合检查以 `<name>-wiring` 归 OpenSpec 段，只核仓库级断言；change 级断言不执行 | 需要空闲态验证 change 级形状时（应先创建活动 change） |
| L-VS-CI | 未改 CI 工作流文件（X9） | 同归档 `proposal.md` §6 | 未新增或修改 CI 工作流；调用方须把退出 2 视为未放行 | 接入 CI 时 |
| L-VS-IDX | `verify-json-summary` 此前未登记 INDEX | `openspec/specs/INDEX.md` | 本次补为 capability #24；来源链 `verify-json-summary` → `verify-summary-not-evaluated` | 下次索引审计时核对 #24 |
| L-VS-JSON-SCOPED | JSON 规约未显式写单检查 `overall` 为 scoped | `openspec/specs/verify-json-summary/spec.md` | `all` 的 `overall` 聚合两段；单检查的 `overall` 只聚合实际产生行的那一段；文本与退出码已一致 | 消费方对单检查 JSON 有歧义时（补 R2 说明） |
| L-VS-INV | `ALL_CHECKS ⊆ 两段并集` 未作为独立不变量断言 | 同归档落地实现 | 由当前段集合保证；无独立机械断言 | 下次改段集合或新增检查名时 |
| L-VS-TXT | 单检查文本对未参与段仍打印 NOT EVALUATED 但退出 0 | 同归档落地实现 | 按 scoped 语义预期；调用方若只看文本易误读 | 调用方按文本而非退出码判断时（建议改看退出码） |

处理通道：新的 correction change（如需改归档正文或落地实现）；**不得**就地改本归档正文。



## workflow-final-hardening-and-acceptance（2026-11-30 · 归档）

- 能力：`workflow-final-hardening-and-acceptance`（见 `openspec/specs/workflow-final-hardening-and-acceptance/spec.md`）
- 范围：审计证据五态 / 默认强制能力 / 需求门禁防绕过 / Token+金额双预算 / 复用与查询证据 / 审批绑定 / 强制隔离 / 回归与独立验收。
- 已知空白：A01—A12 原文不在仓库（N/A 不臆造）；FH09/FH10/FH11 缺真实用户/CodeGraph/多宿主环境 ⇒ NOT_EVALUATED；同机同权限审批伪造为已登记剩余风险。
| `delta-parity` | `openspec/changes/delta-parity/` | 2026-12-21 | **7** | 0 |  |  | 自动合并（路线 b） |
