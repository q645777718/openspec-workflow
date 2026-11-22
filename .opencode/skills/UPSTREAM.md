# 内嵌技能上游同步记录

本目录中除 `openspec-*`（本工作流自带）外的上游技能，内嵌自
[vinvcn/mattpocock-skills-zh-CN](https://github.com/vinvcn/mattpocock-skills-zh-CN)
（`mattpocock/skills` 的简体中文本地化版）。

## 快照

- **上游 commit**: `5b57718666917f8a6a0ff3066ae8d5ec386baef4`
- **同步日期**: 2026-11-05
- **同步说明**: `matt-onramp-hardening` — 在既有 19 技能基础上**增量**纳入 `retro` / `pr` / `triage` / `wizard` / `implement-spec`（整目录拷贝）；未对既有 19 做全文覆盖刷新（避免无 diff 大噪声）。下次全量刷新仍走下方「更新流程」。
- **相对 mattpocock/skills main**: 中文 fork tip 已含上述技能；`software-factory` 等 in-progress **仍不内嵌**。

## 内嵌清单（24 个上游技能）

| 技能 | 上游目录 | 流水线用途 |
|------|---------|-----------|
| `grill-with-docs` | engineering/ | Phase 0 对齐访谈（含 docs 产出） |
| `grilling` | productivity/ | 访谈原语（grill-with-docs 依赖） |
| `domain-modeling` | engineering/ | Phase 0 术语建模 |
| `codebase-design` | engineering/ | Phase 1 Seam / Deep Module 设计（含 DEEPENING / DESIGN-IT-TWICE） |
| `research` | engineering/ | Phase 1 需求 vs 代码库调研 |
| `to-spec` | engineering/ | Phase 1 规约综合 |
| `to-tickets` | engineering/ | Phase 1→3 执行契约：tracer-bullet tickets |
| `tdd` | engineering/ | Phase 3 TDD 纪律 |
| `implement` | engineering/ | Phase 3 默认实现路径 |
| `implement-spec` | engineering/ | Phase 3 **非默认**并行 integration-branch 编排（须用户显式选用） |
| `code-review` | engineering/ | Phase 4 审查（本流水线升为三轴） |
| `diagnosing-bugs` | engineering/ | Bug 诊断循环 |
| `improve-codebase-architecture` | engineering/ | 架构体检（独立流程；重点） |
| `resolving-merge-conflicts` | engineering/ | Phase 3 支援：冲突解决纪律 |
| `setup-pre-commit` | misc/ | 项目初始化：Husky + lint-staged 等 |
| `setup-matt-pocock-skills` | engineering/ | 初始化 issue tracker / labels / docs 目录 |
| `handoff` | productivity/ | 跨 harness/目录/同事便携交接（≠ workpad） |
| `wayfinder` | engineering/ | 大雾规划独立流程 |
| `writing-for-agents` | productivity/ | CONTEXT.md / spec / AGENTS.md 写作规范 |
| `prototype` | engineering/ | 一次性原型（Phase 0 ungrillable / wayfinder） |
| `retro` | engineering/ | Phase 5/失败后 advisory：改 agent 环境 |
| `pr` | engineering/ | PR body 模板（Summary / Evidence / Merge Danger） |
| `triage` | engineering/ | 外来 issue/PR 队列独立流程 |
| `wizard` | engineering/ | blocked 人机步骤向导 |

## 未内嵌（有意排除）

`ask-matt`（路由由主 Agent + AGENTS.md / `/sdd` 承担；其 `PHASE-BOUNDARIES` 思想已写入 `WORKFLOW.md`「会话边界」）、
`teach`、`wait-what`、`grill-me`、`to-questionnaire`、in-progress（含 `software-factory`）与 deprecated 全部——保持清单精简。

## 更新流程

```bash
git clone --depth 1 https://github.com/vinvcn/mattpocock-skills-zh-CN.git /tmp/mzp
# 对照上表逐目录整目录覆盖（tdd、codebase-design、triage 等为多文件技能，禁止只拷 SKILL.md）
# 完成后把新 commit hash 与同步日期写回本文件
```
