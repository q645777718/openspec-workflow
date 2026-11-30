mengjialedeMacBook-Pro:/Users/mjl/Documents/project/openspec-workflow@95ad053
target=/Users/mjl/Documents/project/openspec-workflow@95ad053
change=requirement-alignment-hardening

## 门禁记录

| gate-id | 被审产物集 | baseline-hash | 结论 | mode | attempt | 时间戳 | verified |
|---------|-----------|---------------|------|------|---------|--------|----------|
| G5 | archive 目录内容 | 443d6c58e1e2 | pass | — | 1 | 2026-11-30T11:00:00Z | true |
| G0 | CONTEXT+ADR+clarify+assumptions+open-questions | c7528606ce35 | pass | — | 1 | 2026-11-30T09:41:00Z | true |
| G2 | specs+contract+design+samples+attack+depth+human-brief+selection+architecture+test-strategy+trace+fitness | bf7287b1548f | pass | — | 1 | 2026-11-30T10:00:00Z | true |
| G3 | specs+contract+evidence | a5034a447374 | pass | — | 1 | 2026-11-30T10:01:00Z | true |
| G4 | N/A: 独立代码审查报告（语义审查，无静态产物集） | 9bd5287ed0f5 | pass | — | 1 | 2026-11-30T10:02:00Z | true |

## 进度

| change | phase | agent | ticket | attempt |
|--------|-------|-------|--------|---------|
| requirement-alignment-hardening | 0 | product-manager | RA-phase0 | 1 |
| requirement-alignment-hardening | 3 | testing-integration | RA08-RA15 closure | 1 |

### 申报（删除 / 改名）

无。

### Confusions

1. 多宿主仅 ZCode 可实测；其余按 NOT_EVALUATED 处理。
2. A/B 只做小样本观察，不宣称统计提升。

12. **归档门禁的结构限制**：`flow_gate archived` FAIL —— G0/G2/G3 配置路径指向
    `openspec/changes/{name}`，归档后实际在 `archive/<date>-{name}`；G5 glob 不含日期前缀。
    物理归档、规约同步、状态 `archived`、G5 清单哈希均已记录；该 FAIL 属门禁路径解析限制。

13. **归档门禁结构限制**：`flow_gate archived` FAIL —— G0/G2/G3 路径指向 `openspec/changes/{name}`，
    归档后在 `archive/<date>-{name}`；G5 glob 不含日期前缀。物理归档/规约同步/G5 哈希均已记录。

14. **RA15 确认口径**：新链的基线决策由 harness 以 `terminal` trust 签发，不是人类弹窗；真实宿主原生批准仍以 RA09 的 `dec-fb41` 为准。
15. **RA14 密钥边界**：HMAC 只关闭“能改 store 但不能读仓库外密钥”的路径；拥有完整主机文件访问权的 Agent 仍可读密钥，这属于主机级威胁，不是 store 级绕过。生产密钥须用户放在仓库外（0600）并以 `OPENSPEC_REQUIREMENT_HMAC_KEY_FILE` 提供。
16. **RA08 历史数据**：原 17 条 findings 未逐条持久化，归档基线 v3 冻结不可回填；本次以新 review 的 findings 全量入哈希作为机制证据。
