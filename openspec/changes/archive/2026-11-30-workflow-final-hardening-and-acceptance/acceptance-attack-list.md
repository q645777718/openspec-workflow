# 缺口攻击清单: workflow-final-hardening-and-acceptance

**产出者**: `testing-acceptance-adversary`（与样本作者非同一产出身份）
**关闭纪律**: high → 补 AS 或改上游判据；low → 可推迟（触发条件）；未分级/未处理 = G2 fatal

| 攻击 ID | 描述 | 严重度 | 依据（清单行/活库） | 关闭动作（补 AS / 改判据 / 推迟+触发） |
|---------|------|--------|---------------------|----------------------------------------|
| ATK-1 | 运行中 verify 通过被当作最终验收 | high | AS-FH02-2 | 已关闭：AS-FH02-2 覆盖 RUNNING（退出 2）与 INCOMPLETE |
| ATK-2 | 删除 change 配置字段关闭强制门禁 | high | AS-FH03-1 | 补 AS-FH03-1 fail-closed |
| ATK-3 | 用注释/字符串冒充真实复用 | high | AS-FH04-1 | 补 AS-FH04-1 去注释/字符串 |
| ATK-4 | 伪造 executed=true 充当查询证据 | high | AS-FH05-1 | 补 AS-FH05-1 字段与来源校验 |
| ATK-5 | 重放旧审批或跨 run 复用 | high | AS-FH07-1 | 补 AS-FH07-1 nonce + 绑定 |
| ATK-6 | 显式 ARTIFACT_ONLY 覆盖 Phase 4 隔离 | high | AS-FH08-1 | 补 AS-FH08-1 强制优先 |
| ATK-7 | 恢复重放导致双记账 | high | AS-FH12-1 | 补 AS-FH12-1 幂等键 |
| ATK-8 | 缺价格时伪造 0 成本 | medium | AS-FH01-4 | 已关闭：AS-FH01-4 无价格且成本预算 ⇒ 拒绝 |
