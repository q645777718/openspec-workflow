# Acceptance Samples: workflow-final-hardening-and-acceptance

**产出者**: Phase 1（`testing-acceptance-author`）  **消费方**: Phase 3 实现专家
**对抗视角**: 偏空值/并发/回滚/越权；每行含 verify 与层。

| 判据 | 层（L1/L2/L3） | VERIFY（可执行命令，或 `N/A` + 理由） | 正常路径（输入 → 预期） | 边界/异常路径（输入 → 预期） |
|------|----------------|--------------------------------------|--------------------------|------------------------------|
| AS-FH01-1 | L1 | `python3 -m pytest tests/test_workflow_runtime.py -k cost_budget` | 预算 2、实际 1 → PASS | 预算 1、实际 2 → FAIL |
| AS-FH01-2 | L2 | `python3 -m pytest tests/test_workflow_runtime.py -k cost_concurrent` | 单任务预留 → 不超预算 | 并发预留 → 仅一个成功或总额不超 |
| AS-FH01-3 | L2 | `python3 -m unittest tests.test_final_hardening.CostGovernanceTests` | 重试累计 | 超时/取消有明确计费语义 |
| AS-FH01-4 | L1 | `python3 -m unittest tests.test_final_hardening.CostGovernanceTests.test_unpriced_cost_requires_price_when_budget_set` | 有价格/显式上限 → 可结算 | 无价格且有成本预算 → 拒绝 |
| AS-FH01-5 | L2 | `python3 -m unittest tests.test_workflow_runtime` | 账本 entries 与 audit usage 一致 | 账本条目多于审计调用 → verify INCOMPLETE |
| AS-FH02-4 | L2 | `python3 -m unittest tests.test_final_hardening.AuditEvidenceTests` | audit/evidence/ledger 三者齐全 → VERIFIED | 缺任一或哈希不一致 → INCOMPLETE |
| AS-FH03-3 | L2 | `python3 -m unittest tests.test_final_hardening.CapabilityPolicyTests` | flow_gate 经 capabilities 解析 → 门禁执行 | 绕过 capabilities 直接读字段 → 不被接受 |
| AS-FH05-2 | L2 | `python3 -m unittest tests.test_final_hardening.ReuseVerificationTests.test_new_with_trusted_search_evidence_passes` | record_search 记录 → verify_applied 接受 | 无记录或指纹过期 → 拒绝 |
| AS-FH07-2 | L2 | `python3 -m unittest tests.test_unified_decision` | 单次真实响应 → 生效一次 | 并发两次响应 → 仅一次生效 |
| AS-FH07-3 | L2 | `python3 -m unittest tests.test_unified_decision` | 决策库 → 门禁 → 运行链路一致 | 决策库直改绕过门禁 → 拒绝 |
| AS-FH02-1 | L2 | `python3 scripts/workflow_ctl.py verify --run-dir /tmp/nonexistent-audit-run --json` | 合法完整 run → 退出 0 | 不存在目录 → 退出 1，status=NOT_STARTED |
| AS-FH02-2 | L2 | `python3 -m unittest tests.test_final_hardening.AuditEvidenceTests` | 完整证据 → VERIFIED | 缺/空文件 → INCOMPLETE；运行中 → RUNNING（退出 2） |
| AS-FH03-1 | L2 | `python3 -m unittest tests.test_final_hardening.CapabilityPolicyTests` | 当前 profile 缺字段 → 仍启用 | 显式 false → 仍启用（mandatory-override） |
| AS-FH03-2 | L2 | `python3 -m unittest tests.test_codebase_aware_gate.GateTest.test_legacy_profile_with_source_may_opt_out` | 合法 legacy+来源 → 可关闭 | 伪 legacy 无来源 → 仍启用 |
| AS-FH04-1 | L1 | `python3 -m pytest tests/test_code_assets.py -k reuse_comment` | 真实调用 → ok=true | 注释提及 → ok=false |
| AS-FH04-2 | L1 | `python3 -m pytest tests/test_code_assets.py -k reuse_import_only` | 继承/注入 → ok=true | 仅 import / 字符串 → ok=false |
| AS-FH05-1 | L1 | `python3 -m pytest tests/test_code_assets.py -k search_fake` | 完整查询记录 → 通过 | 仅 executed=true → 拒绝 |
| AS-FH06-1 | L2 | `python3 -m pytest tests/test_requirement_gate.py -k cannot_disable` | 正常配置 → 门禁执行 | 删除字段/直跳阶段 → 拒绝 |
| AS-FH07-1 | L2 | `python3 -m pytest tests/test_unified_decision.py -k replay` | 真实响应 → 接受 | 重放/跨 run/伪造 → 拒绝 |
| AS-FH08-1 | L1 | `python3 -m pytest tests/test_context_governance.py -k mandatory_isolation` | 非强制阶段显式策略生效 | 强制阶段显式弱化 → 拒绝/强制 |
| AS-FH09-1 | L3 | `N/A` — 需真实用户参与；缺真实用户 ⇒ NOT_EVALUATED | 场景 A–I 按深度自适应 | 沉默不视为同意 |
| AS-FH10-1 | L3 | `python3 -m pytest tests/test_project_cognition_entry.py` | 各阶段有消费记录 | 缺记录 → 不宣称消费 |
| AS-FH11-1 | L3 | `N/A` — 需真实宿主；缺宿主 ⇒ NOT_EVALUATED | ZCode 弹窗可发起/恢复 | 不支持宿主显式降级 |
| AS-FH12-1 | L3 | `python3 -m unittest tests.test_fault_injection` | 恢复候选保留 | 重复恢复不重复提交/计费 |
| AS-FH13-1 | L3 | `python3 -m unittest discover -s tests -p 'test_*.py'` | 全量回归除环境项外通过 | 跳过/失败样本不计数为通过 |

样本类型：positive（正常路径）与 negative（边界/异常路径）成对覆盖。

## REQ ↔ AS 映射

| REQ-ID | AS 判据 ID | 备注 |
|--------|------------|------|
| REQ-FH01 | AS-FH01-1/2/3 | 成本 |
| REQ-FH02 | AS-FH02-1/2 | 审计 |
| REQ-FH03 | AS-FH03-1 | 默认能力 |
| REQ-FH04 | AS-FH04-1/2 | 复用真实性 |
| REQ-FH05 | AS-FH05-1 | 查询证据 |
| REQ-FH06 | AS-FH06-1 | 需求门禁 |
| REQ-FH07 | AS-FH07-1 | 审批边界 |
| REQ-FH08 | AS-FH08-1 | 隔离 |
| REQ-FH09 | AS-FH09-1 | 访谈（NOT_EVALUATED 允许） |
| REQ-FH10 | AS-FH10-1 | CodeGraph |
| REQ-FH11 | AS-FH11-1 | 宿主（NOT_EVALUATED 允许） |
| REQ-FH12 | AS-FH12-1 | 恢复 |
| REQ-FH13 | AS-FH13-1 | 回归 |

## Failure ↔ AS 映射

| 失败模式 / 错误码 | AS 判据 ID | 备注 |
|-------------------|------------|------|
| NOT_STARTED / INCOMPLETE | AS-FH02-1/2 | 退出 1 |
| RUNNING | AS-FH02-2 | 退出 2（NOT EVALUATED） |
| cost budget exceeded | AS-FH01-1 | 退出 1 |
| replay / cross-run | AS-FH07-1 | 拒绝 |
| missing price | AS-FH01-4 | estimate 或拒绝 |

## seam × 边界类勾选

| Seam | 空与缺失 | 边界值 | 越界与超限 | 非法与畸形 | 重复与乱序 | 失败注入 | 并发与幂等 | 清洁上下文 | 耦合链路 | 量级阶梯 |
|------|----------|--------|------------|------------|------------|----------|------------|------------|----------|----------|
| S1 verify/run 元数据 | AS-FH02-1 | AS-FH02-2 | AS-FH02-2 | AS-FH02-2 | AS-FH02-2 | AS-FH02-2 | AS-FH02-4 | N/A: verify 为无状态命令，不携带会话（P-CLEAN-CTX 由 S5/AS-FH08-1 覆盖） | AS-FH02-4 | N/A: 无常量 N（P-SCALE-LADDER 由 S2/AS-FH12-1 覆盖） |
| S2 成本账本 | AS-FH01-1 | AS-FH01-1 | AS-FH01-1 | AS-FH01-4 | AS-FH01-3 | AS-FH01-3 | AS-FH01-2 | N/A: 账本不携带会话 | AS-FH01-5 | AS-FH12-1（批量重放） |
| S3 change 配置 / 能力门禁 | AS-FH03-1 | AS-FH03-2 | AS-FH06-1 | AS-FH03-2 | AS-FH06-1 | AS-FH06-1 | AS-FH03-1 | N/A: 配置无会话 | AS-FH03-3 | N/A: 无容量 N |
| S4 复用 / 查询证据 | AS-FH05-1 | AS-FH04-1 | AS-FH05-1 | AS-FH04-2 | AS-FH05-1 | AS-FH05-1 | N/A: 查询无并发写 | N/A: 查询无会话 | AS-FH05-2 | N/A: 无容量 N |
| S5 审批 / 隔离 | AS-FH07-1 | AS-FH07-1 | AS-FH07-1 | AS-FH07-1 | AS-FH07-1（重放拒绝） | AS-FH07-1 | AS-FH07-2 | AS-FH08-1（强制 FRESH_CONTEXT） | AS-FH07-3 | N/A: 无容量 N |

- 覆盖说明：5 seam × 10 类；同域样本优先（S1 用 verify 自身样本，S2 用账本样本，S3 用能力策略样本，S4 用查询样本，S5 用审批/隔离样本）；N/A 均带理由并指向覆盖它的一格。

## 非功能 / 质量属性样本

| QAS | 层 | verify | 正常路径 | 边界/异常路径 |
|-----|----|--------|----------|----------------|
| QAS-1 可审计 | L2 | `pytest -k verify_incomplete` | 完整 → VERIFIED | 空/缺 → INCOMPLETE |
| QAS-2 并发/幂等 | L2 | `pytest -k cost_concurrent` | 单次成功 | 并发只成功一次 |
| QAS-3 安全 | L2 | `pytest -k replay` | 真实响应接受 | 伪造/重放拒绝 |

## 走通骨架（W0）

| 字段 | 值 |
|------|-----|
| 门闩 | 空 run-dir verify FAIL → 最小合法 run verify PASS |
| VERIFY | `python3 -m pytest tests/test_workflow_runtime.py -k "verify"` |
| 完成层 | L3 |
| 禁止 | 只测纯函数、只启动不验证、用 mock 代替真实入口 |

## 闭环门闩（跨 seam / 跨进程 change 必填）

| 字段 | 值 |
|------|-----|
| 门闩 | /sdd 入口 → flow_gate → workflow_run → verify 全链路 |
| VERIFY | `python3 scripts/flow_gate.py start/phase` + `workflow_ctl verify` |
| 禁止 | 只证明底层函数、不证明主入口 |

### 闭环 hop 证据（强制）

| hop-id | 声明边（from → to） | 来源（IX/AS） | CodeGraph 命令摘要 | 结论 | 处置 |
|--------|---------------------|---------------|-------------------|------|------|
| H1 | flow_gate → requirement gate | IX1 / AS-FH06-1 | explore "flow_gate requirement" | WIRED | — |
| H2 | workflow_run → CostLedger | IX2 / AS-FH01-1 | explore "CostLedger commit" | WIRED | — |
| H3 | 宿主适配器 → DecisionGate | IX5 / AS-FH07-1 | explore "DecisionGate respond" | WIRED | — |

## 可证伪固定样本

| 步骤 | 动作 | 预期 | 绑定 AS-id |
|------|------|------|------------|
| 种红（修复前真实复现） | `python3 scripts/workflow_ctl.py verify --run-dir /tmp/nonexistent-audit-run --json` | 修复前退出 0/verified=true（`evidence/defect-reproduction.json`） | AS-FH02-1 |
| 回滚（修复后） | 同一命令 | 退出 1，status=NOT_STARTED | AS-FH02-1 |
| 种红（修复前） | 预算 1 实际 2 的账本 verify | 修复前 `(True, [])` | AS-FH01-1 |
| 回滚（修复后） | `python3 -m unittest tests.test_final_hardening.CostGovernanceTests.test_cost_budget_overrun_fails_verify` | 失败并报 committed cost exceed budget | AS-FH01-1 |
| 种红（修复前） | 注释样本 `// CurrencyFormatter` | 修复前 ok=true | AS-FH04-1 |
| 回滚（修复后） | `python3 -m unittest tests.test_final_hardening.ReuseVerificationTests.test_comment_mention_is_not_reuse` | ok=false | AS-FH04-1 |
| 种红（修复前） | `executed=true` 的 NEW 决策 | 修复前 ok=true | AS-FH05-1 |
| 回滚（修复后） | `python3 -m unittest tests.test_final_hardening.ReuseVerificationTests.test_new_with_only_executed_flag_is_rejected` | ok=false | AS-FH05-1 |
| 种红（修复前） | 缺配置检查 `_requirement_hardening` | 修复前 False（可关闭） | AS-FH06-1 |
| 回滚（修复后） | `python3 -m unittest tests.test_final_hardening.RequirementGateTests` | True（fail-closed） | AS-FH06-1 |
| 种红（修复前） | `strategy_for(4, reviewer, explicit=ARTIFACT_ONLY)` | 修复前返回 ARTIFACT_ONLY | AS-FH08-1 |
| 回滚（修复后） | `python3 -m unittest tests.test_final_hardening.ContextIsolationTests` | 拒绝并返回 FRESH_CONTEXT | AS-FH08-1 |

## 样本缺口

- 无矩阵级缺口；AS-FH09-1 / AS-FH11-1 依赖真实用户与真实宿主，缺环境记 NOT_EVALUATED（触发条件：具备真实环境时补跑）。
