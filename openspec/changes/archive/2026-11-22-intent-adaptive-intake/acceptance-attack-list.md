# 缺口攻击清单：intent-adaptive-intake

**产出者**: Phase 1（`testing-acceptance-adversary`；本轮由架构师代填并经 G2 独立复核）  
**Maker≠Checker**: 质检报告须独立复核高严重度项。

| # | 攻击 | 严重度 | 角色 | 结果 | 关闭方式 | 落到 AS |
|---|------|--------|------|------|----------|---------|
| ATK-1 | 只加模板不加 intake 检查 ⇒ 画像形同虚设 | high | adversary | 覆盖 | T02 + G-IA-R1-1 | IA-R1-1 |
| ATK-2 | G2/G3 共用一文件 ⇒ Phase 3 废 G2 | high | adversary | 覆盖 | 分文件纪律 + config 注释 | IA-R2-1 |
| ATK-3 | 默认 fatal 误伤全仓旧 change | high | adversary | 覆盖 | ADVISORY_CHECKS + soft 夹具 | IA-R3-1 |
| ATK-4 | 命令表漏行 ⇒ 判据不可达 | high | adversary | 覆盖 | T03 + commands | IA-R3-1 |
| ATK-5 | 有 REQ↔AS 映射但 trace 不引 AS ⇒ 孤儿 | medium | adversary | 覆盖 | check_trace 孤儿检测 | IA-R2-1 |
| ATK-6 | 报告「返工模式」写在括号同行导致不可解析 | medium | adversary | 覆盖 | A-T00 裸字段 + selftest | IA-R4-1 |
| ATK-7 | 宣称整表 constituent N/A 掩盖可执行语义 | medium | adversary | 覆盖 | 逐层填表（AA5） | DoD / depth |
| ATK-8 | 未授权却伪称运行时副本已同步 | high | adversary | 覆盖 | DoD 降级条 + 死文档声明 | DoD |
| ATK-9 | 只跑 intake 不跑 selftest 假完成 | medium | adversary | 覆盖 | T04 DoD selftest 绿 | IA-R5-1 |
| ATK-10 | 把 Change B/C 塞进本 change 范围膨胀 | high | adversary | 覆盖 | Non-Goals + proposal 左集合 | proposal |

## 分级与关闭合法性

- 全部 ATK 均有严重度 ∈ {high, medium, low} 与关闭方式。
- 无「未关闭」开放攻击。
