# 人读摘要: tool-evidence-hygiene

## 一句话问题

Agent 在已经用只读工具查到答案后，还会为了「再确认一下」多开一次 Shell；遇到 Cursor 的 `Aborted` 又会空等或连环重试，把卡顿和空转当成了取证。

## 关键决策

| ID | 决策 | 为何这样选 |
|----|------|------------|
| D1 | 不新增 gate-id，改用规则注入 | 无法可靠观测工具调用，新增门禁会造假证据 |
| D2 | 决策、操作、术语分写三处 | 单一事实单一权威，任何一处可独立链接与核对 |
| D3 | 同步两份派生技能副本 | 规则集是权威，副本是 Agent 实际读取的入口 |

## 不做

- 不 hook Cursor 的 Shell 进程。
- 不修复 `failed to spawn: Aborted` 的根本原因。
- 不把规则写进目标仓的 user rule。

## 验收一句话

core 规则包含三处锚点且规则包校验通过；两份派生副本的 revision 与规则集复算值一致、字节一致。

## 任务依赖概览

```text
T01 三落点
  └→ T02 core 挂载
       └→ T03 副本同步
            └→ T04 台账收口
```

> 细节与 blocking edges 以 `execution-contract.md` / `tasks.md` 为准。
