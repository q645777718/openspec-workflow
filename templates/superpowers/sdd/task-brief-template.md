# Task Brief: <task-name>

> **简报是派发产物**（主 Agent → 专家），**不是状态载体**：专家**不得**用简报替代台账记录 —— 进度条目与 `Confusions` 一律写回 workpad（形状见台账模板 `.superpowers/sdd/progress.md`）。
> 本简报必须携带下列字段；缺 `attempt` 字段的派发视为不合规（无法确定"续做"还是"重新 kickoff"语义）。

- **ticket**: <T01>
- **attempt**: <整数> —— `1` = 首次 kickoff；`> 1` 且返工模式为 `微调回流` ⇒ **续做**（prompt 必须显式写"从当前状态续做，不要重做已完成的调查"）；`推倒重来` 后归 `1` = 重新 kickoff
- **返工模式**（`return` 类结论必填）：<`微调回流` / `推倒重来` / `—`>
- **上游基准哈希**（派发前 reconcile 比对值）：<12 位小写十六进制 / `—`>

## Objective

<clear statement of what this task achieves>

## Scope

<files, services, modules involved>

## Context manifest（本 ticket 的解析结果）

> 来源：`templates/context-manifest.yaml` 对应阶段条目；主 Agent 派发前解析并填入。

- **必读**：<路径/产物清单>
- **禁读**：<路径/产物清单>
- **可写**：<路径/产物清单>
- **上游产物**：<Phase / ticket>
- **上下文预算**：<分钟 / token 估算>

## Steps

1. <step 1>
2. <step 2>
3. <step 3>

## Verification

- <how to verify success>
- <test commands>

## Constraints

- <global constraints from change design>

## Blocked（三段式 brief，仅在确实阻塞时填写）

> `blocked` 是一等状态，与 `pass` / `return` **并列且互斥**：它不是失败重试、不是返工、不是降级放行。
> **若能在显式记录假设的前提下继续推进，则禁止声明 `blocked`**（`blocked` 只用于"不解决就无法判定验收"的情形）。
> 三段缺一不可，否则 brief 不成立。进入 `blocked` 后流水线**停在当前阶段**等待人类输入，不自动重试、不自动延长超时；`blocked` 不计入 phase timeout。

1. **缺什么**（具体到密钥名 / 权限 / 决策项）：
2. **为什么它阻塞验收**（指出哪条 exit criteria 因此无法判定）：
3. **需要人做什么具体动作**：
