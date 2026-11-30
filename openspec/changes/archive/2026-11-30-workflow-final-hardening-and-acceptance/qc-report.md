# QC Report: workflow-final-hardening-and-acceptance

**Change**: `workflow-final-hardening-and-acceptance`
**结论**: `pass`
**返工模式**: `—`
**attempt**: `6`
**审查者角色**: `project-manager-senior`（只审不修）
**isolation**: `new-context`
**被审产物集**: 本轮 G2 增量 = `architecture-fitness.md`（唯一变更文件，QAS-1/QAS-2 命令修正）；其余 G2 产物沿用 attempt 4（`specs/**` + `acceptance-samples.md` + `requirement-trace.md` / `evidence/requirement-trace.md` + `design.md` + `selection-matrix.md` + `constituent-depth.md` + `requirements-decomposition.md` + `human-brief.md` + `test-strategy.md` + `workpad.md`）。补充对照：`AGENTS.md` G2 清单、`docs/testing/missed-test-probes.md`。

> **硬隔离**：本报告在独立新 context 中产出，未带入 Phase 4 实现者中间推理；关键结论以本轮实跑命令与文件原文为准。`isolation=new-context`。
> **填空纪律（N7）**：下方「语义对抗」三节均已填写 finding 或显式 `N/A + 理由`。

## 结论

**结论**：`pass`
**返工模式**：`—`（本轮为通过，无需返工）
**依据**：本轮只复核 `architecture-fitness.md` 的 QAS-1/QAS-2 命令修正与 G2 结论。**通过**：QAS-1 `python3 -m unittest tests.test_final_hardening.AuditEvidenceTests` → `Ran 3 tests … OK`；QAS-2 `python3 -m unittest tests.test_final_hardening.CostGovernanceTests.test_concurrent_reserve_cannot_exceed_budget` → `Ran 1 test … OK`；两条命令与真实测试类/用例一致。C1–C5、QAS-3、S1–S4 命令未变，上轮已实跑通过（CapabilityPolicyTests 8、CostGovernanceTests 6、ReuseVerificationTests 10、ContextIsolationTests 3、AuditEvidenceTests 3、`tests.test_unified_decision` 41、`verify.py commands` PASS、`verify.py guard --strict` PASS、`decision_ctl selfcheck` rc=0）。G2 的 18 项 fatal（①—⑱）内容未变，维持 attempt 4 的 pass。`verify.py architecture-fitness` 仍报 5 条既有 ADVISORY（S1–S4 输出摘要缺实际输出标记/证据路径；ADR-0004 缺 Revisit Triggers），属 advisory，不阻断本轮 pass，建议后续顺手补齐。

## Mechanical checks（fatal ①—⑱ + 既有）

> 本轮只复核 `architecture-fitness.md`；18 项 fatal 相关产物与 attempt 4 相同，沿用 pass。下表保留以便复核。

| # | 检查项 | 结论 | 证据 |
|---|--------|------|------|
| ① | Validation Matrix 固定六列 + 每 R ≥1 V | **pass** | 未变（attempt 4）。 |
| ② | Definition of Done 固定条目 + 运行时副本条 | **pass** | 未变。 |
| ③ | R↔V 覆盖差集为空 | **pass** | 未变（`verify.py specs` PASS）。 |
| ④ | 规约无路径/代码片段 | **pass** | 未变。 |
| ⑤ | 双向样本 G-/B- 覆盖全部验证项 | **pass** | 未变（32 组）。 |
| ⑥ | 边界类为 test-quality R1 权威 10 类且差集为空 | **pass** | 未变：5 seam × 10 类，同域 AS 或 N/A+理由，跨 seam 错借已消除（attempt 4 通过）。 |
| ⑦ | 可证伪证据存在 | **pass（附 advisory）** | 未变；AS-FH02-1 修复前输出仍未落 `defect-reproduction.json`（advisory）。 |
| ⑧ | 等价类清单与样本映射完备 | **pass（附 advisory）** | 未变。 |
| ⑨ | 攻击清单存在且作者≠对抗者 | **pass** | 未变。 |
| ⑩ | 对抗项均已分级且关闭合法 | **pass** | 未变。 |
| ⑪ | 漏测探针活库勾选纪律 | **pass（附 advisory）** | 未变。 |
| ⑫ | 人读摘要五节非空 | **pass** | 未变。 |
| ⑬ | 构成深度表存在或合法整表 N/A | **pass** | 未变。 |
| ⑭ | 构成深度种子层与取值纪律 | **pass** | 未变。 |
| ⑮ | 构成深度 deep 映射完备 | **pass** | 未变。 |
| ⑯ | 业务落地映射表存在或合法主路径 N/A | **pass** | 未变。 |
| ⑰ | 业务结果↔机制↔验收映射完备 | **pass（附 advisory）** | 未变。 |
| ⑱ | 选型候选 ≥2 或合法 N/A | **pass** | 未变。 |
| 既有 | 意图↔REQ↔设计/任务/AS 追溯 | **pass** | 未变（`verify.py trace` 无 ADVISORY）。 |
| **本轮增量** | `architecture-fitness.md` QAS-1/QAS-2 命令可执行性 | **pass** | QAS-1 `AuditEvidenceTests` → 3 tests OK；QAS-2 `CostGovernanceTests.test_concurrent_reserve_cannot_exceed_budget` → 1 test OK。 |

### 本轮实跑（architecture-fitness 命令）

| 命令 | 结果 |
|------|------|
| QAS-1 `python3 -m unittest tests.test_final_hardening.AuditEvidenceTests` | `Ran 3 tests … OK` |
| QAS-2 `python3 -m unittest tests.test_final_hardening.CostGovernanceTests.test_concurrent_reserve_cannot_exceed_budget` | `Ran 1 test … OK` |
| C1–C5（CapabilityPolicyTests / CostGovernanceTests / ReuseVerificationTests / ContextIsolationTests / AuditEvidenceTests） | 上轮实跑：8/6/10/3/3 tests OK |
| QAS-3 `tests.test_unified_decision` | 上轮实跑：41 tests OK |
| S1 `verify.py commands` | PASS |
| S2 `verify.py guard --strict` | PASS |
| S3 `decision_ctl selfcheck` | rc=0，`store_verified=true, problems=[]` |
| S4 `CostGovernanceTests` | 上轮实跑：6 tests OK |
| `verify.py architecture-fitness --change …` | PASS，5 条 ADVISORY（S1–S4 输出摘要、ADR-0004） |
| `verify.py reports --change …` | PASS（1 份报告） |

## 追踪链（意图 → 需求 → 设计/选型 → 任务 → 测试）

| 链路 | 结论 | 证据 / 缺口 |
|------|------|-------------|
| INT → REQ 映射完整 | pass | 未变（root trace G2 16 行）。 |
| REQ → design / ADR / selection | pass | 未变（可解析节号）。 |
| REQ → task → AS / 测试 | pass | 未变（REQ-FH13→AS-FH13-1 等）。 |
| 缺失 / 冲突处置 | — | 本轮仅 `architecture-fitness.md` 命令引用；不涉及需求/追溯。 |

## 语义对抗（默认 advisory；导致不可测或范围漂移 → Blocking）

### 1. 一致性

- **N/A（已核对）**：QAS-1/QAS-2 命令已与 `tests/test_final_hardening.py` 的真实类/用例一致（`AuditEvidenceTests`、`CostGovernanceTests.test_concurrent_reserve_cannot_exceed_budget`），本轮未发现新的命令/类名不一致；C1–C5、QAS-3、S1–S4 与真实入口一致。
- **finding（advisory）**：`verify.py architecture-fitness` 的 5 条 ADVISORY（S1–S4 输出摘要缺 `PASS=`/`FAIL=`/`evidence/` 等标记、ADR-0004 缺 Revisit Triggers）仍在；建议后续补齐，使该文件在 `--strict` 下也绿。

### 2. 遗漏

- **finding（advisory）**：`QAS-2` 已指向新增的 `test_concurrent_reserve_cannot_exceed_budget`，但 `evidence/cost-governance-results.json` 仍只记录旧的 CostGovernanceTests 汇总；建议在该证据文件补记 `Ran 1 test … OK` 的实际输出，保持「命令 + 实际输出」闭环。
- **N/A（已核对）**：源修复（capability fail-closed、context 冻结、`#` 注释剥离、并发测试）不在 G2 被审产物集内，属 Phase 4 范围；本报告不据其判 G2，但确认相关测试类均可执行。

### 3. 过度设计

- **N/A（已核对）**：本轮仅命令引用修正，无新增抽象/层/服务；`selection-matrix.md` 的候选 C 仍淘汰；`README.md` 仅为引导文档更新。

### 对抗 → AS 落点（N10 / T6）

| 对抗项 | 影响 | 建议 | 落到 AS-id 或「新建 AS」 |
|--------|------|------|-------------------------|
| S1–S4 输出摘要缺证据标记 / ADR-0004 缺 Revisit Triggers | 5 条 ADVISORY | 补 `PASS=`/`evidence/` 标记与 Revisit Triggers | `architecture-fitness.md` |
| QAS-2 证据文件未含单测实际输出 | 证据闭环不完整（advisory） | 在 `evidence/cost-governance-results.json` 补 `Ran 1 test … OK` | `evidence/cost-governance-results.json` |
| AS-FH02-1 修复前输出缺失（attempt 4 遗留） | 空证据缺陷可证伪性不可核（advisory） | 补 BUG-02 真实输出或改指针 | `AS-FH02-1` |

## Structured issues（可选 JSON 围栏，N9）

```json
[
  {"issue": "architecture-fitness 仍有 5 条 ADVISORY（S1–S4 输出摘要、ADR-0004 Revisit Triggers）", "impact": "advisory，不阻断 18 项 fatal", "suggestion": "补证据标记与 Revisit Triggers", "as_ref": "architecture-fitness.md#3/#4"},
  {"issue": "QAS-2 证据文件未记录新增并发用例的实际输出", "impact": "证据闭环不完整（advisory）", "suggestion": "在 cost-governance-results.json 补 Ran 1 test OK", "as_ref": "evidence/cost-governance-results.json"},
  {"issue": "AS-FH02-1 修复前输出仍未落 defect-reproduction.json", "impact": "空证据 P0 缺陷可证伪证据指针不实（advisory）", "suggestion": "补 BUG-02 真实输出或改指针", "as_ref": "AS-FH02-1"}
]
```

## Blocking (fatal)

- 无。QAS-1/QAS-2 命令本轮实测通过（3 tests OK / 1 test OK）；18 项 fatal ①—⑱ 维持 attempt 4 的 pass；`verify.py architecture-fitness` 的 5 条 ADVISORY 属 advisory，不单独据此判不通过。

## Non-blocking (advisory)

- **5 条 architecture-fitness ADVISORY**：S1–S4 输出摘要缺实际输出标记/证据路径；ADR-0004 缺 Revisit Triggers（建议后续补齐）。
- **QAS-2 证据文件**：`evidence/cost-governance-results.json` 未记录新增并发用例的实际输出；建议补 `Ran 1 test … OK`。
- **attempt 4 延续的 advisory**（未变，不阻断）：S1/S3 并发样本语义偏弱；`acceptance-samples.md` REQ↔AS 汇总表未列新增 AS；AS-FH02-1 修复前输出未落 `defect-reproduction.json`；`P-SCALE-LADDER` 措辞；EC-4/EC-7 映射精度；BL3 缺 FH06；门禁时序（workpad Phase 3 进度在 G2 pass 前）。
- **环境缺失项**：`FH09/FH10/FH11` 与 `A01—A12` 原文缺失仍标 `NOT_EVALUATED`，不得计为 PASS。

## limitations

- 本结论只覆盖 G2 与本轮增量文件 `architecture-fitness.md`，不覆盖 G3/G4/G5；不覆盖正确性缺陷、安全专项测试/渗透测试与性能退化的判定。
- 18 项 fatal 的结论沿用 attempt 4（相关产物未变）；本轮实际复跑的是 `architecture-fitness.md` 的 QAS-1/QAS-2 命令与 `verify.py` 相关子命令。
- 未重跑 452 项全量测试；未核验真实 Java 存量项目、远端宿主、独立会话能力。

## 复核记录（回归验证）

- 上轮（attempt 5）：`return-to-phase-1`，模式 `微调回流`；QAS-1/QAS-2 命令指向不存在的 `AuditEvidenceTests_incomplete`/`CostGovernanceTests_concurrent`，实跑 `FAILED (errors=1)`。
- 本轮（attempt 6）：QAS-1 改为 `tests.test_final_hardening.AuditEvidenceTests`（`Ran 3 tests … OK`），QAS-2 改为 `tests.test_final_hardening.CostGovernanceTests.test_concurrent_reserve_cannot_exceed_budget`（`Ran 1 test … OK`）；C1–C5、QAS-3、S1–S4 未变且上轮已通过；18 项 fatal 维持 attempt 4 的 pass。结论 `pass`，返工模式 `—`。5 条 architecture-fitness ADVISORY 与 attempt 4 遗留 advisory 仍建议后续顺手清理，不阻断 G2。

## Routing

- `pass` → 主 Agent 写 G2 `baseline-hash` + `verified=true`（裁判不写台账）；随后进入 Phase 3/4 续跑（本 change 的 Phase 3 证据已在，G2 pass 后按流程推进 G3/G4/G5）。
- 主 Agent 在写 G2 pass 时一并 reconcile workpad 的 Phase 3 进度与 G2 时序。
- advisory 清单不阻断 G2，建议在 G3/G4 前顺手处理（尤其 5 条 architecture-fitness ADVISORY、QAS-2 证据实际输出、AS-FH02-1 修复前证据指针）。
