# Architecture Fitness: implementation-handoff-actions

## 1. 架构约束

| ID | 约束 | 来源 | 可执行核对 | 频率 |
|----|------|------|------------|------|
| C1 | 不改 implement 技能 | Non-Goals | `git status --short .opencode/skills/implement` | 每次 |
| C2 | implement-trace 可达 | R5 | `python3 scripts/verify.py commands` | 每次 |
| C3 | 三动作形状可复跑 | R1–R4 | `python3 scripts/verify.py implement-trace --change implementation-handoff-actions --strict` | 每次 G3 |

## 2. QAS fitness（命令 + 频率）

| QAS | 命令 | 频率 / 断言 | 证据指针 |
|-----|------|-------------|----------|
| QAS-1 | `python3 scripts/verify.py selftest` | 每次；抓住三坏样本 | evidence/handoff/selftest-catch.txt |
| QAS-2 | `python3 scripts/verify.py implement-trace --change implementation-handoff-actions --strict` | 每次 G3；PASS | evidence/handoff/implement-trace.txt |

## 3. Seam 影响面

| Seam | 触发？ | 命令（CodeGraph 或兜底） | 输出摘要 | N/A 理由 |
|------|--------|--------------------------|----------|----------|
| S1 | 否 | — | — | N/A: 规则集模板↔校验器量具，无目标仓业务调用图；以 selftest 为 blast 证据 |
| S2 | 否 | — | — | N/A: 文档/命令表接线，无跨进程业务 seam |

## 4. ADR 一致性

| 引用 ADR | 可解析？ | Consequences | Revisit Triggers | 备注 |
|----------|----------|--------------|------------------|------|
| 本 change 新难回退 ADR | N/A | — | — | N/A 理由：无新难回退 ADR |
