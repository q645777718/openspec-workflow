# Architecture Fitness: evidence-based-selection-order-redo

## 1. 高优 QAS

| QAS | 命令 | 阈值 | 结果 |
|-----|------|------|------|
| QAS-1 | `python3 scripts/verify.py selftest` | 抓住删§0/外查无改变 | 见 evidence/selection/selftest-catch.txt |
| QAS-2 | `python3 scripts/verify.py selection-order --change evidence-based-selection-order-redo --strict` | PASS | 见 evidence/selection/selection-order-out.txt |

## 2. ADR 一致性

N/A: 未新开 ADR；决策落在 design §5。

## 3. Seam 影响面

> **外查触发依据** → `selection-matrix` §0 ③（不在此复制选型正文）。

| Seam | 证据形态 | 命令/输出 |
|------|----------|-----------|
| S1 模板↔校验器 | N/A + 理由：无目标仓业务图；量具自证 | selftest |
