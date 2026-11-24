# 等价类/组合清单: acceptance-gap-closure

**产出者**: `testing-acceptance-author`（对抗者可增补行）
**纪律**: 先本清单，后 `acceptance-samples.md`；每条样本须填「清单行 ID」。

| 行 ID | 维度 | 等价分区 / 组合 | 期望行为要点 | 覆盖（AS-id / 推迟+触发） |
|-------|------|-----------------|--------------|---------------------------|
| INV-1 | 盲测案例来源 | 独立需求 / 依赖历史上下文 | 独立需求可盲测；依赖上下文标 state 场景 | AS-IBE-1 |
| INV-2 | 评分表完整性 | 全填 / 有空格 / 缺 run 记录 | 全填才统计；否则非零退出 | AS-IBE-2 |
| INV-3 | 答案泄漏 | 输入含答案 / 不含 | 含答案判泄漏失败 | AS-IBE-3 |
| INV-4 | 已知漏问 | 修前 / 修后 | 修前 FAIL、修后 PASS | AS-IBE-4 |
| INV-5 | 事件顺序 | 单调 / 乱序 / 同版本 | 旧版本拒绝；同版本拒绝 | AS-JIE-3 |
| INV-6 | 事件重复 | 首次 / 重复 | 仅首次生效 | AS-JIE-3 |
| INV-7 | 处理失败 | 事务前失败 / 事务后失败 / 重启 | 回滚后重投恰好一次 | AS-JIE-4 |
| INV-8 | 影响面 | impact 覆盖 diff / 缺 / 多 | 缺/多均须报告 | AS-JIE-2 |
| INV-9 | 声明状态 | 已执行 / N/A / planned / 是+planned | 只有已执行算 verified | AS-TER-1 |
| INV-10 | 基准负载 | 0 行 / 100k / 100001 | 0 行合法；100k P95 达标；100001 拒绝 | AS-OE-1 / AS-CAP-1 |

## 活库勾选

| 探针 ID | 处置（已覆盖 AS-id / N/A+理由） |
|---------|----------------------------------|
| P-CLEAN-CTX | AS-JIE-4（重启后 context 清洁） |
| P-COUPLE-FAIL | AS-JIE-4（事务 + 重投耦合） |
| P-SCALE-LADDER | AS-OE-1（100k 阶梯） |
| P-AS-LAZY-CLASS | N/A: 本 change 无类层次惰性加载 |
