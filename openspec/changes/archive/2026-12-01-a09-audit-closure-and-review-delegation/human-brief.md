# 人读摘要: a09-audit-closure-and-review-delegation

## 一句话问题

A09 因决策库未签名、证据矛盾、身份未验证、归档校验不覆盖而 NE。

## 关键决策

| ID | 决策 | 为何 |
|----|------|------|
| D1 | 迁移重签而非重建 | 保留历史审批 |
| D2 | 旧归档只读 + overlay | 不改旧 G5 |
| D3 | 无记忆子代理需 L3 | 无法开新会话时仍可审核 |

## 不做

- 不修改旧归档 evidence。
- 不伪造全新宿主会话。
- 不做 IoT。

## 验收一句话

带 key 的 decision verify 为 true，`verify.py archive` PASS，A09 报告按 delegated 字段通过。

## 任务依赖概览

```text
T01 → T04
T02 → T04
T03 → T04
```
