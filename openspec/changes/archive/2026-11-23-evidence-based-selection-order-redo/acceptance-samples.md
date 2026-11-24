# Acceptance Samples: evidence-based-selection-order-redo

| AS-id | 对应 | 输入 | 预期 | 边界类 |
|-------|------|------|------|--------|
| AS-SO | ESO-R1 | §0 四行齐 | PASS | 正常 |
| AS-SO-B | ESO-R1 | 删 §0 | FAIL(strict) | 缺节 |
| AS-EXT | ESO-R3 | 未触发: 本地足够 | PASS | 正常 |
| AS-EXT-B | ESO-R3 | https 外链无「改变」 | FAIL | 非法外查 |
| AS-LOCAL | ESO-R2/R6 | 含最小扩展 | PASS | 正常 |
| AS-LOCAL-B | ESO-R2/R6 | 仅 Kafka/Redis | selection FAIL | 无本地基线 |
| AS-SPIKE | ESO-R4 | Spike 已验证 | PASS | 正常 |
| AS-NA | REQ-NA | N/A 含沿用句 | PASS | N/A 出口 |
