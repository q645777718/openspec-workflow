---
name: codegraph-impact
description: >-
  在架构触及 / 跨 seam / 架构体检加深时，用钉死版本的 CodeGraph（CLI 或 MCP）
  产出可复跑结构影响面证据，写入 design 证据节。禁止用 grep 扫库代替结构问答。
---

# CodeGraph 结构影响面（流水线薄技能）

本技能是 OpenSpec 流水线自建桥接层，**不**复制上游 CodeGraph 引擎正文。

## 何时用

命中任一强制触发（见规则文档）：

1. 触及 Seam / 模块边界 / 对外公共接口
2. 跨 seam / 新基础设施 / 跨进程（通常伴随 W0）
3. 架构体检选中候选后的加深 brief

否则在 design 证据节写 `N/A + 理由`。

## 怎么做

1. `scripts/ensure-codegraph.sh --check`（失败则 `blocked` 或先跑无 `--check` 安装钉死版本）
2. 目标仓：`codegraph status`；未初始化则请人 `codegraph init`（blocked 三段式）
3. 优先 MCP `codegraph_explore`；不可用则同版本 CLI：`codegraph explore "…"`
4. **禁止**把全量 `codegraph index` 当作每次派发默认步骤；日常依赖 auto-sync，必要时 `sync`
5. 将 **命令 + 实际输出摘要** 写入 design「结构影响面证据」；模块级结论可进 proposal；**路径/源码不得进 specs**
6. 台账记录本次是否触发及出口（含 CLI 降级 / 拒装风险）

## 不可用出口

- 未 bootstrap → preflight/blocked  
- 未 init → blocked  
- MCP 挂、CLI 可用 → CLI 降级并记台账  
- 拒装 → 显式假设 + 遗留风险；**禁止**伪造成已评估  
