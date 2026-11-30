# Proposal: trusted-evidence-and-reuse-precision

**Change**: `trusted-evidence-and-reuse-precision`
**范围权威**: 用户《三项已确认缺陷修复指令》§一/§二 + 归档独立验收报告 F2/F3/F4
**前置**: `workflow-final-hardening-and-acceptance` 已归档冻结（独立结论 FAIL，含 F2/F3/F4 旁路）

## 0. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 问题 | NEW 查询证据可整段伪造；change 可自声明 legacy 关闭四项强制能力；同名声明被当作复用 |
| 交付 | 可信签名查询存储 + 仓库级签名 legacy 登记 + 可解释引用证据；主入口接线与正反样本 |
| 不做 | 不删 legacy 支持、不改归档/A01–A12、不用 Mock/自述冒充证据、不宣称同机剩余风险已消除 |
| 人读 brief | `human-brief.md` |

## 1. Problem Statement

归档独立验收报告 §2-F2/F3/F4 已用真实调用复现三条旁路：

1. `verify_applied` 对 NEW 只检查字段齐全与 `source/trust` 字符串；两条手工 JSON 即可通过，无需真实 `record_search` 执行。
2. `capabilities.resolve` 只要 `capability_profile: legacy` + 一个存在的归档/ADR/测试证据路径 + 非空理由，就允许把 `requirement_hardening` / `codebase_aware` / `decision_gate` / `audit_evidence` 全部设为 false。
3. `_reuse_evidence` 的 `method_call` 正则把 `void CurrencyFormatter(String x) { ... }` 这类同名方法声明判为真实调用。

三项都让「已存在能力」在真实主流程中不生效，整体发布验收不能通过。

## 2. Proposed Solution

1. **可信查询证据（REQ-T1）**：`record_search` 在项目内 `.flow/code-assets/` 追加带不可预测 `query_id` 的 HMAC 签名记录；`verify_applied(NEW)` 按 `query_id` 回读签名记录，逐字段/哈希/指纹/绑定校验；存储缺失、损坏、签名不符、跨项目/change/task、旧指纹、重复策略一律拒绝。
2. **可信历史兼容（REQ-T2）**：新增仓库级 `openspec/legacy-registry.json`，条目按 change + 工作区 + 能力子集签名登记；`.openspec.yaml` 只能“请求”兼容，不能授权；未登记/过期/绑定不匹配/密钥不可用时强制能力全部启用。
3. **可解释引用证据（REQ-T3）**：Python 用 `ast`，其他语言用保守语法规则区分声明/构造/调用/静态调用/类型引用/注入/继承/接口实现/组合/委托；存在同名声明、仅弱类型引用或无法判定时拒绝或要求人工复核。
4. **入口接线（REQ-T4）**：`workflow_ctl` 候选应用、`flow_gate` codebase-aware、`verify.py reuse-first` 统一使用可信校验；能力解析继续由所有入口共用 `capabilities.resolve`。

## 3. Alternative Approaches Considered

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| A 现有模块最小修复 + 签名存储/登记 | 不推倒重来、保留冻结契约 | 改动可控、可逐项回归 | 需维护密钥与登记 | 高 | 采纳 | 出现无法在现有模块内闭环的入口 |
| B 引入独立证据服务/数据库 | 集中治理 | 概念统一 | 新增基础设施与迁移，违反最小修复 | 中 | 否决 | 若证据量或跨机共享成为真实需求 |
| C 仅加强正则/字段校验 | 成本最低 | 快 | 无法阻止整段伪造，复现缺陷仍在 | 高 | 否决 | 不适用 |

## 4. Non-Goals

- 不删除 legacy 兼容支持；只把授权来源从自声明改为可信登记。
- 不修改历史归档、既有冻结契约或 A01–A12 原文；不新建 A13。
- 不把 HMAC 描述为“证明用户身份”；只声明受控密钥签发与数据未被篡改。
- 不宣称同机同权限复制密钥/登记的剩余风险已密码学消除。

## 5. Impact

- 行为收紧：旧 NEW 分析没有可信记录时会被拒；必须重新执行真实搜索。
- 兼容窗口：本仓库当前无真实 legacy change；空登记即“无人可自称旧 change”。
- 可运维：新增 `legacy_ctl.py list|verify|add` 与证据存储路径。
