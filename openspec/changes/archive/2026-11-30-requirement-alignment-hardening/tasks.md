# Tasks: requirement-alignment-hardening

| ID | 任务 | 依赖 | 状态 |
|---|---|---|---|
| T01 | 访谈状态机 + question/assumption ledger | — | done |
| T02 | 独立需求对抗 findings 与回流 | T01 | done |
| T03 | 共同理解 + 基线 + 真实确认 | T01 | done |
| T04 | G0 DoR 入口强制 + 四入口负样本 | T01,T02,T03 | done |
| T05 | 需求变更影响与失效链 | T03 | done |
| T06 | 需求知识上下文继承 | T03 | done |
| T07 | 12 场景 + A/B 框架 | T04 | partial（场景测试；A/B 未跑） |
| T08 | A01–A12 回归 + 独立验收 | T07 | pending |
| T09 | RA08 findings 全量入 store/哈希 + RA14 外部密钥 HMAC 签名 | T02,T03 | done |
| T10 | RA15 新全链 E2E（访谈→签名基线→设计→开发→测试→知识更新） | T09 | done |
