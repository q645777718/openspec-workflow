# Proposal: matt-onramp-hardening

## Problem Statement

OpenSpec SDD 已内嵌 Matt 主流程，但旁路与架构体检后半段偏薄：wayfinder 无独立流程专节、handoff 与 workpad 易混、phase-boundaries 未成文、架构体检停在「HTML→Phase 0」而未强制 DEEPENING / DESIGN-IT-TWICE / ADR 闭环；上游增量技能（retro/pr/triage/wizard/implement-spec）未挂载；技能计数口径仍为 19+5。

## Solution

规则层硬化 + 增量内嵌 5 个上游技能 + 更新允许清单/config；**不**削弱 Phase 2 QC、Maker≠Checker、三轴审查、W0=L3。

## Non-Goals

- 不默认全库架构体检
- 不启用 implement-spec 为默认 Phase 3
- 不内嵌 ask-matt / software-factory / teach 等已排除项
- 不对既有 19 技能做无 diff 全文覆盖刷新

## User Stories

1. As a maintainer, I want architecture checkup candidates to enter Phase 0/1 with DEEPENING discipline, so that deepening is testable.
2. As an orchestrator, I want wayfinder/triage as first-class independent flows, so that foggy or external work is not forced into a single grill.
3. As an agent operator, I want handoff vs workpad clarified, so that session continuity has one authority.
4. As a blocked human, I want wizard hooks, so that credential steps are runnable scripts.
5. As a reviewer of the pipeline itself, I want skill counts to match the filesystem (29 = 24 + 5).

## Implementation Decisions

- Edit `WORKFLOW.md` / `AGENTS.md` / `openspec/config.yaml` / `UPSTREAM.md` / `doc-config-governance` / `invariants.json`
- Copy skills from zh-CN fork commit `5b57718`
- Archive this change under `openspec/changes/archive/2026-11-05-matt-onramp-hardening/`
- Research source: consuming repo notes `docs/research/matt-pocock-skills-pipeline-adoption.md` (copied in)
