# Coverage Matrix: order-export

**Change**: `order-export`（样例）
**Owner**: testing-integration（样例）
**落点提示**: 真实 change 进 G3 时复制到 `evidence/coverage-matrix.md`。

本样例无运行代码；证据列为形状示例，状态统一 planned；真实 change 必须替换为已执行命令+输出。

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| REQ-FILTER | 与列表同一 filter 的结果集 | 负：篡改 filter 加入他租户 id ⇒ 0 行且 200 或 403（按实现）；不得出现他租户订单号 | T-FILTER-01 | L2 | （示例）`./mvnw -q -Dtest=OrderExportFilterTest#rejectsForeignTenantInFilter test` → `Tests run: 1, Failures: 0` | planned |
| REQ-FILTER | 空筛选但租户内有数据 | 边界：空 filter ⇒ 导出该租户全量直至门禁 | T-FILTER-02 | L2 | （示例）同上类 `#exportsAllWithinTenantWhenFilterEmpty` → `OK` | planned |
| REQ-FIELD | 固定列集 v1 | 负：响应不得含未声明列 `internal_cost` | T-FIELD-01 | L1 | （示例）`./mvnw -q -Dtest=CsvSchemaTest#onlyDeclaredColumns test` → `OK` | planned |
| REQ-ENCODE | UTF-8 BOM + CSV | 边界：首三字节 EF BB BF | T-ENC-01 | L1 | （示例）`python3 -c "print(open('/tmp/out.csv','rb').read()[:3])"` → `b'\xef\xbb\xbf'` | planned |
| REQ-ENCODE | 公式注入转义 | 负：单元格以 = + - @ 开头须加前缀转义（禁止原样写出可执行公式） | T-INJECT-01 | L1 | （示例）`./mvnw -q -Dtest=CsvEscapeTest#formulaInjectionPrefixed test` → `OK`；夹具商品名 `=1+1` | planned |
| REQ-PII | 有 `order:export:pii` | 正：列头含 phone,address 且值为明文夹具 | T-PII-01 | L2 | （示例）`./mvnw -q -Dtest=OrderExportAuthTest#piiRoleIncludesColumns test` → `OK` | planned |
| REQ-PII | 无 PII 权限 | 负：列头与正文均无 phone/address 明文 | T-PII-02 | L2 | （示例）`#nonPiiRoleOmitsColumns` → `OK`；再对导出文件表头检索确认无 `phone` | planned |
| REQ-PII | 无导出权限 | 负：403，无 CSV 正文 | T-PII-03 | L2 | （示例）`#noExportPermissionReturns403` → `OK` | planned |
| REQ-CAP | ≤100k 成功 | 正：100000 行数据 + 表头 | T-CAP-01 | L3 | （示例）`time curl -sS -o /tmp/out.csv -H "Authorization: Bearer $TOK" -H 'Content-Type: application/json' -d @filter-100k.json "$BASE/api/orders/export"` → `real 0m18.4s`；`wc -l /tmp/out.csv` → `100001` | planned |
| REQ-CAP | >100k | 负：413，文件不完整或不存在；不得静默 100k 截断当成功 | T-CAP-02 | L2 | （示例）`./mvnw -q -Dtest=OrderExportLimitTest#rejectsOverCap test` → `Tests run: 1, Failures: 0`；HTTP 413 | planned |
| REQ-FAIL | 副本超时 | 负：504/503，审计 status=aborted | T-FAIL-01 | L2 | （示例）`./mvnw -q -Dtest=OrderExportFaultTest#replicaTimeoutMapped test` → `OK` | planned |
| REQ-FAIL | 客户端断开 | 负：服务端停止拉取；审计 aborted | T-FAIL-02 | L2 | （示例）`#clientAbortStopsFetch` → `OK` | planned |
| REQ-CONC | 第 6 个并发 | 负：429 | T-CONC-01 | L1 | （示例）`./mvnw -q -Dtest=ExportSemaphoreTest#sixthBlocked test` → `OK` | planned |
| REQ-AUDIT | 成功导出 | 正：审计含 tenant、actor、row_count、pii_columns_included、filter_hash | T-AUDIT-01 | L2 | （示例）`./mvnw -q -Dtest=ExportAuditTest#recordsSuccess test` → `OK` | planned |
| REQ-AUDIT | 403/413 | 负：仍记拒绝原因；无 PII 正文入审计 | T-AUDIT-02 | L2 | （示例）`#recordsRejectionWithoutPiiBody` → `OK` | planned |
