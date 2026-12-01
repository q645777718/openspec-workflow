# Execution Contract: trusted-evidence-and-reuse-precision

**Change**: `trusted-evidence-and-reuse-precision`
**Status**: implemented
**输入**: proposal/design/spec/acceptance-samples

## 票

| Title | What it delivers | 执行者 | Blocked by | Status | attempt | implementation notes | Acceptance criteria |
|---|---|---|---|---|---|---|---|
| T01 可信查询证据 | 执行层签名记录 + NEW 回读校验 | engineering-backend-architect | — | done | 1 | `record_search` 写入 `.flow/code-assets`；`verify_search_evidence` 校验签名/绑定/指纹/策略 | AS-T1-1..9 |
| T02 可信 legacy 授权 | 仓库级签名登记 + 能力子集解析 + 运维命令 | engineering-backend-architect | T01 | done | 1 | `legacy-registry.json`；`legacy_ctl`；`resolve` 只认登记 | AS-T2-1..6 |
| T03 引用证据 | AST/保守语法区分声明与真实引用 | engineering-frontend-developer | T02 | done | 1 | Python `ast`；其他语言保守规则；声明优先拒绝 | AS-T3-1..4 |
| T04 入口接线 | 三个真实入口共用校验 | engineering-backend-architect | T03 | done | 1 | `workflow_ctl` / `flow_gate` / `verify.py` | AS-T4-1..2 |
| T05 证据与关闭矩阵 | 测试结果、覆盖矩阵、缺陷关闭报告 | engineering-technical-writer | T04 | done | 1 | `evidence/` + `defect-closure-report.md` | 证据可复跑 |
| T06 独立质检/审查 | QC + 三轴审查报告 | project-manager-senior / engineering-code-reviewer | T05 | done | 1 | 新上下文 subagent | 报告形状合规 |
| T07 补充验收与 OS kill 恢复 | 错误分类/FH09–FH12/A01–A12/环境测试证据；stale worktree 修复 | testing-integration | T06 | done | 1 | `scripts/workflow_ctl.py` Worktree._prune_stale；新增 SIGKILL 测试 | 补充矩阵三态；526/520/1/5 |

## W0 走通骨架

- **DoD 层**: L3（端到端：真实 `record_search` → 分析 JSON 引用 → `verify_applied(NEW)` 判定）
- **待验证假设**: 执行层签名记录能阻止手工 JSON，同时真实查询可通过
- **最薄路径**: `record_search`（两种策略）→ 证据存储 → `verify_applied(NEW)` → 通过/拒绝
- **退出判据**: 正向两种策略 `ok=true`；全字段伪造 `ok=false`（`evidence/positive-samples.txt` / `evidence/reverse-samples.txt`）
- **失败路由**: 回 design §4 S1 / §5 D1 调整信任边界
