# PRD 输入归档 · human-readable-spec-layer

**模式**: B（会话归档）  
**日期**: 2026-11-16

## 问题

OpenSpec / SDD 产出的 architecture、spec、tasks 等对 **人类** 很难扫读；现有纪律偏 Agent 可执行与门禁可复算。

## 期望

不评判文笔好坏；至少 **格式上人能基本读懂**。权威 `spec`/`tasks` 不换位；加人读层与轻量模板扫读节。

## 已拍板决策

| # | 决策 | 来源 |
|---|------|------|
| D1 | G2：形状 fatal；文笔/六维质量最多 advisory | 用户明确（格式可读，不审写得好不好）→ 映射 A |
| D2 | Phase 1 由架构师与 design/spec **同轮**产出 `human-brief` | 用户明确选择 A |
| D3 | `human-brief` 必产 + `proposal`/`design`/`tasks` 加轻量扫读节 | 用户明确选择 B |
| D4 | 只要 Markdown | 用户明确选择 A |
| D5 | 仅规则生效后的**新 change** 强制；旧归档不追溯 | 用户明确选择 A |
| D6 | 落地 = 模板 + WORKFLOW/AGENTS + `verify.py`；**不**新增斜杠技能 | 用户明确选择 A |

## Non-Goals

- 不 vendor `spec-to-readable-html` / 不产 HTML
- 不改 G2/G3 既有 fatal 语义（仅**增列** human-brief 形状项）
- 不替换 `spec.md` / `tasks.md` / `execution-contract` 的权威地位
- 不改写 `writing-for-agents` 为「给人写」
- 不追溯历史归档
