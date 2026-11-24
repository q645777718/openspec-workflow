# Archive Report — topology-fault-derivation

**归档时间**: 2026-11-23T23:38+0800
**结论**: archived

## 交付摘要

- Change C：拓扑故障推导的七信号表 + 反向验证 + `fault-derivation` advisory 机械核；Phase 3 出口 fatal 形状由 5 扩为 6。
- 模板：`templates/test-strategy.md` 新增 §4′/§4″；`templates/acceptance-samples.md` 与 `templates/execution-contract.md` 只加指针。
- 校验器：新增 `fault-derivation` 子命令，默认 ADVISORY、`--strict` 升 FAIL；修复 `_md_data_rows` 在有分隔行时把表头当数据行的缺陷；新增「§4′ N/A 与数据行并存」负样本。
- 规则层：AGENTS advisory 12 类 + Phase 3 形状第 6 项；WORKFLOW 命令表 + Phase 2 检查项 + Phase 3 检查项；glossary 三术语。
- 运行时副本：revision=`e5bb02328ae8`，两份副本逐字节一致。
- 共享规约：新增 `fault-derivation`（INDEX #22，sha12=`276edc8ede54`）。

## 门禁与证据

| 门禁 | 结论 | baseline-hash | 说明 |
|------|------|---------------|------|
| G2 | pass（attempt 2） | `6d98b4caa711` | 首轮 return（双向样本/等价类/双份清单/映射悬空），修复后独立复核 pass |
| G3 | pass（attempt 2） | `94c14204d300` | 首轮 Review 后 return-to-phase-3；修 N/A 短路与 Phase 2 接线后重冻结 |
| G4 | pass（attempt 1） | `27a9381f536f` | 独立三轴审查；P1/P2 关闭后复核 pass |

- `evidence/verify-all.txt`：**PASS=39 FAIL=0 SKIP=0**（含 COMMAND 行）。
- `evidence/fault/selftest-catch.txt`：三条原有 fault 负样本 + N/A 并存负样本 + commands/revision 负样本均被抓住。
- `evidence/test-results.md`：T-FD-1..4 全 pass。
- `evidence/coverage-matrix.md` / `evidence/requirement-trace.md`：G3 副本。

## 遗留风险（非阻断，已记录）

| ID | 问题类别 | 落点 | 触发条件 |
|----|----------|------|----------|
| A2 | `high_risk` 正则匹配任意「高」偏严 | `scripts/verify.py` | 下次调整风险分层解析时 |
| A3 | `architecture-fitness` §4 在 change 内 ADR 存在时整格 N/A | `architecture-fitness.md` | 下次架构体检或补 docs/adr 时 |
| S3 | `check_fault_derivation` 有未使用变量/空操作 | `scripts/verify.py` | 下次重构该函数时 |
| N1 | `test-results.md` 未列出第 4 条变异（仅 selftest 证据） | `evidence/test-results.md` | 下次改测试矩阵时 |
| N2 | 「拓扑故障推导」未单独入词汇表 | `docs/glossary.md` | 下次术语同步时 |

## 归档动作

- `.openspec.yaml` status → `archived`。
- change 目录整体移动到 `openspec/changes/archive/2026-11-23-topology-fault-derivation/`。
- 归档目录为只读；后续修订须新 change 承接。
