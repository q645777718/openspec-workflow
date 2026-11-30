# Assumptions: workflow-final-hardening-and-acceptance

**Change**: `workflow-final-hardening-and-acceptance`
**Owner**: `engineering-software-architect`

> 假设台账。状态域：open | validated | invalidated | expired

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A-1 | 金额成本可用「供应商 Usage token × 显式价格表（source/version）」保守估算；无价格时标 estimate 且不伪造真实费用 | 供应商账单不可得；任务允许保守上限 | 成本验收从真实账单降为可复算估算 | 定向测试：缺价格样本 | backend-architect | open | Phase 3 |
| A-2 | 复用真实性以静态符号证据为主；动态机制降级为低置信 + 人工评审 | 反射/字符串分派无法确定性分析 | 动态复用可能误判 | tests/test_code_assets.py | software-architect | open | Phase 3 |
| A-3 | 模型已产生 usage 但候选被拒时照常 commit，不 release | 调用已实际发生 | 成本统计口径 | 定向测试：模型成功候选失败 | backend-architect | open | Phase 3 |
| A-4 | verify 区分运行中完整性与最终验收 | 同一入口承担两义 | 运行中被误读为交付通过 | 五态测试 | backend-architect | open | Phase 3 |
| A-5 | 同机同权限攻击无法纯本地完全防御；绑定+防重放+剩余风险登记 | 无宿主签名/OS 隔离 | 审批可信度上限 | 负向测试 + 威胁模型登记 | software-architect | open | Phase 3 |
| A-6 | 恢复幂等以 run_id+task_id+call_id 幂等键保证 | 重复事件可观察 | 双记账/重复副作用 | 恢复重放测试 | backend-architect | open | Phase 3 |
