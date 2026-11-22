# Java Review Checklist — order-export

**适用范围**: 对照 `standards/java.md`（本样例）审查导出切片 PR
**Owner**: engineering-code-reviewer（样例）

| 检查项 | 看什么 | 阻断？ | 证据 |
|--------|--------|--------|------|
| 命名 | 是否出现 `ExportOrdersUseCase` / `CsvFormulaEscaper` 等约定名；有无 `repo`/`svc` 公开类型 | 是 | PR diff 包 `com.example.order.export`；对照 standards §2 |
| 边界 | filter 白名单、100k 门禁、租户谓词是否在写首字节前或流中强制；有无 `findAll` | 是 | T-FILTER-01、T-CAP-02 绿；代码无 `findAll()` |
| 错误 | 403/413/429/504 映射是否完整；有无 catch-all 返回 200 空 CSV | 是 | T-PII-03、T-CAP-02、T-FAIL-01；`ExportExceptionHandler` diff |
| 资源 | 游标/`ResultSet`/输出流是否关闭；断开是否停 fetch | 是 | T-FAIL-02；`OrderCsvWriter` try-with-resources |
| 日志 | 是否带 `export_id`；是否打印 phone/address | 否 | 抽检日志样例或 log 语句 diff；禁止项扫描 |
| 测试 | 高风险负样本是否齐全：越权、PII、注入、超额、并发 | 是 | coverage-matrix 中 T-FILTER-01、T-PII-02、T-INJECT-01、T-CAP-02、T-CONC-01 |
| 可读性 | `writeAll` 是否过长；转义是否表驱动 | 否 | 方法行数目测或 `cloc`；对照 standards §3–4 |
