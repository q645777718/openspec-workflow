# 人读摘要: human-readable-spec-layer

> **受众**：人类审阅者（PM / 架构 / 评审）。  
> **权威**：行为与验收仍以 `specs/`、`execution-contract`、`tasks` 为准；本文只做人读扫读，**不得**引入未在规约出现的新行为。  
> **纪律**：禁止文件路径与代码片段；短句；答案前置。

## 一句话问题

SDD 产出的方案与任务对人类很难扫读；需要格式上能基本读懂的人读层，且不削弱 Agent 门禁。

## 关键决策

| ID | 决策 | 为何这样选 |
|----|------|------------|
| D1 | 形状 fatal、文笔不 fatal | 保证格式可读，避免主观文笔挡门禁 |
| D2 | Phase 1 架构师与 design 同轮产 brief | 人对齐不拖到归档后 |
| D3 | brief + proposal/design/tasks 扫读节 | 既有人读视图，源头也不至于墙文 |
| D4 | 仅 Markdown；仅新 change；无新斜杠技能 | 可 diff、可核对、技能数不涨 |

## 不做

- 不产 HTML；不追溯旧归档；不以 brief 偷换 spec/tasks 权威；不把「写得好不好」设为 fatal

## 验收一句话

新 change 在有 design 时具备非空 `human-brief` 五节，且 `verify.py human-brief` 通过；模板含扫读摘要。

## 任务依赖概览

```text
T01 模板与规程 → T02 verify 形状 → T03 规约与运行时同步
```
