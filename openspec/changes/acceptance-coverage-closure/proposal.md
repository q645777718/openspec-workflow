# Proposal: acceptance-coverage-closure

**Change**: `acceptance-coverage-closure`
**范围权威**: 用户本轮指令（五项行为 + S1–S7）+ 本提案
**前置**: `clarify-dispatch-parity`（参照 HEAD `d4a6e65`）；遗漏验收标准此前显式范围外，本 change 承接

## 0. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 问题 | Agent 常以自选测试全绿宣布完成，漏验/错验/证据过期 |
| 交付 | 标准×证据闭包引擎；正式验收入口；缺项幂等返工；S1–S7 可复跑 |
| 不做 | 新增专家；默认上 E2E/生产；宿主账单；伪造原生弹窗；修复第一项旧 ledger 恢复 |
| 人读 brief | `human-brief.md` |

## 1. Problem Statement

完成判定此前可在未覆盖用户已确认验收标准的情况下声称通过：库测冒充 CLI、非零退出冒充边界拒绝、阶段产物冒充成功派发。需要同一套完成判定接到真正宣布完成的入口，并只派仍缺的工作。

## 2. Proposed Solution

- 分母：Validation Matrix ∪ 显式机读台账；禁止建议升门禁、禁止漏列缩分母
- 引擎：逐项 `pass`/`fail`/`not_evaluated`/`na`；入口错配 / 冲突原因 / 连续链 / 指纹过期
- 入口：`flow_gate accept-coverage` 始终强制；`flow_gate done` 在 opt-in（yaml 或显式台账）时阻断
- 返工：按缺口幂等票；影响面使关联项重验
- 证据：仓内验收脚本 + 单测；夹具标注非真实宿主

## 3. Alternative Approaches Considered

| 候选 | 结论 |
|------|------|
| A 扩展 flow_gate + 共享引擎 | 采纳 |
| B 新建第二任务/状态系统 | 否决 |
| C 仅新增手工命令 | 否决（不算接到入口） |
| D 对全部历史 change 无 opt-in 强制 Matrix | 否决（破坏既有 done）；新 change 默认 opt-in |

## 4. Source Items

| 源条目 | REQ | 三态 |
|--------|-----|------|
| 五项行为 1–5 | REQ-1..5 | 本次纳入 |
| S1–S7 | 验证场景 | 本次纳入 |
| 第一项 ledger 恢复失败 | — | 已知遗留（不修） |
| 真实宿主弹窗/账单 | — | 显式范围外 / 未测 |

## 5. Explicit Non-Goals

- 修复 `clarify-dispatch-parity` 干净 clone 后 requirement-ledger 无法重建批准态
- 真实 Cursor/ZCode 原生弹窗与宿主用量账单
- 削弱既有 fatal 门禁或自填 `verified`
