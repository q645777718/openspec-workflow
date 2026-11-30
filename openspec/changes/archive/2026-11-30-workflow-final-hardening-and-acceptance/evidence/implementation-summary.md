# 实现摘要

| 缺陷 | 源码 | 关键改动 |
|------|------|----------|
| FH01 | `scripts/wf/audit.py`, `scripts/wf/pricing.py`, `scripts/workflow_run.py` | 价格表/上限估算、priced/estimate 标记、cost 预算校验、幂等 keyset、失败计费语义 |
| FH02 | `scripts/workflow_ctl.py` | run.json 五态、必需文件/空文件/哈希链/证据/账本校验、退出码 0/1/2 |
| FH03 | `scripts/wf/capabilities.py`, `scripts/flow_gate.py`, `scripts/new_change.py` | 统一能力解析；缺配置=强制；legacy+来源才可降级；new_change 默认 current profile |
| FH04 | `scripts/wf/code_assets.py` | 去注释/字符串；按调用/构造/继承/注入/类型引用判定；本地声明不算复用 |
| FH05 | `scripts/wf/code_assets.py` | record_search 执行层记录；NEW 校验字段/哈希/指纹/唯一策略 |
| FH06 | `scripts/flow_gate.py` | 需求门禁走能力策略 fail-closed；start 入口只播报待决策不阻断 |
| FH07 | `scripts/wf/decision/*` | 复核并验证 nonce/多哈希绑定/跨 run 拒绝；剩余风险登记 |
| FH08 | `scripts/wf/context_governance.py` | 强制隔离优先；显式/任务声明弱化被拒 |

## T13 回归/验收索引

| 项 | 证据 |
|----|------|
| 正式全量回归 | `evidence/regression-results.json`、`evidence/test-results.md` |
| 主流程接线 | `evidence/main-wiring-proof.md` |
| 闭环 hop | `evidence/closed-loop.md` |
| 故障恢复 | `evidence/fault-recovery-results.json` |
| 验收矩阵 | `acceptance-matrix.md`、`defect-closure-report.md` |
