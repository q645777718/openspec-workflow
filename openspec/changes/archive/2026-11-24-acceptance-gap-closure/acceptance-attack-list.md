# 缺口攻击清单: acceptance-gap-closure

**产出者**: `testing-acceptance-adversary`（不得与本 change 样本作者同一产出身份）
**isolation**: `degraded` —— 本次 AS 与攻击清单由同一 agent 上下文产出；Phase 2 QC 由独立 new-context subagent 复核，Maker≠Checker 的独立证据以 QC 报告为准。
**关闭**: high → 补 AS 或改上游判据；low → 可推迟（触发条件）；未分级/未处理 = G2 fatal

| 攻击 ID | 描述 | 严重度 | 依据（清单行/活库） | 关闭动作（补 AS / 改判据 / 推迟+触发） |
|---------|------|--------|---------------------|----------------------------------------|
| ATK-1 | 盲测输入可能从答案里抄到期望 bucket | high | INV-3 / A6 | 补 AS-IBE-3 泄漏检查；输入只保留原始需求 |
| ATK-2 | runner 用静态格式校验冒充模型能力 | high | REQ-1 明确禁止 | 判据只认「评分表 + run 记录」；报告禁止写模型通过率来自格式校验 |
| ATK-3 | 重复投递用例只断言 handler 返回值 | high | INV-6 / QAS-1 | AS-JIE-3 断言 processed 行数与状态 |
| ATK-4 | 乱序用例靠 sleep 等时序 | high | C2 | AS-JIE-3 用条件等待；CI 扫描 `Thread.sleep` |
| ATK-5 | 重启用例只重启 listener，未覆盖 JVM 崩溃 | medium | INV-7 / A3 | 报告显式声明覆盖边界；触发条件 = 引入进程级恢复测试 |
| ATK-6 | CodeGraph impact 集缺失仍声称对账通过 | high | INV-8 | AS-JIE-2 报告 missing/extra；非空即 FAIL |
| ATK-7 | 100k 基准只报一个耗时，无分布 | high | INV-10 | AS-OE-1 要求样本数/分布/P95 |
| ATK-8 | 活文档仍保留「是」但无证据 | high | INV-9 | AS-TER-1 校验器矛盾判定 |
| ATK-9 | 归档勘误被当成「已修正归档原文」 | medium | OQ3 | 勘误文件声明归档不可变 |
| ATK-10 | 本机负载导致基准 flaky | low | A7 | 20 样本 + 阈值远大于实测；触发条件 = P95 接近阈值 |
