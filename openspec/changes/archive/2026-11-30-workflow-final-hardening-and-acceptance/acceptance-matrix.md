# 验收矩阵（A / CB / RA / FH）

**Change**: `workflow-final-hardening-and-acceptance`
**口径**: PASS = 有充分且可追溯证据；FAIL = 已确认违反契约或强制测试失败；NOT_EVALUATED = 环境/原文不足，不转 PASS。

## A 系列（原始冻结工程交接契约 A01—A12）

| 项 | 结论 | 依据 |
|----|------|------|
| A01—A12 | NOT_EVALUATED | 原始 A01—A12 条款原文不在本仓库；按用户指令「禁止自行构造未定义的原始验收条款」，不逐条编造结论。触发条件 = 用户提供 A 系列原文后补核 |

## CB 系列（项目认知 / CodeGraph / 复用）

| 项 | 结论 | 依据 |
|----|------|------|
| CB01—CB15 | PASS（复核） | 归档证据 `openspec/changes/archive/2026-11-30-codebase-aware-workflow-orchestration/evidence/cb-acceptance-map.md`（15 PASS）；本轮修改了 codebase-aware 门禁与复用校验，已用 `tests/test_codebase_aware_gate.py`、`tests/test_code_assets.py`、`tests/test_final_hardening.py` 复核通过 |

## RA 系列（需求深度对齐）

| 项 | 结论 | 依据 |
|----|------|------|
| RA01—RA15 | PASS（复核） | 归档证据 `…/2026-11-30-requirement-alignment-hardening/evidence/ra-acceptance.md`（14 PASS + 1 PASS/NE 宿主项）；本轮修改需求门禁解析，已用 `tests/test_requirement_gate.py`、`tests/test_ra_*.py` 复核通过；RA09 非 ZCode 宿主仍为 NOT_EVALUATED |

## FH 系列（本轮专项）

| 编号 | 结论 | 依据 |
|------|------|------|
| FH01 | PASS | `CostGovernanceTests` 6 项；defect-reproduction BUG-01 |
| FH02 | PASS | `AuditEvidenceTests` 3 项 + controller verify；退出码 0/1/2 |
| FH03 | PASS | `CapabilityPolicyTests` 4 项；new_change 默认写 current profile |
| FH04 | PASS | `ReuseVerificationTests` 9 项；注释/字符串/import/声明拒绝 |
| FH05 | PASS | `record_search` + NEW 证据校验；仅 executed 被拒 |
| FH06 | PASS | `RequirementGateTests` 2 项；缺配置/显式 false 仍启用 |
| FH07 | PASS（本机）/ NE（其他宿主） | 真实 ZCode 弹窗批准 + nonce/绑定；独立验收发现 agent-mediated 可批准 L2 ⇒ 已从 L2_allowed 移除并加测试；查询证据同权限伪造为剩余风险 |
| FH08 | PASS | `ContextIsolationTests` 3 项 |
| FH09 | NOT_EVALUATED | 缺真实用户完成 A–I 场景；当前仅 Q1 真实决定 |
| FH10 | NOT_EVALUATED | CodeGraph 本机 DEGRADED，无真实查询消费证据 |
| FH11 | NOT_EVALUATED | 仅 ZCode 可用；Cursor/Claude/Codex/Cline 未在本环境实测 |
| FH12 | 部分 PASS | 幂等/重放/计费语义测试通过；OS 级崩溃注入（SIGKILL）未执行 ⇒ 该子项 NE |
| FH13 | PASS（带 NE） | 全量 452 测试：446 通过 / 5 跳过 / 1 环境失败（基线同失败）；独立审查见 Phase 4 review-report.md（待产出） |

## 总结

- 已确认 7 缺陷中：6 项 PASS、1 项（审批边界）部分 PASS 且剩余风险登记。
- 6 项待验证风险：FH08 已确认并修复；FH09/FH10/FH11/FH12 的缺环境部分 NOT_EVALUATED。
- **整体发布验收：不通过（FAIL/NE 并存）**，原因：FH09/FH10/FH11 缺真实用户/CodeGraph/多宿主环境；A 系列原文缺失。
