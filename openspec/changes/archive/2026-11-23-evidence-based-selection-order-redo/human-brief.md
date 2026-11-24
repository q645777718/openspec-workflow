# 人读摘要: evidence-based-selection-order-redo

## 一句话问题

Change B 把 G3 drift 的失败证据归档成了「通过」，并用「遗留」掩盖门禁作废。

## 关键决策

| ID | 决策 | 为何这样选 |
|----|------|------------|
| D1 | 开 redo 不改原归档 | 归档只读 |
| D2 | 先写 evidence 再冻哈希 | 仓规 drift 纪律 |
| D3 | L-B-* 入 INDEX | 与 A/D 收口同构 |

## 不做

- 不重做 selection-order 能力本体
- 不就地改原 B 归档正文
- 不改上游技能

## 验收一句话

`verify all` FAIL=0 落盘；workpad G3/G4=复算；INDEX 含 L-B-ISO/L-B-EV。

## 任务依赖概览

```text
T00 形状 → T01 证据 → T02 冻哈希 → T03 索引 → T04 归档
```
