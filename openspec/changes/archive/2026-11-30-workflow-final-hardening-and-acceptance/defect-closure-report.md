# 缺陷关闭报告（FH01—FH12）

**Change**: `workflow-final-hardening-and-acceptance`
**结论口径**: 每项仅允许 PASS / FAIL / NOT_EVALUATED；未评估不转通过。

| 编号 | 原缺陷 | 修复位置 | 主流程调用链 | 修复前证据 | 修复后正反样本 | 结论 |
|---|---|---|---|---|---|---|
| FH01 | 金额预算不生效、固定 0.0 记账 | `scripts/wf/audit.py`（CostLedger cost/priced/keyset）、`scripts/wf/pricing.py`、`scripts/workflow_run.py` | workflow_run.execute → reserve → worker → usage → commit → verify | defect-reproduction.json BUG-01 | `CostGovernanceTests`（6 项） | PASS |
| FH02 | 空审计证据通过 | `scripts/workflow_ctl.py`（五态 verify + run.json） | workflow_ctl verify / run | defect-reproduction.json（verified=true） | `AuditEvidenceTests`（3 项）+ controller verify | PASS |
| FH03 | 新能力未默认强制 | `scripts/wf/capabilities.py`、`scripts/flow_gate.py`、`scripts/new_change.py` | /sdd → flow_gate start/phase | defect-reproduction.json BUG-03 | `CapabilityPolicyTests`（4 项）、gate tests | PASS |
| FH04 | 复用真实性漏洞 | `scripts/wf/code_assets.py`（去注释/字符串 + 符号证据） | Phase 3 verify_applied | defect-reproduction.json BUG-04 | `ReuseVerificationTests`（9 项） | PASS |
| FH05 | 查询证据可伪造 | `scripts/wf/code_assets.py`（record_search + 字段/哈希/指纹校验） | analyze → verify_applied(NEW) | defect-reproduction.json BUG-05 | `ReuseVerificationTests`（NEW 2 项） | PASS |
| FH06 | 需求门禁可关闭 | `scripts/wf/capabilities.py` + `flow_gate._requirement_hardening` | flow_gate dispatch/task-done/merge/phase | BUG-03/06 复现 | `RequirementGateTests`（2 项） | PASS |
| FH07 | 审批可信边界不足 | `scripts/wf/decision/*`（已有 nonce/绑定）+ 本次端到端验证 | decision_ctl → gate → workflow_run | identity_verified=false 如实记录 | 真实宿主弹窗批准 + `tests/test_unified_decision.py`（重放/伪造） | 部分 PASS / 剩余风险见下 |
| FH08 | 显式策略覆盖强制隔离 | `scripts/wf/context_governance.py` | workflow_run.execute → strategy_for | defect-reproduction.json BUG-08 | `ContextIsolationTests`（3 项） | PASS |
| FH09 | 主动访谈未证明 | Phase 0 编排（clarify 意图卡 + req_ctl 基线 + 决策绑定） | /sdd Phase 0 → G0 | 本次真实弹窗决定 + 基线 | 场景 A–I 缺真实用户批量样本 | NOT_EVALUATED |
| FH10 | CodeGraph 全阶段消费 | 既有生命周期 + flow_gate 消费记录 | 各阶段 start/phase | CodeGraph 本机 DEGRADED | 消费记录存在但真实查询 NE | NOT_EVALUATED |
| FH11 | 全宿主接线 | 既有 decision 适配器 | 宿主 → broker → gate | 仅 ZCode 实测 | 其余宿主未安装 | NOT_EVALUATED（ZCode 部分 PASS） |
| FH12 | 恢复幂等 | CostLedger keyset + workflow_run 失败计费语义 | 恢复/重试 | 不可重复计费样本 | `test_fault_injection` + 幂等测试 | PASS（OS 级崩溃注入未执行 → 该子项 NE） |

## 剩余风险（如实登记）

1. 同机同权限攻击者可读取本地审批凭据或直接调用 Worker；本实现以 nonce 单次、多哈希绑定、决策库事件链与验收侧证据缺失检测缓解，但**无法在无宿主签名/OS 权限分离时密码学排除**。
2. 无供应商价格时只能保守估算；缺价格且有成本预算 ⇒ 拒绝调用，不会伪造真实费用。
3. 符号级复用分析对反射/字符串分派等动态机制为低置信，需人工评审。
4. 直接调用 Worker 产生的候选没有 run.json/audit/evidence，`verify` 判 NOT_STARTED/INCOMPLETE，无法通过验收。
