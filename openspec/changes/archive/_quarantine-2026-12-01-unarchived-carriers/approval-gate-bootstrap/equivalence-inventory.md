# Equivalence Inventory: approval-gate-bootstrap

**产出者**: testing-acceptance-author

| 行 ID | 维度 | 等价分区 / 组合 | 期望行为要点 | 覆盖 |
|---|---|---|---|---|
| INV-1 | 宿主 | zcode / cursor / claude-code / codex / ci / unknown | 仅 zcode→host-popup；其余 fallback/blocked | AS-BOOT-1/2 |
| INV-2 | 确认 | approve+smoke / approve 无 smoke / reject / reviewer=runner | 只有 approve+smoke 且 reviewer≠runner → READY | AS-BOOT-1 |
| INV-3 | 身份 | none / hmac 有效 / hmac 错签 / 过期 / 重放 / command 失败 | 仅有效签名/命令 → verified=true | AS-ID-1 |
| INV-4 | 复用 | 同宿主 / 宿主变化 / 缺 profile | EXISTS / force / 重建 | AS-BOOT-3 |
| INV-5 | 通道 | host-popup / fallback / blocked | 不得把 fallback 写成已弹窗 | AS-BOOT-2 |

## 活库勾选

| 探针 ID | 处置 |
|---|---|
| P-AS-LAZY-CLASS | 已覆盖：每个边界类至少 1 条 AS，且 AS-BOOT-1/2/3 与 AS-ID-1 分布在不同边界 |
| P-OTHER | N/A + 理由：本 change 不涉及对应边界；触发条件 = 引入该类边界时复核 |
