# 需求拆解: cursor-sdd-e2e-dogfood

**Change**: `cursor-sdd-e2e-dogfood`  
**需求源模式**: B（会话归档）+ A（仓库既有流水线脚本）  
**档位**: light  
**主责**: `product-manager`

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 | 来源 |
|----|--------|------|--------|------|
| BP-1 | Cursor 宿主 e2e 通跑 | 完整走 G0→G5 归档，证明 SDD 在 Cursor 可用 | P0 | INT-1 / Q1=A |
| BP-2 | H1 决策真实授权 | Phase 3 前至少一次 `decision_ctl` chat 展示 + `respond` | P0 | Q1 / Q4=A |
| BP-3 | 证据可复跑 | 各阶段命令+实际输出落入本 change `evidence/` 与 workpad | P0 | INT-1 |
| BP-4 | 范围纪律 | 不改主线；无新可执行代码；暴露洞停住另开修复 change | P0 | Q2=A / Q3=A |

## 2. 跨能力业务交互

| ID | WHEN（源事件/条件） | THEN（目标动作） | 源能力 | 目标能力 | 失败策略 | 证据/备注（含 REQ ID） |
|----|---------------------|------------------|--------|----------|----------|------------------------|

- [x] 无跨能力联动 —— 理由：本 change 验证流水线宿主路径与门禁本身，不引入/不改多个业务 capability 的 WHEN→THEN；不新增共享 capability（REQ-2）。

## 3. 接口清单（人机 / 脚本）

| 接口 | 方向 | 说明 |
|------|------|------|
| `/sdd` 主会话 | 人 → Agent | 唯一对外入口 |
| `.flow/approval-profile.json` | 已 READY | Cursor fallback / reviewer=amireux |
| `flow_gate.py` | Agent → 脚本 | 阶段入口 |
| `decision_ctl.py` | Agent ↔ 人 | H1 chat + respond（Phase 3 前强制一次） |
| `verify.py` / unittest | Agent → 脚本 | G3 复跑切片 |

## 4. 业务约束

1. 不声称 Cursor 原生弹窗（H1 only）。
2. 未获用户要求不 `git commit` / `push`。
3. 默认不改主线代码与共享规约；洞 → 登记 + 新 change。
4. 本 change 目录内不新增可执行代码（Q3=A）。

## 5. 风险点

| 风险 | 等级 | 处置 |
|------|------|------|
| light 狗粮在 G2/G3 形状上仍可能因「无代码 diff」卡 fatal 形状 | 中 | 暴露则按 Q2 停住另开修复/升档；不硬改主线蒙混 |
| 决策门禁未 init 导致「未批仍推进」假绿 | 中 | Phase 3 前强制 init + respond；证据入 change |
| 假共识（一路接受推荐） | 低 | Q1–Q4 均为用户明确选择 A；退出前再确认 shared understanding |

## 7. 业务落地映射（强制 · 与构成深度表正交）

> **业务落地主路径**：业务结果 → 方案机制 → 可证伪验收。
> **禁止**用构成深度表冒充本表已完成。

### 主路径 N/A（可选）

- [x] 本 change 适用业务落地主路径 N/A
- **理由**：验证既有流水线在 Cursor 宿主上的可用性，不引入面向用户的业务结果、数据变更或新业务 capability。
- **触发条件**：当本 change 引入业务功能、用户可见业务结果或数据变更时，必须删除本 N/A 并填写业务结果↔机制↔验收映射。

### 映射表

不适用（见上方主路径 N/A）。

## 6. 共同理解摘要（待用户确认）

- 目标：Cursor 上 SDD e2e 狗粮，G0→G5。
- 强制：≥1 次 Phase 3 前 H1 `decision_ctl respond`。
- 切片：复跑既有脚本；只产证据/台账。
- 非目标：业务功能、quarantine 补归档、ZCode H3。
