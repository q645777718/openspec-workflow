# Coverage Matrix: architecture-fitness-gates

**Change**: `architecture-fitness-gates`
**Owner**: testing-integration

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| REQ-FIT | 独立命令+频率 | 正：architecture / commands / selftest / rg | T-FIT-01 | L1 | `python3 scripts/verify.py architecture --change architecture-fitness-gates` → PASS=1（evidence/architecture/architecture-out.txt） | passing |
| REQ-FIT | 假证据 | 负：print 占位 + `--strict` ⇒ FAIL | T-FIT-02 | L1 | selftest「print 占位证据 → architecture-fitness strict FAIL」 | passing |
| REQ-SEAM | 真实兜底 | 正：architecture/rg + evidence 落盘 | T-SEAM-01 | L1 | fitness §3 + evidence/architecture/tpl-rg.txt、architecture-out.txt | passing |
| REQ-SEAM | 无输出/玩具串 | 负：Seam 输出空或 seam-ok ⇒ strict FAIL | T-SEAM-02 | L1 | selftest「Seam 无输出摘要」；拒 FIT_TOY_SUMMARY | passing |
| REQ-ADR | 可解析 | 正：adr-rg 命中 | T-ADR-01 | L1 | evidence/architecture/adr-rg.txt | passing |
| REQ-ADR | 缺 Revisit | 负：architecture 夹具 | T-ADR-02 | L1 | selftest「架构相关 ADR 缺 Revisit Triggers」 | passing |
| REQ-WIRE | 命令表 | 正：含 architecture-fitness | T-WIRE-01 | L2 | evidence/architecture/commands-out.txt 子命令 36 | passing |
| REQ-WIRE | 自指 | 负：QAS 自指 architecture-fitness ⇒ strict FAIL | T-WIRE-02 | L2 | selftest「QAS 自指 architecture-fitness → strict FAIL」 | passing |
| REQ-TPL | 四节+§1 | 正：模板与校验均核 §1 | T-TPL-01 | L2 | templates/architecture-fitness.md；check 解析 §1 | passing |
| REQ-TPL | 缺 §1 | 负：无架构约束节 ⇒ 缺口 | T-TPL-02 | L2 | check 报「缺 ## 1. 架构约束」 | passing |
