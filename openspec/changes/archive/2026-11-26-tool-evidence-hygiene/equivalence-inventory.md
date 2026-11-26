# 等价类/组合清单: tool-evidence-hygiene

**产出者**: `testing-acceptance-author`
**纪律**: 先本清单，后 `acceptance-samples.md`；每条样本须填「清单行 ID」。

| 行 ID | 维度 | 等价分区 / 组合 | 期望行为要点 | 覆盖（AS-id / 推迟+触发） |
|-------|------|-----------------|--------------|---------------------------|
| INV-1 | 权威落点完整性 | 三节全在 / 缺一 / 全缺 | 全在且可解析；缺一即校验失败 | AS-TEH-1 |
| INV-2 | 职责切分 | 决策/操作/术语各归其位 / 互相复制 | 各归其位；复制即质检不成立 | AS-TEH-2 |
| INV-3 | core 挂载 | 三锚点 / 缺锚点 / 重复锚点 | 三锚点唯一且校验 PASS | AS-TEH-3 |
| INV-4 | 派生副本 | revision 一致且字节一致 / 标记漂移 / 两份不一致 | 一致才成立 | AS-TEH-4 |
| INV-5 | 门禁影响 | 无新增 gate-id / 新增 gate-id | 无新增；新增即违反 R4 | AS-TEH-5 |
| INV-6 | Aborted 处置 | 单次短重试后换路径 / 空等 / 连环重试 | 单次短重试；空等与连环重试禁止 | AS-TEH-6 |

## 活库勾选

> 对照目标项目 `docs/testing/missed-test-probes.md`。

| 探针 ID | 处置（已覆盖 AS-id / N/A+理由） |
|---------|----------------------------------|
| P-AS-LAZY-CLASS | 已覆盖：AS-TEH-1..6 逐类给出样本，未以「每类 1 条」冒充完备 |
| P-CLEAN-CTX | N/A：无会话/缓存状态 |
| P-COUPLE-FAIL | 已覆盖：AS-TEH-4 校验派生副本耦合链 |
| P-SCALE-LADDER | N/A：规则文本体量不随调用量变化 |
