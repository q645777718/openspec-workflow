# Design: README 重写为个人 harness 入口（P5）

## 现状证据（必须带 path:line）

- `README.md:1` — 定位句："面向存量工程的 AI-Native SDD 研发工作流"（组织级）
- `README.md:26-96` — 设计原则/总体架构/六阶段（多专家流水线叙事）
- `README.md:196-256` — 快速开始（git clone + install-agent-runtime + /sdd）
- `scripts/osw.py:141-170` — 命令面实际只有 check/verify/state/review/new/next/run/ship/learn 9 子命令

## 候选方案

### 方案 A：原位重写 README.md，旧文移 docs/legacy-README.md

- 做法：新写一屏式 README（定位/命令/卡点/上手/架构简图链接）；`git show HEAD:README.md` 存档
- 优点：根入口即时反映新定位；历史完整可查
- 缺点：无

### 方案 B：README 顶部加"个人模式"章节，其余不动

- 做法：只加一节
- 优点：改动最小
- 缺点：新旧叙事混杂，"一屏学会"目标不成立

## 取舍

- 选择：A
- 理由：目标读者变成个人开发者，前屏必须换叙事
- **被否决方案的理由**：B 无法达成 P5 验收（前 60 行可见 5 命令 + 2 卡点）

## 影响面

- 改动文件：README.md（重写）、docs/legacy-README.md（新增）
- 数据 / 接口兼容：无代码影响；Gitee 链接仍指向根 README
- 回滚方式：`git revert` 单提交
