# QC Report: intent-adaptive-intake

**Change**: `intent-adaptive-intake`
**结论**: `pass`
**返工模式**：`—`
（`return` 时必填）
**attempt**: `2`
**审查者角色**: `project-manager-senior`（只审不修）
**isolation**: `new-context`
**被审产物集**: `specs/intent-adaptive-intake/spec.md` + `execution-contract.md` + `design.md` + `acceptance-samples.md` + `acceptance-attack-list.md` + `equivalence-inventory.md` + `human-brief.md` + `constituent-depth.md` + `selection-matrix.md` + `architecture.md` + `test-strategy.md` + `requirement-trace.md` + `requirements-decomposition.md` + `proposal.md`

> **硬隔离**：本轮独立 subagent、`isolation=new-context`；未携带实现者中间推理。
> **填空纪律（N7）**：下方「语义对抗」三节均有 finding 或显式处理。

## 结论

**结论**：`pass`
**返工模式**：`—`
**依据**：
1. 机械核对（Validation Matrix / DoD 含运行时副本条且已勾选同步完成 / R↔V 空差集 / 规约无路径代码 / 双向 G·B / 边界规程 N/A / 可证伪节 / 等价类映射 / 对抗分级关闭 / 人读 brief / 构成深度 / 业务落地）均成立。
2. 范围与 Non-Goals 一致（advisory 默认；不做 B/C；无第三方依赖）。
3. attempt=2：API/UI/integration 面映射、画像必答维度全名对账、证据无 PENDING、revision 副本已授权同步——均已落入被审产物集。

## Mechanical checks（fatal 七项 + 既有）

| 检查 | 结论 |
|------|------|
| Validation Matrix | pass（IA-R1-1…IA-R5-1 fatal 六列齐） |
| Definition of Done | pass（运行时副本条 **已勾选**；marker=`54d77f713788`） |
| R↔V 覆盖 | pass（R1–R5 ↔ IA-R1–R5；差集空） |
| 规约无路径/代码片段 | pass（资产角色名表述） |
| 双向样本 G/B | pass（IA-R* 均成对；既有未改项缺口=0） |
| 边界类 R↔E | pass（规程类整表 N/A + 理由） |
| 可证伪证据 | pass（acceptance-samples「可证伪固定样本」节存在） |
| AS 同轮非空 | pass（与 design 同轮） |
| design §0 无 stale 入 G2 | pass（S1–S5 human-ok） |
| 等价类清单与样本映射 | pass（INV-1…13 → AS） |
| 对抗清单角色分离 + 分级关闭 | pass（ATK-1…10 均有严重度与关闭） |
| 人读摘要形状 | pass（必填节非空） |
| 构成深度表 | pass（非整表 N/A；L1/L2/L5/L6 deep 映射齐） |
| 业务落地主路径 | pass（拆解 BL1–BL5 + design §3′；选型合法 N/A） |
| 术语入表 | advisory（沿用既有机制术语；intake/trace 作检查名在规则文档 advisory 表声明） |

## 语义对抗（默认 advisory；导致不可测或范围漂移 → Blocking）

### 1. 一致性

- finding：proposal 左集合与 REQ / 契约 T00–T05 对齐；attempt=2 契约票 attempt 字段已统一为 2。
- finding：DoD 运行时副本条与 sync-report / revision PASS 一致（已授权同步，非死文档）。

### 2. 遗漏

- finding：ATK-2（同文件 drift）已由分文件 + config 注释关闭。
- finding：evidence 已含真实 verify 输出（无 PENDING）——attempt=1 结构化 issue 已关闭。
- `N/A + 理由`：无业务并发/权限运行时。

### 3. 过度设计

- finding：未新增 fatal gate-id；未引入独立校验脚本或第三方库 —— 不过度。
- finding：selection-matrix N/A 合法（唯一实现路径）。

### 对抗 → AS 落点（N10 / T6）

| 对抗项 | 影响 | 建议 | 落到 AS-id 或「新建 AS」 |
|--------|------|------|-------------------------|
| ATK-1 有模板无检查 | high | T02 必交付 | `IA-R1-1` |
| ATK-2 同文件 drift | high | 分文件 | `IA-R2-1` |
| ATK-3 默认 fatal | high | advisory | `IA-R3-1` |
| ATK-4 命令表漏 | high | T03 | `IA-R3-1` |
| ATK-5 孤儿 AS | medium | check_trace | `IA-R2-1` |
| ATK-6 字段解析 | medium | A-T00 | `IA-R4-1` |
| ATK-7 假 N/A 深度 | medium | 逐层表 | constituent-depth |
| ATK-8 伪同步副本 | high | 已真实同步 | DoD 勾选 |
| ATK-9 跳过 selftest | medium | T04 | `IA-R5-1` |
| ATK-10 范围膨胀 | high | Non-Goals | proposal |

## Structured issues（可选 JSON 围栏，N9）

```json
[]
```

## Blocking (fatal)

（无）

## Non-blocking (advisory)

- 🟡 `copies` SKIP（配置清单仅 1 路径）— 合法遗留。
- 🟡 metrics 耗时合计恒 0 — 既有遗留，不挡门禁。
- 💭 样本密度 / 文笔：adequacy OK。

## limitations

- 本结论覆盖不到：实现正确性的独立正确性角色（已知空白）；安全专项/渗透；性能退化判定。
- `pass` **只**表示本门禁覆盖范围内五门机械/形状成立，**不得**读成「代码没问题」。

## 复核记录（回归验证）

- 上轮：`attempt=1` 因假绿（PENDING / PLACEHOLDER / API 空网 / revision FAIL）整表撤销。
- 本轮 `attempt=2`：核对 API 映射、必答维度全名、证据实跑、DoD 副本勾选、OQ-REV 关闭；Blocking 空。

## Routing

- `pass` → 主 Agent 写 G2 baseline-hash + `verified=true`（裁判不写台账门禁行）
- `return` → 不适用
