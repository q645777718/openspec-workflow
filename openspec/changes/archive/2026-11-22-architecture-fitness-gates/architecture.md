# Architecture: architecture-fitness-gates

## 1. 概览

规则集量具增强：适应度四节产物 + 校验器检查 + 规则/配置接线。无新进程拓扑、无业务持久化、无跨服务 RPC。

```text
architecture-fitness.md（四节）
        │
        └─► check_architecture_fitness ──► Report（advisory / --strict）
                ▲
design.md §2/§4 ──┘
docs/adr/*（被引用）──┘
review-report Architecture & Risk ──► 引用或 N/A+理由
```

## 2. Seams

| Seam | 说明 | 本 change |
|------|------|-----------|
| S-FitTpl | 模板四节 ↔ 解析器 | 新增 |
| S-FitCli | CLI ↔ ALL_CHECKS / ADVISORY_CHECKS | 新增子命令 |
| S-SeamEv | Seam 行 ↔ CodeGraph/兜底输出 | D1 降级路径 |
| S-AdrRef | fitness §4 ↔ ADR 文件 | Consequences/Revisit |
| S-Review | 审查轴 ↔ fitness 证据 | 模板纪律 |

证据权威：`architecture-fitness.md` §3。

## 3. 失败模式

| 失败 | 行为 |
|------|------|
| 无适应度文件 | 非 strict：PASS + ADVISORY；strict：FAIL（活动 change 应有时） |
| 高优 QAS 无命令/频率或人工对照 | 同上 |
| Seam 双无（无 CodeGraph 且无兜底输出） | 同上 |
| 被引用 ADR 缺 Consequences/Revisit | 同上 |
| 非法整表 N/A | 同上 |
| 难回退决策缺 ADR | architecture 检查 advisory/strict（D4） |

## 4. 安全与运维

- 无网络密钥、无 PII。
- 可观测：检查名 `architecture-fitness` + ADVISORY 行。
- 回滚：移除检查注册与模板字段（规则层须同回滚）。
- 运行时副本：未授权 ⇒ 死文档声明（D6）。
