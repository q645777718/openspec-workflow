# 共享规约索引（openspec/specs/INDEX.md）

> 本目录是**共享规约目录** —— Phase 5 的同步目标，与 Phase 1 的**变更局部规约目录**（`openspec/changes/{name}/specs/`）是**两个不同的落点**（配置清单分开声明）。
> 本文件是该目录的**索引**：只登记「有哪些 capability、从哪个 change 同步而来、同步时点与内容指纹」，**不承载任何 change 的运行状态**。
> **状态权威落点 = 各 change 的 workpad（台账）**；本文件与 workpad 冲突时，一律以 workpad 为准。

## 同步记录

| change | 归档路径 | 同步时间 | 新增 | 更新 | 标注（deprecated） | 冲突 | 结果 |
|--------|----------|----------|------|------|--------------------|------|------|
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

本次（`implementation-depth-adjudication`）为**第 12 次同步**：新增 1 个 capability（`implementation-depth`），更新 1 个（`gate-quality` 构成深度 fatal 接线）。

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
| 17 | `verify-honesty` | `openspec/specs/verify-honesty/spec.md` | `synced` | `verify-honesty-and-scope` | `c705ae4c1171` |
| 18 | `capability-completeness` | `openspec/specs/capability-completeness/spec.md` | `synced` | `capability-completeness`（direct landing；R7 presence 增补） | `2edddf11ad14` |

> 同步后指纹更新：`doc-config-governance`=`f9d761715503` · `gate-quality`=`add7352f7a34` · `criterion-reachability`=`6ebae886caa7` · `human-readable-layer`=`640e6a56ab26`（以本表登记时为准）。  
> `verify-honesty` sha256 前 12 位 = `c705ae4c1171`；`capability-completeness` sha256 前 12 位 = `2edddf11ad14`（R7 presence 增补后复算；direct landing，非 archive）。

## 说明

- **frontmatter 保留原值**：各规约的 `capability` 与 `change` 字段原样保留（`change` 指向其来源 change，供追溯）；仅 `status` 由 `spec'd` 更新为 `synced`（已同步）。
- **`status` 取值约定**：技能族（`openspec-propose` / `openspec-apply-change` / `openspec-archive-change` / `openspec-sync-specs`）只定义了 `proposed` / `designed`（变更清单）、`spec'd`（变更局部规约）与 `archived`（变更清单）三处取值，**未定义**写入主规约目录后的取值；本目录采用 `synced` 作为「已同步到共享规约目录」的标记，**取值待后续 change 或规则层收口**（已作为观察项上报）。
- **只读语义**：change 归档后其目录为**只读**；本目录中的规约以**合并**方式承接（追加 / diff 合并），不是对已归档 spec 的改写。若需修订，须由新的 change 提案承接，不得就地改写已归档语义。
- **内容指纹**：上表 sha256 为该文件**同步落盘时**的内容哈希（全 64 位见 `shasum -a 256 openspec/specs/*/spec.md`），用于后续 change 的 drift / 一致性核对。
