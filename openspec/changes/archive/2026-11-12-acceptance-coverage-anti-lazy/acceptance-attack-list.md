# 缺口攻击清单（验收对抗者视角 · 本 change 自举）

**产出角色**: `testing-acceptance-adversary`（与样本作者分离）

| 攻击 ID | 描述 | 严重度 | 依据 | 关闭动作 |
|---------|------|--------|------|----------|
| ATK-1 | 仅扩边界类不建完备度流程仍可每类 1 条过门 | high（对外契约/规则契约破坏） | INV-5 / P-AS-LAZY-CLASS | 已补：acceptance-coverage-completeness + G2 四 fatal |
| ATK-2 | 对抗者与样本作者兼任 | high（权限/职责隔离破坏 · 类比 Maker=Checker） | INV-2 | 已补：专家分离 + verify 清单含 adversary |
| ATK-3 | 活库空壳绕过勾选 | low | INV-1 / 活库 R4 | 推迟：业务仓首建登记模板已给；触发=下一次业务 change 使用 AS |
| ATK-4 | 密度不足被忽略 | low | INV-5 | 已记录 advisory 密度对照于 workpad |

## 关闭核对

- high：ATK-1、ATK-2 已关闭（补规则/产物）
- low：ATK-3 推迟+触发；ATK-4 已记录
- 无未分级/未处理项
