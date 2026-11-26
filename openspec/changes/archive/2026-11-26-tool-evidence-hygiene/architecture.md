# Architecture: tool-evidence-hygiene

**Change**: `tool-evidence-hygiene`

## 1. 架构约束

| ID | 约束 | 来源 |
|----|------|------|
| C1 | 三落点单一权威、互不复制 | AGENTS「单一事实唯一权威落点」 |
| C2 | 不新增 gate-id、不改分级 | proposal / clarify D1 |
| C3 | 副本为派生副本，单向同步 | AGENTS「运行时副本是派生副本」 |

## 2. QAS fitness

| QAS | 机制 | fitness |
|-----|------|---------|
| QAS-1 锚点稳定 | 标题稳定键 | `python3 scripts/rules_pack.py verify` |
| QAS-2 副本同步 | 派生标记 + 字节比较 | `python3 scripts/verify.py revision` |

## 3. Seam 影响面

N/A + 理由：纯规则文档，无模块边界或跨进程结构；影响面由规则包校验输出承担。

## 4. ADR 一致性

| 引用 ADR | 结论 | 说明 |
|----------|------|------|
| — | N/A | 无新增/修改 ADR；本变更不构成难回退架构决策 |

## 5. 已知空白

无新增归属空白；取证卫生不引入新的问题类别。
