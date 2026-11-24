# QC Report: evidence-based-selection-order-redo

**Change**: `evidence-based-selection-order-redo`
**结论**: `pass`
**返工模式**：`—`
**attempt**: 1
**审查者角色**: `project-manager-senior`（只审不修）
**isolation**: `degraded`（无法新 context 时必填理由：环境缺独立编排，主会话代行）
**被审产物集**: `specs/**` + `execution-contract.md` + `design.md` + `acceptance-samples.md` + `equivalence-inventory.md` + `acceptance-attack-list.md` + `human-brief.md` + `constituent-depth.md` + `selection-matrix.md` + `architecture.md` + `test-strategy.md` + `requirement-trace.md` + `architecture-fitness.md`

> **硬隔离**：`degraded` — 本报告结论效力降级，见 limitations。

## 结论

**结论**：`pass`
**返工模式**：`—`
**依据**：R1–R5 映射齐；形状节齐备；Non-Goals 明确不重做本体；未扩大范围。

## Mechanical checks（fatal 七项 + 既有）

| 检查 | 结论 |
|------|------|
| Validation Matrix | pass |
| Definition of Done | pass（含运行时副本条） |
| R↔V 覆盖 | pass |
| 规约无路径/代码片段 | pass |
| 双向样本 G/B | pass |
| 边界类 R↔E | pass |
| 可证伪证据 | pass（selftest 回归） |
| AS 同轮非空 | pass |
| design §0 无 stale 入 G2 | pass |
| 人读摘要 | pass |
| 构成深度 | pass（整表 N/A） |
| 业务落地 | pass |
| 术语入表 | advisory — 沿用既有三术语 |

## 语义对抗（默认 advisory；导致不可测或范围漂移 → Blocking）

### 1. 一致性

- finding：原 B 把 G3 drift 写成「遗留」与仓规 drift 作废规则冲突 → 本 redo 改定性为门禁不成立并重冻。

### 2. 遗漏

- finding：INDEX 缺 L-B-* 会使下游审计盲区 → R3/T03 强制入索引。

### 3. 过度设计

- N/A + 理由：本 change 仅收口台账/证据/索引，无新增抽象层或第二套选型文档。

### 对抗 → AS 落点（N10 / T6）

| 对抗项 | 影响 | 建议 | 落到 AS-id 或「新建 AS」 |
|--------|------|------|-------------------------|
| drift 伪遗留 | 假绿放行 | redo+重冻 | EBR-R1-1 / EBR-R2-2 |
| 索引缺 L-B | 审计丢项 | INDEX 补表 | EBR-R3-1 |

## Structured issues（可选 JSON 围栏，N9）

```json
[
  {"issue": "G3 先冻后写 evidence", "impact": "门禁链作废", "suggestion": "先写 evidence 再写 baseline-hash", "as_ref": "EBR-R1-1"},
  {"issue": "L-B-EV 未入 INDEX", "impact": "遗留静默", "suggestion": "INDEX+progress 双登记", "as_ref": "EBR-R3-1"}
]
```

## Blocking (fatal)

（无）本轮无 Blocking；原 B 阻断已由本 change 范围承接。

## Non-blocking (advisory)

- isolation=degraded：verified 自我确认，须披露。
- non-strict 下 advisory 行（trace/architecture-fitness/test-evidence/quality-metrics）须在证据中可见，不单独挡 pass。

## limitations

- 本结论覆盖不到：选型语义真实性（仍属 Phase 4/语义审查）。
- 未解决的未知：无。
- isolation=degraded。

## 复核记录（回归验证）

- 上轮：Change B 归档 return（证据 FAIL + L-B-EV 定性错误）。
- 本轮：形状齐备；范围仅收口；待 Phase 3 采证后 workpad PASS 作为回归证据。

## Routing

- `pass` → 主 Agent 写 G2 baseline-hash + `verified=true`（裁判不写台账）
