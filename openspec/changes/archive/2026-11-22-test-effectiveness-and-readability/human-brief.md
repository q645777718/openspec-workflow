# 人读摘要: test-effectiveness-and-readability

## 一句话问题

覆盖矩阵常只证明「写过计划」，不证明「跑过测试」；可读性度量缺少项目可复跑命令证据。

## 关键决策

| ID | 决策 | 为何这样选 |
|----|------|------------|
| D1 | advisory + --strict | 不误伤存量 |
| D2 | 语言无关命令 | 规则集不绑栈 |
| D3 | passing 禁占位并追 test-results | 堵住假绿 |
| D4 | 固定五行度量或 N/A | 可机械核 |
| D5 | 未授权副本降级 | 硬约束 |

> 全部为用户接受推荐（并指示一路到归档）。

## 不做

- 新 fatal gate-id
- 硬编码 Java 命令
- 第三方依赖
- 未授权改运行时副本

## 验收一句话

test-evidence / quality-metrics 可复跑；selftest 正负样本绿；命令表与 AGENTS 已接线。

## 任务依赖概览

```text
T00 模板 → T01 test-evidence → T02 quality-metrics → T03 接线 → T04 强化 → T05 证据
```
