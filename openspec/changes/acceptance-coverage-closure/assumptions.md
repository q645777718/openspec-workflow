# Assumptions: acceptance-coverage-closure

| id | 假设 | 依据 | 影响 | 验证 | Owner | 状态 | 到期 |
|---|---|---|---|---|---|---|---|
| A1 | 历史 Matrix-only change 默认不强制阻断 done（opt-in） | 用户定案 Q1 | 完成入口行为 | clarify Q1/D1；S7 | product-manager | validated | 2026-12-10 |
| A2 | 夹具/库内脚本可代表正式入口机械链；原生弹窗另列未测 | 用户：宿主账单未测 | 证据边界 | S7 host_billing=NOT_EVALUATED | engineering-backend-architect | validated | 2026-12-10 |
| A3 | 第一项 ledger 恢复失败不阻塞本项独立夹具 | 用户基线指令 | 范围 | Confusions 单列遗留 | product-manager | validated | 2026-12-10 |
