# Architecture: order-export-dogfood

**Change**: `order-export-dogfood`
**Owner**: engineering-software-architect
**范围权威**: clarify 方向锚 + selection-matrix（候选 A）+ ADR-0001

## 1. Context / Container（C4）

运营浏览器 → **Order Admin BFF** → **Export API**（同步流式）→ **Order Read Replica**；鉴权经 **IdP / Policy**；审计写 **Audit DB**。无对象存储、无导出 Worker（选型 A）。

```text
[运营] → [Admin Web] → [Export API (stream CSV)] → [Order Read Replica]
                              ↓
                         [Audit DB]
                              ↑
                         [IdP / Policy]
```

## 2. 关键路径时序

主成功路径：

```text
运营 → Admin Web: 点击导出（携带当前 filter）
Admin Web → Export API: POST /api/orders/export { filter, tenant }
Export API → Policy: 校验 order:export (+ optional order:export:pii)
Export API → Replica: 游标查询（tenant_id + filter），batch fetch
Export API → 运营: Transfer-Encoding chunked text/csv（含 BOM）
Export API → Audit DB: 异步写 ExportAuditLog（谁/筛选摘要/行数/是否含PII列）
```

失败路径（超额）：计数预检或流中累计 >100_000 → 中止正文 → `413` + 可行动提示「缩小筛选」。  
失败路径（无导出权）：`403`；不写 CSV 正文。

## 3. 数据所有权与一致性边界

- **写权威**：订单主数据属 Order Service；导出只读副本，不写订单。
- **审计**：ExportAuditLog 属导出边界，Export API 为写权威。
- **一致性**：允许副本延迟 ≤2s（假设 A5）；导出与列表之间允许短暂可见性差，错误文案可提示延迟。
- **禁止**：导出路径双写订单；跨租户 union 查询。

## 4. 失败模式与降级

| 失败 | 检测 | 行为 | 用户可见 | 恢复 |
|------|------|------|----------|------|
| 超过 100k 行 | 预计数或流中计数 | 拒绝/中止，不截断冒充完整 | 413 + 缩小筛选 | 用户改筛选 |
| 无导出权限 | Policy 拒绝 | 不开始流 | 403 | 申请权限 |
| 无 PII 权限 | Policy 部分允许 | 默认列集继续（200）；显式请求 PII 列则 403 | 200 列头无 phone/address；或 403 | 申请 pii 权 |
| 副本超时/慢查询 | 语句超时 | 取消游标，504/503 | 稍后重试 | SRE 查索引（A1） |
| 客户端断开 | 写响应失败 | 停止拉取，记审计 aborted | 浏览器下载失败 | 用户重试 |
| 租户并发 >5 | 信号量 | 429 | 提示稍后 | 等待槽位 |

无静默截断：要么完整成功，要么明确失败。

## 5. 安全：信任边界、STRIDE、数据分级、PII/保留/驻留

- **信任边界**: 浏览器不可信；租户与字段 ACL 仅在 Export API 强制；副本账号只读且按租户行级过滤。
- **STRIDE**:
  - Spoofing: 会话/令牌校验
  - Tampering: filter 服务端解析白名单，防注入
  - Repudiation: ExportAuditLog
  - Info disclosure: PII 列门控；禁止 C 类前端全量拼装
  - DoS: 行数上限 + 并发信号量
  - Elevation: 权限码拆分 `order:export` / `order:export:pii`
- **数据分级**: 订单金额/状态=内部；手机号/地址=机密 PII
- **PII/保留/驻留**: PII 仅瞬时经响应流离开；服务端不落导出文件；审计保留筛选摘要与行数，不保留 PII 正文；驻留与主站同区

## 6. 容量与性能预算

- 单次 ≤100_000 数据行（另加 1 表头行）
- P95 端到端 ≤30s（含网络）
- 批大小 1_000 行/fetch；单租户 inflight ≤5
- Worker/线程：流式写出时占用 1 请求线程直至结束；池大小按峰值 5×租户数估算（样例环境按 50 线程预留）
- 过载：429/413，不做无限排队

## 7. 可观测性：日志/指标/追踪/关联 ID、SLI/SLO、告警、runbook

- **日志/指标/追踪/关联 ID**: `export_id` / `trace_id` 贯穿；指标 `export_duration_ms`、`export_rows`、`export_inflight`、`export_reject_total{reason}`
- **SLI/SLO**: SLI=成功导出 P95 延迟；SLO=在行数≤100k 时 P95≤30s；可用性 SLO=成功或明确 4xx ≥99%（5xx 单独算）
- **告警**: P95>30s 持续 15m；5xx 比率>1%；inflight 贴顶
- **runbook**: 样例级说明见本文件 §4；正式项目另挂 oncall runbook（本样例无独立 runbook 文件）

## 8. API/事件生命周期：版本、弃用、schema 演进

- API：`POST /api/orders/export`；响应 `text/csv; charset=utf-8`
- CSV 列集版本：响应头 `X-Export-Schema: order-export-v1`；新增列只追加在尾部；删除列需大版本 + 公告
- 无独立事件总线（选型 A 无导出完成事件）；若日后续接 B，新增 `export.completed` 事件，不改 v1 CSV 语义
- 弃用：旧列废弃至少保留 90 天（样例政策）

## 9. 迁移/回填/回滚

- **迁移**: 无存量导出任务表；上线仅为新 API + 权限码配置
- **回填**: 不适用（无历史导出文件需迁移）；理由：同步流式不持久化文件
- **回滚**: 关闭功能开关 `order-export.enabled`；权限码保留无害；无数据回滚步骤

## 10. 证据链接（spike、benchmark、CodeGraph）

| 证据类型 | 链接或命令 | 结论摘要 |
|----------|------------|----------|
| spike | selection-matrix §6；coverage REQ-CAP/REQ-PII | A 满足 100k/权限省略 |
| benchmark | 样例命令：`time curl -o /tmp/out.csv -H "Authorization: Bearer $TOKEN" -d @filter.json https://admin/api/orders/export` → 模拟输出 `real 0m18.4s`；`wc -l /tmp/out.csv` → `100001` | 达成功标准（夹具） |
| CodeGraph | 本样例无真实代码仓索引；正式项目在 Phase 1 对 Export API 调用图跑 `codegraph-impact` | N/A（样例无代码）+ 理由：docs/examples 不附引擎索引 |
