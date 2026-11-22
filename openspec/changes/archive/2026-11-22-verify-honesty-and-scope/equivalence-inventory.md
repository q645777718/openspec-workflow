# 等价类/组合清单: verify-honesty-and-scope

**产出者**: `testing-acceptance-author`（对抗者可增补行）  
**纪律**: 先本清单，后 `acceptance-samples.md`；每条样本须填「清单行 ID」。

| 行 ID | 维度 | 等价分区 / 组合 | 期望行为要点 | 覆盖（AS-id / 推迟+触发） |
|-------|------|-----------------|--------------|---------------------------|
| INV-1 | 汇总行状态组合 | 全 PASS | 三分计通过>0、失败=0、跳过=0；退出 0 | G-VH-R1-1 |
| INV-2 | 汇总行状态组合 | 含 SKIP、无 FAIL | 跳过>0；跳过**不计**通过；退出 0 | G-VH-R1-1 |
| INV-3 | 汇总行状态组合 | 含 FAIL（可兼有 SKIP） | 失败>0；退出 ≠0 | B-VH-R1-1 |
| INV-4 | 汇总「通过」公式 | SKIP 被误计入通过 | **禁止**；必失败样本 | B-VH-R1-1 |
| INV-5 | 清单一致性 | all 检查名集 = selftest 检查名集 | 差集为空 | G-VH-R2-1 |
| INV-6 | 量具自证 · 好 | 合成好样本 | 全 PASS | G-VH-R2-1 |
| INV-7 | 量具自证 · 坏 | 已知坏在预期检查 | 仅/至少该检查 FAIL | B-VH-R2-1 |
| INV-8 | 必需证据 | 证据角色文件存在 | 相关检查可 PASS（其它条件满足时） | G-VH-R3-1 |
| INV-9 | 必需证据 | 必需证据缺失 | 对应检查 FAIL（非 SKIP）；业务门禁否 | B-VH-R3-1 |
| INV-10 | G3 哈希成员 | 声明 = 规约+契约+落地+证据；不含台账 | 复算成员与声明一致 | G-VH-R4-1 |
| INV-11 | G3 哈希成员 | 台账仍为唯一/唯一静态成员 | **禁止**；配置/复算 FAIL | B-VH-R4-1 |
| INV-12 | G3 哈希稳定性 | 仅改进度/Confusions | baseline 哈希不变 | G-VH-R5-1 |
| INV-13 | G3 哈希稳定性 | 改证据或规约（其它不变） | baseline 哈希变 | B-VH-R5-1（种「应变却不变」） |
| INV-14 | `--change` | 未传 | 全活动 change；B 坏 ⇒ 总 FAIL | G-VH-R6-1（全扫侧） |
| INV-15 | `--change` | 传入 A，B 被污染 | 只查 A；A 不因 B FAIL | G-VH-R6-1 |
| INV-16 | `--change` | 过滤未接到消费者 | 隔离失败 ⇒ FAIL | B-VH-R6-1 |
| INV-17 | 双结论 | 两段均无 FAIL | 两段文案存在；退出 0 | G-VH-R7-1 |
| INV-18 | 双结论 | 任一段含 FAIL | 退出 ≠0 | B-VH-R7-1 |
| INV-19 | 双结论 | 缺一段文案 | 形状 FAIL | B-VH-R7-1 |
| INV-20 | 门禁范围 | 本轮仅 G3 | G4/G5 paths 不在本 change 交付 | 推迟：下次改该门禁覆盖集 |

## 活库勾选

> 对照 `docs/testing/missed-test-probes.md`。

| 探针 ID | 处置（已覆盖 AS-id / N/A+理由） |
|---------|----------------------------------|
| P-CLEAN-CTX | N/A —— 无会话态/多窗口业务运行时；量具夹具为进程内临时目录 |
| P-COUPLE-FAIL | N/A —— 无跨存储/中间件双链路业务声明 |
| P-SCALE-LADDER | N/A —— 未声明容量/并发 N |
| P-AS-LAZY-CLASS | 已覆盖 —— 清单 INV 多分区 + 每新增 VM 行成对 G/B（见 acceptance-samples）；非「每边界类仅 1 条」敷衍 |
