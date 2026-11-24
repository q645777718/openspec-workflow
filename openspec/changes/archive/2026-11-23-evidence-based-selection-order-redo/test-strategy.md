# Test Strategy: evidence-based-selection-order-redo

## 层级

| 层级 | 范围 | 工具 |
|------|------|------|
| L1 | 形状核 | verify.py selection-order / selection / selftest |
| L2/L3 | N/A | 无运行时服务 |

## 边界类覆盖

| Seam | 适用类 | 覆盖 | 理由 |
|------|--------|------|------|
| S1 | 空/缺节 | 删 §0 | selftest |
| S1 | 非法外查 | 无「改变」 | selftest |
| S1 | 清洁上下文 | 正样本 order-export | selftest |
| 其余类 | N/A | — | 无运行时并发/量级 |

## 可证伪

| 项 | 种入 | 变红 | 回滚 |
|----|------|------|------|
| F1 | 删 §0 | selection-order FAIL | 恢复文件 |
| F2 | 外查无改变 | FAIL | 恢复 |
| F3 | 纯外部候选 | selection FAIL | 恢复 |
