# 缺口攻击清单：architecture-fitness-gates

**产出者**: Phase 1（`testing-acceptance-adversary`；本轮由架构师代填并经 G2 独立复核）  
**Maker≠Checker**: 质检报告须独立复核高严重度项。

| # | 攻击 | 严重度 | 角色 | 结果 | 关闭方式 | 落到 AS |
|---|------|--------|------|------|----------|---------|
| ATK-1 | 高优 QAS 写「人工对照」冒充 fitness | high | adversary | 覆盖 | 解析禁人工措辞 + B-AF-R1-1 | AF-R1-1 |
| ATK-2 | CodeGraph 不可用时静默跳过 Seam | high | adversary | 覆盖 | D1 兜底必有输出；双无 advisory/strict | AF-R2-1 |
| ATK-3 | 有触发却整表 N/A 掩盖义务 | high | adversary | 覆盖 | D5 + 非法 N/A 负样本 | AF-R2-1 |
| ATK-4 | 只链 ADR 文件名、无 Consequences/Revisit | high | adversary | 覆盖 | §4 节核对 + B-AF-R3-1 | AF-R3-1 |
| ATK-5 | 难回退决策无 ADR 却被忽略 | medium | adversary | 覆盖 | check_architecture D4 advisory/strict | AF-R3-1 |
| ATK-6 | 实现检查但不进命令表 / ALL_CHECKS | high | adversary | 覆盖 | T02 + commands 差集 | AF-R4-1 |
| ATK-7 | 默认 fatal 误伤全仓旧 change | high | adversary | 覆盖 | ADVISORY_CHECKS + soft 夹具 | AF-R4-1 |
| ATK-8 | 审查轴不引用适应度且无 N/A | high | adversary | 覆盖 | review 模板纪律 + AF-R5-1 | AF-R5-1 |
| ATK-9 | 未授权却伪称运行时副本已同步 | high | adversary | 覆盖 | DoD 降级条 + 死文档声明 | DoD |
| ATK-10 | 把 Change C 或 fatal gate-id 塞进范围 | high | adversary | 覆盖 | Non-Goals + proposal 左集合 | proposal |
| ATK-11 | 空输出/占位冒充兜底证据 | medium | adversary | 覆盖 | 要求非空实际输出 | AF-R2-1 |
| ATK-12 | 宣称整表 constituent N/A 掩盖可执行语义 | medium | adversary | 覆盖 | 逐层填表 | depth |

## 分级与关闭合法性

- 全部 ATK 均有严重度 ∈ {high, medium, low} 与关闭方式。
- 无「未关闭」开放攻击。
