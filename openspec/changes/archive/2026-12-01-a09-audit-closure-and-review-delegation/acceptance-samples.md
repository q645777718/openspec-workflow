# Acceptance Samples: a09-audit-closure-and-review-delegation

| 判据 | 层 | VERIFY | 正常路径 | 边界/异常 |
|------|----|--------|----------|-----------|
| A09-1 | L3 | `decision_ctl verify` | 带 key true | 缺签名 NE |
| A09-2 | L2 | unittest | challenge 一致 | 错 challenge 拒绝 |
| A09-3 | L3 | `verify.py archive` | PASS | 哈希不符 FAIL |
| A09-4 | L3 | decision + report | delegated 字段齐全 | 缺字段报告不成立 |
| A09-5 | L3 | overlay hash | 旧文件未改 | 哈希不符 FAIL |

## REQ ↔ AS 映射

| REQ-ID | AS 判据 ID |
|--------|------------|
| REQ-1 | A09-1 |
| REQ-2 | A09-2 |
| REQ-3 | A09-3 |
| REQ-4 | A09-4 |
| REQ-5 | A09-5 |

## Failure ↔ AS 映射

| 失败模式 | AS |
|----------|----|
| 未签名 | A09-1 |
| challenge 不符 | A09-2 |
| 归档哈希漂移 | A09-3 |
