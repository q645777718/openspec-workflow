# Proposal: business-closed-loop-check

## Why

结构图谱证明「有节点」不够；需要声明边的 WIRED/BROKEN 判定，堵住实现假绿。

## What Changes

- AS/契约闭环门闩升格为 hop 证据表
- 自建技能 `business-closed-loop-check`；技能 31→32（本仓自建 2→3）
- `verify.py closed-loop` + 命令表
- testing-integration 边界；glossary；AGENTS/WORKFLOW

## Capabilities

| Capability | Change |
|------------|--------|
| doc-config-governance | 技能计数 32 / 3 本仓自建 |
| agent-delivery-chain | 引用闭环机械核对（命令表可达） |

## Out of Scope

- flow-trace / audit-flow 默认 runtime
- 新编排 Phase

## 需求对抗（摘要）

1. 模块存在即闭环？→ **否**（Existence≠Integration）  
2. 谁取证？→ testing-integration  
3. BROKEN 怎么办？→ 回流或 ACCEPT_WITH_RISKS  
4. 无 CodeGraph？→ blocked/降级，禁止伪 WIRED  
5. 规则集 change 自身？→ 闭环 N/A + 理由
