---
name: business-closed-loop-check
description: >-
  Phase 3 业务闭环检测：把 IX/AS 声明的 hop 用 CodeGraph 逐跳取证，
  产出 WIRED/BROKEN/N/A 表。Existence≠Integration；禁止 grep 冒充结构问答。
  适用于 /business-closed-loop-check、SDD Phase 3 闭环门闩、跨 seam hop 取证。
disable-model-invocation: true
---

# 业务闭环检测（流水线薄技能）

本技能是 OpenSpec 流水线**本仓自建**层。心智参考 open-gsd **`gsd-integration-checker`** 的 **Existence ≠ Integration**；证据通道复用钉死版本 **CodeGraph**（与 `codegraph-impact` 同族 ensure/init/CLI·MCP 纪律）。**不** vendor flow-trace / audit-flow 整包。

## 斜杠入口

用户可显式运行 **`/business-closed-loop-check`**（与 `/grill-with-docs` 同级 User-invoked）。  
流水线 Phase 3 闭环门闩前也可由主 Agent **Read 本文件**后派给 `testing-integration` 执行。

## 何时用

由 `testing-integration`（主责）在 Phase 3 **闭环门闩**前加载，或用户直接 `/business-closed-loop-check`，命中任一：

1. 跨 seam / 跨进程 / 新基础设施 change
2. 契约含闭环门闩票且非 N/A
3. 需求拆解「跨能力业务交互」表非空（IX 行）

非跨 seam 且无 IX：在 AS/契约写 `闭环 N/A + 理由`，跳过取证。

## 怎么做

1. **展开 hop**：从需求拆解 IX 行 ∪ AS/契约闭环声明，列出有序边 `from → to`（入口 → … → 可观察出口）。实现者可草拟；本角色负责取证与结论。
2. **工具就绪**：`scripts/ensure-codegraph.sh --check`；目标仓 `codegraph status`；未 init → `blocked` 三段式（与 `codegraph-impact` 同出口族）。
3. **逐跳取证**：优先 MCP `codegraph_explore`；否则同版本 CLI `codegraph explore "…"`。每跳问清：A 是否调用/触发 B，或是否到达外部副作用（消息/写库/告警）。
4. **写入证据**：`openspec/changes/<name>/evidence/closed-loop.md`（推荐）或 AS「闭环 hop 证据」表。
5. **判定纪律**：
   - 结论域仅 `{WIRED, BROKEN, N/A}`；`N/A` 必须理由。
   - **禁止**因「两边模块都存在」判 WIRED；必须证明连接或调用链。
   - 主路径 `BROKEN` → 回流实现票，或 `ACCEPT_WITH_RISKS`（风险入台账）；否则不得宣称闭环过线。
6. **机械核对**：收尾跑 `python3 scripts/verify.py closed-loop`（形状；不做图谱语义真值）。
7. **禁止**自填台账 `verified` / 自称 G3 `pass`。

## 证据表形状

| hop-id | 声明边（from → to） | 来源（IX/AS） | CodeGraph 命令摘要 | 结论 | 处置 |
|--------|---------------------|---------------|-------------------|------|------|
| H1 | … | IX1 | explore "…" | WIRED | — |

## 不可用出口

- 未 bootstrap → preflight/blocked  
- 未 init → blocked  
- MCP 挂、CLI 可用 → CLI 降级并记台账  
- 拒装 → 显式假设 + 遗留风险；**禁止**伪造成 WIRED  

## 非目标

- 不做全仓业务流自动发现（flow-trace 类）
- 不替换 L2/L3 测试执行与种红
- 不把「业务语义是否正确」做成机械 fatal
