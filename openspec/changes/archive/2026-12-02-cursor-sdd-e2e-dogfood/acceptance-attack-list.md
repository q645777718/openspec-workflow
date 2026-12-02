# 缺口攻击清单: cursor-sdd-e2e-dogfood

**产出者**: `testing-acceptance-adversary`
**关闭**: high → 补 AS 或改上游判据；low → 可推迟（触发条件）；未分级/未处理 = G2 fatal

| 攻击 ID | 描述 | 严重度 | 依据（清单行/活库） | 关闭动作（补 AS / 改判据 / 推迟+触发） |
|---------|------|--------|---------------------|----------------------------------------|
| ATK-1 | 未批决策仍把阶段入口当通过 | high | INV-4 | 关闭：AS-H1-2 要求未批 FAIL |
| ATK-2 | 用无哈希 L3 答复冒充批准 | high | INV-4 | 关闭：AS-H1-1 拒绝无绑定答复 |
| ATK-3 | 基线哈希前进后继续用旧批准 | high | INV-9 | 关闭：AS-H1-3 |
| ATK-4 | 把 Cursor H1 写成已弹窗 | high | INV-5 | 关闭：AS-HOST-1 |
| ATK-5 | 只有结论没有命令输出 | high | INV-1 | 关闭：AS-E2E-1 |
| ATK-6 | 用「每类 1 条」冒充边界完备 | high | P-AS-LAZY-CLASS | 关闭：活库勾选 + 清单分区 |
| ATK-7 | 本轮偷偷改主线却称狗粮 | low | INV 范围 | 推迟：触发条件 = 出现主线实现 diff 时升 high 并停住 |
