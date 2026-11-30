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
