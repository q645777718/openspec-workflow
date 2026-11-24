# 人读摘要: requirement-ambiguity-mapping-sync-fix

## 一句话问题

A 已归档但 Phase 5 同步与 QC/样本自证未收口，导致 G5 实质上不成立。

## 关键决策

| ID | 决策 | 为何这样选 |
|----|------|------------|
| D1 | 新 change 收口，不改归档 | INDEX 只读纪律 |
| D2 | VM 改 advisory 对齐正文 | 同事实唯一权威 |
| D3 | invariants 双路径 | copies 默认可复跑 |

## 不做

- 不重做 A 能力；不启动 D

## 验收一句话

INDEX 有 #19；共享 synced；selftest 含三类新坏样本；QC 模板形状；all/strict 绿。

## 任务依赖概览

```text
T01 INDEX/spec → T02 selftest → T03 QC/证据 → T04 verify 归档
```
