# 等价类/组合清单（本 change 自举）

| 行 ID | 维度 | 等价分区 / 组合 | 期望行为要点 | 覆盖 |
|-------|------|-----------------|--------------|------|
| INV-1 | 产物 | 清单/样本/攻击清单/活库 | 均声明进 G2 | AS VAC-R1/R2/R4 |
| INV-2 | 角色 | 样本作者 vs 对抗者 | Maker≠Checker | VAC-R2 |
| INV-3 | 严重度 | high 五触发 / low | 关闭规则分叉 | VAC-R3 |
| INV-4 | 关闭 | 补样本/改上游/推迟 | 未处理 fatal | VAC-R3 |
| INV-5 | 门禁 | fatal vs advisory | 密度仅 advisory | VAC-R5/R6 |

## 活库勾选

| 探针 ID | 处置 |
|---------|------|
| P-CLEAN-CTX | N/A — 本 change 无运行时会话 seam；规则已写入 test-quality 第 8 类 |
| P-COUPLE-FAIL | N/A — 同上，第 9 类 |
| P-SCALE-LADDER | N/A — 同上，第 10 类 |
| P-AS-LAZY-CLASS | 已覆盖 — 本 capability 正是反「每类 1 条」；见 VAC-* |
