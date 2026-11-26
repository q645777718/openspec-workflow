# QC Report: tool-evidence-hygiene

**Change**: `tool-evidence-hygiene`
**结论**: `pass`
**返工模式**: `—`
**attempt**: `1`
**审查者角色**: `project-manager-senior`（只审不修）
**isolation**: `degraded`（同一主会话产出；历史产物仅作对照输入，关键结论以实际命令输出为准）
**被审产物集**: `proposal.md` / `clarify.md` / `assumptions.md` / `open-questions.md` / `risk-profile.md` / `requirements-decomposition.md` / `requirement-trace.md` / `design.md` / `architecture.md` / `selection-matrix.md` / `specs/tool-evidence-hygiene/spec.md` / `acceptance-samples.md` / `equivalence-inventory.md` / `acceptance-attack-list.md` / `test-strategy.md` / `constituent-depth.md` / `human-brief.md` / `tasks.md` / `execution-contract.md`；规则层：`AGENTS.md` / `WORKFLOW.md` / `docs/glossary.md` / `openspec/ext/rule-packs.json` / `docs/ext/rule-packs.md` / `CURSOR.md` / `runtime-skills/sdd/SKILL.md` / `runtime-skills/workflow-conductor/SKILL.md`

> 硬隔离：本轮在**同一会话**内产出，属 `degraded`；不得据本报告宣称独立验证。所有机械结论以本轮实际命令输出为准。
> 填空纪律：下方「语义对抗」三节均已填写 finding 或显式 N/A + 理由。

## 结论

**结论**：`pass`
**返工模式**：`—`
**依据**：三处权威落点已落盘且职责切分清晰；core 规则包含三锚点；`rules_pack.py verify` PASS；两份派生副本 revision 与复算值（`eda8abd798d8`）一致且 sha256 相同；未新增 gate-id、未改分级；规约集无文件路径与代码片段；双向样本与边界类处置已给。剩余问题均为 advisory（无代码级语义风险），不阻断 G2。

## 命令与退出码（本轮实跑）

| 命令 | rc | 关键输出 |
|------|----|----------|
| `python3 scripts/rules_pack.py verify` | 0 | `PASS: rules-packs`；三锚点解析；无重复定义节；各 phase 包 < 全量 57147 tokens |
| `python3 scripts/verify.py revision` | 0 | 复算 `eda8abd798d8`；两份副本标记一致 |
| `python3 scripts/verify.py copies` | 0 | 两份副本 sha256 均 `9022097164411fd9…` |
| `python3 scripts/verify.py pinned-skills` | 0 | 4 个固定斜杠 + 3 处挂载 OK |
| `python3 scripts/risk_profile.py check --change-dir openspec/changes/tool-evidence-hygiene` | 0（产物齐备后） | 计算档位 = light，与声明一致 |
| `python3 scripts/verify.py all --change tool-evidence-hygiene` | 0 | 见台账「命令+输出」节 |

## Mechanical checks（fatal 七项 + 既有）

| 检查 | 结论 | 证据 |
|------|------|------|
| Validation Matrix | pass | 6 列、7 行；R1–R4 均有验证项；`verify.py specs` PASS |
| Definition of Done | pass | 含「运行时副本已同步，且其派生标记的 `revision` 已更新」条；含 fatal/advisory/边界/可证伪条 |
| R↔V 覆盖 | pass | R1–R4 与 V*-R*-* 双向差集为空 |
| 规约无路径/代码片段 | pass | 规约以资产角色名（规则文档/执行文档/词汇表）表述，无路径与代码片段 |
| 双向样本 G/B | pass | 7 个验证项均有 G-/B- 成对样本；无既有未登记缺口 |
| 边界类 R↔E | pass | 10 类边界均有 AS 或 N/A + 理由 |
| 可证伪证据 | pass | `evidence/test-results.md` 给出删除锚点/篡改标记的变红构造；AS-TEH-3/4 绑定 |
| AS 同轮非空 | pass | `acceptance-samples.md` 与 `design.md` 同轮非空 |
| design §0 无 stale | pass | §0 S1–S5 均 `human-ok` |
| 术语入表 | advisory | `docs/glossary.md` 收「工具取证卫生」及子术语，均含 `_Avoid_` |
| 意图↔REQ↔设计/任务/AS 追溯 | pass | `verify.py trace` 无 ADVISORY；INT-1 → REQ-1 → T01–T04 → AS-TEH-1..6 |

## 追踪链（意图 → 需求 → 设计/选型 → 任务 → 测试）

| 链路 | 结论 | 证据 / 缺口 |
|------|------|-------------|
| INT → REQ 映射完整 | pass | `clarify.md §0″` INT-1 → REQ-1；`requirement-trace.md §0` |
| REQ → design / ADR / selection | pass | `design.md` §3 候选 B、§4 S1–S2；selection N/A（沿用现状） |
| REQ → task → AS / 测试 | pass | T01–T04；AS-TEH-1..6；`evidence/test-results.md` |
| 缺失 / 冲突处置 | — | 无 |

## 语义对抗（默认 advisory；导致不可测或范围漂移 → Blocking）

### 1. 一致性

- **finding（advisory）**：`risk-profile.md` 声明 `light` 并逐信号为否；但本变更通过 `flow_gate` 影响 Agent 行为，严格说属“规则生效面”而非零影响。已在 §6 升级触发条件写明：若改 `verify.py`/`flow_gate.py` 行为则升 `standard`。
- **N/A（已核对）**：术语与词汇表一致；三落点无相互复制的决策/操作正文。

### 2. 遗漏

- **finding（advisory）**：`acceptance-samples.md` 的 AS-TEH-6（Aborted 纪律）只能靠文本审查，无机械断言；已标 `N/A` + 理由并交由 Phase 4 文档核对，不冒充可执行证据。
- **N/A（已核对）**：并发/清洁上下文/量级阶梯均无触发路径，已在 `spec.md` 边界类表与 `test-strategy.md` 显式 N/A。

### 3. 过度设计

- `N/A + 理由`：未发现超出 proposal / 非目标的抽象；未新增 gate-id、未引入运行时依赖，符合“最小扩展”。

### 对抗 → AS 落点

| 对抗项 | 影响 | 建议 | 落到 AS-id 或「新建 AS」 |
|--------|------|------|-------------------------|
| `light` 档位对行为影响面偏窄 | 风险档位可能低估 | 保留 §6 升级触发；本次不升级 | 现有 risk-profile §6 |
| AS-TEH-6 无机械断言 | 纪律不可机判 | Phase 4 文本核对；不改 AS | AS-TEH-6 |

## Blocking (fatal)

无。

## Non-blocking (advisory)

- `isolation=degraded`：本报告与实现同会话，独立性降级。
- AS-TEH-6 无机械断言（已显式 N/A + 理由）。
- `risk-profile.md` 的 `light` 判定依赖“不改校验器行为”的前提；已写升级触发。

## limitations

- 未在独立 subagent 中重做 Phase 0 访谈；本报告只核对产物形状与可复跑证据，不重新推导用户意图。
- 未验证真实 Cursor 会话中 Agent 是否会遵守该纪律（规则注入可证，行为不可证）。
- 本结论只覆盖 G2 与本报告列出的被审产物集，不覆盖 G3/G4/G5，也不覆盖正确性缺陷、安全专项测试与性能退化。

## Routing

- `pass` → 主 Agent 写入 G2 `baseline-hash` + `verified=true`（裁判不写台账）。
