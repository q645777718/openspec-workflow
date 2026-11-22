# 可证伪证据：ADC 跨能力交互形状（delivery-chain）

命令：`python3 scripts/verify.py delivery-chain`

## B（种红）

去掉活动拆解全部 `IX*` 数据行且不勾选「无跨能力联动」：

```
❌ delivery-chain: FAIL
ERROR: 活动拆解 cross-capability-interaction-probe 跨能力交互形状不成立
WHY: 无 IX 数据行，且未勾选「无跨能力联动」并写非空理由
FIX: 补 IX 数据行（WHEN→THEN），或勾选「无跨能力联动」并写理由
```

## G（回滚后）

```
✅ delivery-chain: PASS
活动拆解 cross-capability-interaction-probe 跨能力交互形状: OK (交互行 IX1, IX2)
```

时间：2026-11-16
