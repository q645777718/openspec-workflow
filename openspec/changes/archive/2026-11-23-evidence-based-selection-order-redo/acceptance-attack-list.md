# Acceptance Attack List: evidence-based-selection-order-redo

**作者角色**: testing-acceptance-adversary（本轮 isolation=degraded，由主会话代填并声明）

| ATK | 攻击 | 严重度 | 角色 | 关闭 | 落到 |
|-----|------|--------|------|------|------|
| ATK-1 | 只注册子命令不写函数 | high | adversary | 覆盖 | ESO-R5 + import 冒烟 |
| ATK-2 | §0 有表但退出条件空 | high | adversary | 覆盖 | ESO-R1 |
| ATK-3 | 外查摘录无「改变」 | high | adversary | 覆盖 | ESO-R3 / AS-EXT-B |
| ATK-4 | 候选全外部中间件 | high | adversary | 覆盖 | ESO-R2/R6 |
| ATK-5 | 新开独立选型手册 | medium | adversary | 覆盖 | Non-Goals |
| ATK-6 | N/A 省略沿用句 | medium | adversary | 覆盖 | REQ-NA |
| ATK-7 | Spike 未验证且 Kill=无 | medium | adversary | 覆盖 | ESO-R4 |
| ATK-8 | 把 advisory 当 fatal 挡 G2 | low | adversary | 接受 | AGENTS 分级 |
