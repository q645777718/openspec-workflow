# Architecture Fitness: tool-evidence-hygiene

**Change**: `tool-evidence-hygiene`

## 1. 架构约束

| ID | 约束 | 来源 | 命令 | 频率 |
|----|------|------|------|------|
| C1 | 三落点单一权威、互不复制 | AGENTS「单一事实唯一权威落点」 | `python3 scripts/rules_pack.py verify` | 每次规则变更 |
| C2 | 不新增 gate-id、不改分级 | proposal / clarify D1 | `git diff -- AGENTS.md WORKFLOW.md openspec/config.yaml` | 每次审查 |
| C3 | 副本为派生副本、单向同步 | AGENTS「运行时副本是派生副本」 | `python3 scripts/verify.py revision` | 每次同步后 |

## 2. QAS fitness

| QAS | 命令 | 频率 / 断言 | 证据 |
|-----|------|-------------|------|
| QAS-1 锚点稳定 | `python3 scripts/rules_pack.py verify` | 每次规则变更；PASS=rules-packs | PASS=rules-packs（evidence/test-results.md） |
| QAS-2 副本同步 | `python3 scripts/verify.py revision` | 每次同步后；标记=复算 revision | PASS=1 FAIL=0（evidence/test-results.md） |
| QAS-3 包体量 | `python3 scripts/rules_pack.py measure --json` | 每次规则变更；各 phase reduction_pct 记录 | docs/testing/rule-pack-burden.json |

## 3. Seam

| Seam | 触发 | 命令 | 输出摘要 | N/A 理由 |
|------|------|------|----------|----------|
| S1 规则构建器 | N/A + 理由：纯规则文档，无模块边界或跨进程结构 | — | — | 无 Seam 级结构证据 |
| S2 派生副本 | 是 | `python3 scripts/verify.py copies` | PASS=1；两份 sha256 一致 | — |

## 4. ADR

| 引用 ADR | 可解析 | Consequences | Revisit Triggers | 备注 |
|----------|--------|--------------|------------------|------|
| N/A | N/A | 无 | 无 | 无新难回退决策；本变更不新增 ADR |
