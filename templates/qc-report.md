# QC Report: <change-name>

**Change**: `<change-name>`
**结论**: `pass` / `return-to-phase-1` / `return-to-phase-0`
**返工模式**：`微调回流` / `推倒重来` / `—`
（`return` 时必填）
**attempt**: `<整数>`
**审查者角色**: `project-manager-senior`（只审不修）
**isolation**: `new-context` / `degraded`（无法新 context 时必填理由：…）
**review_mode**: `fresh-session` / `delegated-no-memory-subagent` / `degraded`
**delegation_decision**: `dec-...`（`delegated-no-memory-subagent` 时必填）
**context_inheritance**: `none`（`delegated-no-memory-subagent` 时必填）
**shared_inputs**: `<文件>:<sha256>`, ...（`delegated-no-memory-subagent` 时必填）
**identity_verified**: `true` / `false`
**被审产物集**: `specs/**` + `execution-contract.md` + `design.md` + `acceptance-samples.md`（对照 proposal / CONTEXT / ADR）

> **硬隔离**：默认新 Session / 新 subagent 且禁带实现者中间推理。`degraded` 时本报告结论效力降级，须在 limitations 声明。
> **填空纪律（N7）**：下方「语义对抗」三节每节至少 1 条 finding **或** 显式 `N/A + 理由`；未填满不得判 `pass`。

## 结论

**结论**：…
**返工模式**：…
**依据**：…

## Mechanical checks（fatal 七项 + 既有）

| 检查 | 结论 |
|------|------|
| Validation Matrix | pass / fail |
| Definition of Done | pass / fail |
| R↔V 覆盖 | pass / fail |
| 规约无路径/代码片段 | pass / fail |
| 双向样本 G/B | pass / fail |
| 边界类 R↔E | pass / fail |
| 可证伪证据 | pass / advisory→Phase3 |
| AS 同轮非空 | pass / fail |
| design §0 无 stale 入 G2 | pass / fail |
| 术语入表 | advisory |
| 意图↔REQ↔设计/任务/AS 追溯 | pass / advisory（缺口须列明） |

## 追踪链（意图 → 需求 → 设计/选型 → 任务 → 测试）

> 机械核 = `python3 scripts/verify.py trace`（advisory；`--strict` 升 FAIL）。语义冲突仍由本裁判判断并给依据。

| 链路 | 结论 | 证据 / 缺口 |
|------|------|-------------|
| INT → REQ 映射完整 | pass / fail / advisory | `verify.py trace` 输出 / 缺口 |
| REQ → design / ADR / selection | pass / fail / advisory | … |
| REQ → task → AS / 测试 | pass / fail / advisory | … |
| 缺失 / 冲突处置 | … | 落到哪份产物 / 哪条返工 |

## 语义对抗（默认 advisory；导致不可测或范围漂移 → Blocking）

### 1. 一致性

> API/契约字段 vs 数据模型 vs 错误路径；术语 vs CONTEXT；与 ADR 冲突。

- finding 或 `N/A + 理由`：…

### 2. 遗漏

> 并发与幂等、清洁上下文、耦合链路、量级阶梯、失败回滚、生命周期恢复、权限/脱敏；对照适用边界类（权威见 `test-quality` R1）。

- finding 或 `N/A + 理由`：…

### 3. 过度设计

> MVP / Explicit Non-Goals 外的抽象；无 QAS 驱动的额外层。

- finding 或 `N/A + 理由`：…

### 对抗 → AS 落点（N10 / T6）

| 对抗项 | 影响 | 建议 | 落到 AS-id 或「新建 AS」 |
|--------|------|------|-------------------------|
| … | … | … | `<PREFIX>-R…` / 新建 |

> suggestion 涉及可测行为时必须填「落到 AS」；禁止对抗报告与 AS 脱节。

## Structured issues（可选 JSON 围栏，N9）

```json
[
  {"issue": "...", "impact": "...", "suggestion": "...", "as_ref": "..."}
]
```

## Blocking (fatal)

1. **问题**：…
   **依据**：…
   **需要的修订**：…

## Non-blocking (advisory)

- …

## limitations

- 本结论覆盖不到：…
- 未解决的未知：…

## 复核记录（回归验证）

- 上轮：…
- 本轮：…

## Routing

- `pass` → 主 Agent 写 G2 baseline-hash + `verified=true`（裁判不写台账）
- `return` → 退回声明阶段；模式必填
