# 内嵌技能上游同步记录

本目录中除 `openspec-*`（本工作流自带）外的 19 个技能，内嵌自
[vinvcn/mattpocock-skills-zh-CN](https://github.com/vinvcn/mattpocock-skills-zh-CN)
（`mattpocock/skills` 的简体中文本地化版）。

## 快照

- **上游 commit**: `9fb0161ac2be0c45c59cbea0878eb77d92cc24b5`
- **同步日期**: 2026-08-22
- **上游说明**: 按内容刷新方式同步上游，不带上游 Git 历史

## 内嵌清单（19 个）

| 技能 | 上游目录 | 流水线用途 |
|------|---------|-----------|
| `grill-with-docs` | engineering/ | Phase 0 对齐访谈（含 docs 产出） |
| `grilling` | productivity/ | 访谈原语（grill-with-docs 依赖） |
| `domain-modeling` | engineering/ | Phase 0 术语建模 |
| `codebase-design` | engineering/ | Phase 1 Seam / Deep Module 设计 |
| `research` | engineering/ | Phase 1 需求 vs 代码库调研 |
| `to-spec` | engineering/ | Phase 1 规约综合（替代幽灵引用 spec-writer） |
| `to-tickets` | engineering/ | Phase 1→3 执行契约：tracer-bullet tickets（替代幽灵引用 contract-builder） |
| `tdd` | engineering/ | Phase 3 TDD 纪律 |
| `implement` | engineering/ | Phase 3 按 spec/tickets 实现（替代幽灵引用 build-executor） |
| `code-review` | engineering/ | Phase 4 双轴审查 |
| `diagnosing-bugs` | engineering/ | Bug 诊断 6 阶段循环 |
| `improve-codebase-architecture` | engineering/ | 架构体检（独立流程） |
| `resolving-merge-conflicts` | engineering/ | Phase 3 支援：冲突解决纪律 |
| `setup-pre-commit` | misc/ | 项目初始化：Husky + lint-staged + typecheck + test 钩子 |
| `setup-matt-pocock-skills` | engineering/ | 初始化 issue tracker / labels / docs 目录 |
| `handoff` | productivity/ | 跨会话交接文档 |
| `wayfinder` | engineering/ | 大变更预处理：decision tickets 共享地图 |
| `writing-for-agents` | productivity/ | CONTEXT.md / spec / AGENTS.md 写作规范 |
| `prototype` | engineering/ | 一次性原型代码回答设计问题（wayfinder 依赖；多文件：LOGIC.md/UI.md） |

## 未内嵌（有意排除）

`ask-matt`（路由功能由主 Agent + AGENTS.md 路由表承担）、
`triage`、`wizard`、`teach`、`wait-what`、`grill-me`、`to-questionnaire`、in-progress 与 deprecated 全部——保持清单精简。

## 更新流程

```bash
git clone --depth 1 https://github.com/vinvcn/mattpocock-skills-zh-CN.git /tmp/mzp
# 对照上表逐目录整目录覆盖（tdd、codebase-design 等为多文件技能，禁止只拷 SKILL.md）
# 完成后把新 commit hash 写回本文件
```
