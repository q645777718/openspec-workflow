# Architecture · topology-fault-derivation

## 概览

在既有 `scripts/verify.py` 内新增 advisory 子命令 `fault-derivation`，解析活动 change 根级 `test-strategy.md` 的 §4′/§4″。

## 组件

| 组件 | 职责 |
|------|------|
| templates/test-strategy.md | 人填表权威 |
| check_fault_derivation | 机械形状核 |
| selftest 三负样本 | 可证伪 |
| AGENTS/WORKFLOW/glossary | 规则接线 |

## ADR

见 `adr/0001-fault-derivation-advisory.md`。
