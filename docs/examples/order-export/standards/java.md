# Java Coding Standards — order-export 切片

**适用范围**: `com.example.order.export` 包及 Admin BFF 导出适配代码（样例）
**Owner**: engineering-backend-architect（样例）

> 下列规则用订单导出的真实类型/路径说明，不是通用空模板。

## 1. 分层与依赖方向

允许：`export.api` → `export.application` → `export.domain` → `export.infrastructure`。  
`OrderExportController` 不得直接依赖 `JdbcOrderExportRepository`；须经 `ExportOrdersUseCase`。  
禁止：`infrastructure` 依赖 `api`；禁止领域模型引用 Servlet API。

## 2. 命名

- 用例：`ExportOrdersUseCase`
- 命令：`ExportOrdersCommand`（含 `tenantId`、`filter`、`actorId`）
- CSV：`OrderCsvWriter`、`CsvFormulaEscaper`
- 权限：`OrderExportPermissions.EXPORT` / `EXPORT_PII`（字符串值 `order:export` / `order:export:pii`）
- 禁止缩写：`repo`、`mgr`、`svc` 不出现在公开类型名

## 3. 方法与类大小

- `OrderCsvWriter.writeAll` 仅编排游标循环；单方法 ≤40 行
- 行投影逻辑放 `OrderExportRowMapper`；超过 40 行拆「列选择」与「转义」
- `ExportOrdersUseCase` 类职责：鉴权 → 预检/信号量 → 流式写出 → 审计；禁止再塞筛选 DSL 解析

## 4. 复杂度

- `CsvFormulaEscaper.escape` 圈复杂度 ≤5（表驱动前缀集合）
- filter 白名单校验用数据驱动，避免深层 if/else 嵌套 >3

## 5. 错误处理与错误码

- 业务拒绝映射：`ExportRejectedException` → 403/413/429（由 `ExportExceptionHandler`）
- 禁止 `catch (Exception ex) { return; }` 吞掉写出中的 IO 错误
- 超时统一为 `ExportUpstreamTimeoutException` → 504；不得包装成 200 空文件

## 6. 日志与关联 ID

- 必带 MDC：`export_id`、`tenant_id`、`trace_id`
- 允许记：`row_count`、`filter_hash`、`pii_columns_included`
- 禁止记：手机号、地址全文、完整 Authorization 头
- 示例：`log.info("export_finished export_id={} rows={}", exportId, rows)`

## 7. 资源与流

- `Connection` / `ResultSet` / `ServletOutputStream` 必须 try-with-resources 或等价关闭
- 游标查询使用 `Statement.setFetchSize(1000)`；禁止 `findAll()` 装入 `List<Order>`
- 客户端断开时停止 `repository.fetchNext`（见 fault 测试 T-FAIL-02）

## 8. 公共接口文档

- `POST /api/orders/export` 在 OpenAPI 注明：流式、`X-Export-Schema: order-export-v1`、413/403/429
- `ExportOrdersCommand` 字段 Javadoc 写明「与列表同一 filter DSL」

## 9. 依赖与安全

- 允许：官方 JDBC 驱动、已有鉴权 SDK
- 禁止为导出引入「Excel 全功能」库（非目标：不做样式）
- CSV 手写或最小库；引入新 CSV 库须安全评审（公式注入）

## 10. 禁止项

- 禁止 `System.out` 打印导出行
- 禁止在前端组装全量订单后「假装」服务端导出（淘汰候选 C）
- 禁止静默截断到 100k 仍返回 200 成功
- 禁止共享可变的静态 `StringBuilder` 缓冲跨请求
- 禁止在导出 SQL 中拼接未经验证的原始 filter 字符串
