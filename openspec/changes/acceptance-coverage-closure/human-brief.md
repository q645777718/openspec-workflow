# 人读摘要: acceptance-coverage-closure

> **受众**：人类审阅者。行为与验收以 `specs/`、`tasks` 为准。

## 一句话问题

Agent 用自选测试全绿宣布完成，漏掉用户已确认的验收标准。

## 关键决策

| ID | 决策 | 为何这样选 |
|----|------|------------|
| D1 | 共享闭包引擎接到 `accept-coverage`；`done` opt-in 阻断 | 接到真正入口，且不误伤未建台账的历史 change |
| D2 | 状态复用 pass/fail/not_evaluated/na | 与校验器词汇一致 |
| D3 | 缺口幂等票，不新建第二任务系统 | 遵守单一状态源 |

## 不做

- 修复第一项旧 requirement-ledger 恢复
- 真实宿主弹窗/账单

## 验收一句话

S1–S7 验收脚本与单测退出 0；正式 `accept-coverage` 对缺项拒绝全过。

## 任务依赖概览

```text
T01 → T02 → T03 → T04 → T05
```
