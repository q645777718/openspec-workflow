# Tasks: workflow-final-hardening-and-acceptance

## 0. 扫读摘要

| 字段 | 内容 |
|------|------|
| 本轮要交付 | 7 缺陷源码修复 + 强制能力默认接线 + 正反样本与回归证据 |
| 票数 / 主路径 | 13 张；主路径 T01→T02→T03→T06→T04→T05→T07→T08→T09→T10→T11→T12→T13 |
| 明确不做 | 不新增架构/专家，不删测试 |

## 任务清单

- [x] T01 成本治理：价格表 + reserve/commit 真实成本 + 幂等 keyset + verify 金额校验（REQ-FH01）
- [x] T02 审计证据：run.json 五态 + verify 必需文件/非空/哈希/链一致性（REQ-FH02）
- [x] T03 默认能力策略：capability policy + new_change 默认写入 + flow_gate fail-closed（REQ-FH03）
- [x] T04 复用真实性：去注释/字符串 + 符号证据（调用/引用/实现/注入/继承/组合）（REQ-FH04）
- [x] T05 查询证据：执行层记录 query_id/target/fingerprint/result hash；NEW 决策校验（REQ-FH05）
- [x] T06 需求门禁防绕过：能力策略 fail-closed + 主入口/resume 拒绝绕过（REQ-FH06）
- [x] T07 审批边界：nonce 单次 + 多哈希绑定 + 伪造/重放/跨 run 拒绝 + 剩余风险登记（REQ-FH07）
- [x] T08 上下文隔离：强制隔离优先于显式参数（REQ-FH08）
- [ ] T09 主动访谈接线：Phase 0 意图卡 + 缺口→决策请求 + 场景 A–I 证据（REQ-FH09）
- [ ] T10 CodeGraph 全阶段消费：各阶段消费记录与证据（REQ-FH10）
- [ ] T11 宿主决策接线：适配器注册/发现/发起/恢复矩阵（REQ-FH11）
- [ ] T12 故障恢复幂等：崩溃点恢复、不重复 commit/merge/计费（REQ-FH12）
- [x] T13 回归与验收矩阵：全量 pytest + A/CB/RA/FH 矩阵 + 独立验收报告（REQ-FH13）
