# Equivalence Inventory: workflow-final-hardening-and-acceptance

**Owner**: `testing-acceptance-author`
**范围**: 7 缺陷相关的输入等价类与样本映射。

## 1. 等价类清单

| ID | 维度 | 等价类 | 代表样本 | 期望 |
|----|------|--------|----------|------|
| EC-1 | run 目录状态 | 不存在 / 空目录 / 缺文件 / 完整 | AS-FH02-1, AS-FH02-2 | 仅完整通过 |
| EC-2 | 运行状态 | 未开始 / 运行中 / 失败 / 不完整 / 通过 | AS-FH02-1（未开始）、AS-FH02-2（运行中/不完整/通过） | 仅通过退出 0；运行中退出 2 |
| EC-3 | 预算 | 未超 / 恰好 / 超限 | AS-FH01-1, AS-FH01-2 | 超限 FAIL |
| EC-4 | 价格来源 | 有价格 / 显式上限 / 无价格 | AS-FH01-3（有价格/上限）、AS-FH01-4（无价格） | 无价格且有成本预算 ⇒ 拒绝 |
| EC-5 | 复用证据 | 注释 / 字符串 / import / 类型声明 / 调用 / 注入 / 继承 | AS-FH04-1, AS-FH04-2 | 仅后 3 类通过 |
| EC-6 | 查询证据 | 完整 / 仅 executed / 伪造 id / 跨项目 | AS-FH05-1 | 仅完整通过 |
| EC-7 | 能力配置 | 存在 true / 缺失 / false / legacy | AS-FH03-1（缺失/false）、AS-FH03-2（legacy） | 仅合法 legacy（带来源）可降级 |
| EC-8 | 审批响应 | 真实 host / 重放 / 跨 run / 伪造 | AS-FH07-1 | 仅真实通过 |
| EC-9 | 隔离策略 | 强制阶段 / 非强制阶段 / 显式弱化 | AS-FH08-1 | 强制优先 |
| EC-10 | 恢复事件 | 首次 / 重复 / 迟到 | AS-FH12-1 | 只记一次 |

## 活库勾选

| 探针 ID | 适用信号 | 处置 |
|---------|----------|------|
| P-CLEAN-CTX | 本 change 有会话态（session resume）与多阶段上下文 | 已覆盖：AS-FH08-1 强制 FRESH_CONTEXT；非强制阶段 SESSION_RESUME 由 `tests/test_context_governance.py` 复测 |
| P-COUPLE-FAIL | 声明跨存储（audit/evidence/ledger）双链路 | 已覆盖：AS-FH02-2（缺一侧证据 ⇒ 不通过）；`tests/test_final_hardening.AuditEvidenceTests` |
| P-SCALE-LADDER | 规约写出批量重放/积压（D7） | 已覆盖：AS-FH12-1 批量重放只记一次（`test_duplicate_usage_is_idempotent`） |
| P-AS-LAZY-CLASS | 任意含验收样本的 change | 已覆盖：每个 VM 均有 G-/B- 对，禁止每类仅 1 条 |

- [x] 已逐类选取代表样本
- [x] 高风险等价类（EC-2/EC-3/EC-5/EC-8）均有必过与必失败样本
- [x] 未覆盖类：无（缺环境项记 NOT_EVALUATED，不静默漏勾）
