# Architecture: intent-adaptive-intake

## 1. 概览

规则集增强 + 校验器扩展。无新进程拓扑、无跨服务 seam、无持久化。

```text
clarify.md（画像+REQ）
        │
        ├─► check_intake  ──► Report（advisory / --strict）
        │
requirement-trace.md（G2） / evidence/requirement-trace.md（G3）
        │
        └─► check_trace  ──► Report（advisory / --strict）
```

## 2. Seams

| Seam | 说明 | 本 change |
|------|------|-----------|
| CLI ↔ 检查函数 | `intake`/`trace` 子命令 | 新增，形状同既有检查 |
| 模板 ↔ 解析器 | markdown 表字段 | 约定节标题与列数 |
| 规则层 ↔ 命令表 | WORKFLOW / AGENTS / config | 声明接线，无运行时 RPC |

> **整表 N/A（跨模块业务 seam）**：无目标业务系统模块边界变更；结构影响面证据 **N/A + 理由**（纯规则集/量具）。

## 3. 失败模式

| 失败 | 行为 |
|------|------|
| 无活动 clarify | intake SKIP |
| 画像非法/缺 REQ/必答维 Missing 无处置 | 非 strict：PASS + ADVISORY；strict：FAIL |
| 无 trace 文件 | trace SKIP |
| REQ 未覆盖 / G2·G3 列空 / 孤儿 AS | 同上 advisory/strict |

## 4. 安全与运维

- 无网络、无密钥、无 PII 处理。
- 可观测：检查名 `intake`/`trace` + ADVISORY 行文案。
- 回滚：移除检查注册与模板字段（规则层须同回滚）。
