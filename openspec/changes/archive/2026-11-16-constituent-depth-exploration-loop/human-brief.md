# 人读摘要: constituent-depth-exploration-loop

## 一句话问题

怎样强制「业务探清 + 选型/架构探过」才能写实现，且不再和构成深度填表搞混？

## 关键决策

| ID | 决策 | 为何这样选 |
|----|------|------------|
| D1 | 业务映射∧两候选∧条件加深 | 用户合取要求 |
| D2 | `business-landing` 分立校验 | 防与 constituent-depth 再混 |
| D3 | 推倒重来作废填表探索节 | 方向纠偏 |

## 不做

- 新阶段；废构成深度表；文笔 fatal；追溯

## 验收一句话

`verify.py business-landing` 对缺映射/缺候选 FAIL，合格 PASS；文档写明禁止用构成深度冒充。

## 任务依赖概览

```text
T01 模板规则 → T02 verify → T03 自证种红 → T04 归档同步
```
