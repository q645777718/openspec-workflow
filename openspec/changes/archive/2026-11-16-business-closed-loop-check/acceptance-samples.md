# 验收样本集: business-closed-loop-check

| 判据 | 层 | VERIFY | 正常路径 | 边界/异常路径 |
|------|----|--------|----------|----------------|
| BCL-R1-1 | L1 | 检索 AS 模板闭环 hop 节 | 含 hop-id/WIRED/BROKEN/技能名 | 删节 → closed-loop FAIL |
| BCL-R2-1 | L1 | 技能目录 + testing-integration 边界 | 命中 | 缺技能 → FAIL |
| BCL-R3-1 | L2 | `python3 scripts/verify.py closed-loop` | PASS | 种红 BROKEN 无 ACCEPT → FAIL |
| BCL-R4-1 | L1 | `python3 scripts/verify.py revision` | 标记对齐 | 落后 → FAIL |

## 闭环门闩

**N/A + 理由**：本 change 为规则集检测能力，无目标仓跨 seam 业务主路径；以 `closed-loop` 种红自证。

## seam × 边界类

三 seam（证据/技能/校验）适用空与缺失、失败注入；清洁/耦合/量级 **N/A**（无运行时产品 seam）。

## 可证伪

见 `evidence/falsifiability-closed-loop.md`
