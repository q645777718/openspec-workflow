# 人读摘要: clarify-dispatch-parity

> **受众**：人类审阅者（PM / 架构 / 评审）。  
> **权威**：行为与验收仍以 `specs/`、`execution-contract`、`tasks` 为准；本文只做人读扫读，**不得**引入未在规约出现的新行为。  
> **纪律**：禁止文件路径与代码片段；短句；答案前置。

## 一句话问题

澄清→派发公共入口与集合边界/单票验收/PASS 标记语义不一致，导致假绿与漏检。

## 关键决策

| ID | 决策 | 为何这样选 |
|----|------|------------|
| D1 | 扩展既有 consistency + flow_gate，不新建第二状态源 | 与 DecisionStore / 台账同构，避免双源 |
| D2 | 正式派发成功以 phase+action rc=0 为准，禁止 load_rules 掩盖 | 堵住假绿口 |
| D3 | 夹具 terminal 应答；原生弹窗标未验证 | 可复跑机械链，不伪造宿主 UI |

## 不做

- 自动识别遗漏验收标准（另开 change）
- 真实 Cursor/ZCode 原生弹窗与宿主账单验收

## 验收一句话

20 项专项测试与 `clarify_parity_accept` 退出 0，且证据中正式 Phase 3 implement rc=0 与同票验收关联齐全。

## 任务依赖概览

```text
T01 → T02 → T03 → T04 → T05
```

> 细节与 blocking edges 以 `execution-contract.md` / `tasks.md` 为准。
