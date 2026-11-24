# ADR-0001: order-export-dogfood 采用同步流式 CSV

- **Status**: accepted
- **Date**: 2026-11-22
- **Deciders**: PM + 架构师（样例会话）
- **Change**: order-export-dogfood

## Context

运营需要在订单列表筛选后导出 CSV。成功标准为 ≤100_000 行且 P95 ≤30s；必须服务端强制租户隔离与 PII 字段权限；非目标包括 Excel 样式、定时导出、跨租户。候选见 `../selection-matrix.md`：A 同步流式、B 后台任务、C 前端导出。

## Decision

采用 **候选 A：同步流式 CSV**（`POST /api/orders/export` 直接 chunked 写出）。

## Consequences

- **正向**: 无任务表、无对象存储、权限一次执行、运维面小；与 100k/30s 目标匹配（spike 18.4s）。
- **负向**: 受网关/请求超时限制；不适合定时或超大导出（已列非目标）。
- **义务**: 超额必须 413 拒绝；并发信号量；公式注入转义；审计不落 PII 正文。

## Alternatives considered

- **B 后台任务**: 加权分更低（运维复杂）；当 A1 失败或需求突破 100k/定时时再启用。
- **C 前端导出**: 触发 Kill criteria（PII/鉴权与容量）。

## Revisit Triggers

- 压测无法稳定满足 100k ≤30s（假设 A1 失败）
- 产品要求定时导出或单次 >100k 必须成功
- 单租户持续并发导出需求 ≫5 且 429 不可接受
