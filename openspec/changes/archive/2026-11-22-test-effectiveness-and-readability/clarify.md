# Clarify: test-effectiveness-and-readability

**Change**: `test-effectiveness-and-readability`
**Owner**: product-manager（本 change）
**状态**: dor-ready

## 0. 需求画像

| 字段 | 值 |
|------|-----|
| 需求类型 | enhancement |
| 变更面 | API |
| 风险等级 | medium |
| 未知度 | low |
| 必答维度 | 功能范围与行为, 集成与外部依赖, 边界与失败处理, 约束与权衡, 完成信号, 占位符/模糊表述 |
| 可 N/A 维度及理由 | 交互与 UX 流程: 无终端用户 UI；领域与数据模型: 无业务持久化实体；非功能质量属性: 无独立 SLO，可复跑/advisory 由 QAS 覆盖；术语与一致性: 机制术语沿用词汇表 |
| 本轮问题预算 | 6 |
| 停止条件 | 画像与 REQ 齐备且 DoR 全勾 |

## 0′. 方向锚

| 项 | 内容 | 来源（用户/假设） |
|----|------|-------------------|
| 谁 + 场景 | 主 Agent / 实现者 / 测试一体化 / 审查员；CI 跑 verify | 用户 |
| 成功标准（可度量） | test-evidence/quality-metrics 可复跑；默认 advisory；`--strict` 升 FAIL；selftest 绿 | 用户 |
| 非目标 | 不升 fatal gate-id；不硬编码语言栈；无第三方依赖；未授权不改运行时副本 | 用户 |
| 硬约束 | Python 标准库；WIP=1；新语义先 advisory | 用户 |

## 1. 需求对象卡

| 字段 | 内容 |
|------|------|
| 角色 | 主 Agent、testing-integration、code-reviewer、CI |
| 任务/旅程 | 写策略→跑测→填 test-results→填 quality-metrics→verify→审查引用 |
| 数据与实体 | 覆盖矩阵行、测试结果明细、质量度量行 |
| 接口/集成 | verify.py test-evidence / quality-metrics / coverage / refactor-log / all |
| 质量属性 | 可复跑、默认不误伤、strict 可升严 |
| 约束 | stdlib；advisory 默认；语言无关命令 |
| 未知 | 目标仓具体 lint 命令（允许 N/A） |

## 1′. 需求条目

| REQ-ID | 需求陈述 | 来源（用户/推断/假设） | 优先级 | 验收信号 | 状态 |
|--------|----------|------------------------|--------|----------|------|
| REQ-RESULTS | test-results 汇总含命令/时间/结果；明细含测试 ID↔结果 | 用户 | P0 | verify.py test-evidence | done |
| REQ-STRATEGY | test-strategy §5 含覆盖率频率/变异/属性/CI/flaky | 用户 | P0 | 模板节齐全 | done |
| REQ-EVIDENCE | coverage passing 可追到 test-results；禁占位；G3 下 P0 不得全 planned；gap 须 owner+处置 | 用户 | P0 | test-evidence + coverage | done |
| REQ-METRICS | quality-metrics 固定五行；命令+频率+结果或 N/A:理由 | 用户 | P0 | quality-metrics | done |
| REQ-REVIEW | review-report 含代码质量度量节 | 用户 | P1 | 模板节存在 | done |
| REQ-WIRE | 接线 ALL_CHECKS/命令表/AGENTS advisory/config/selftest | 用户 | P0 | commands + selftest | done |

## 2. 覆盖网格

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | 六条 REQ | 必答 | Clear | REQ-*；proposal |
| 2 | 领域与数据模型 | 业务实体 | N/A | Clear | N/A: 量具增强，无 DDL |
| 3 | 交互与 UX 流程 | UI | N/A | Clear | N/A: 无 UI |
| 4 | 非功能质量属性 | 独立 SLO | 条件 | Clear | 可复跑/advisory；QAS 见 design |
| 5 | 集成与外部依赖 | verify 接线 | 必答 | Clear | REQ-WIRE |
| 6 | 边界与失败处理 | 占位/缺行/全 planned | 必答 | Clear | B- 样本 |
| 7 | 约束与权衡 | stdlib/advisory | 必答 | Clear | 方向锚 |
| 8 | 术语与一致性 | 新术语 | 条件 | Clear | 沿用词汇表 |
| 9 | 完成信号 | selftest+接线 | 必答 | Clear | DoR/DoD |
| 10 | 占位符/模糊表述 | TBD | 必答 | Clear | 无待补 |

## 3. 问题卡

| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 | 默认假设（若用户不答） | 优先级 |
|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|------------------------|--------|
| Q1 | test-evidence/quality-metrics 默认分级？ | gate 分级 | AGENTS/verify | 5 | 1 | 5 | advisory + `--strict` | 直接 fatal gate-id | **A** | 用户 | A | P0 |
| Q2 | 是否硬编码 Java 命令？ | 语言绑定 | quality-metrics | 5 | 1 | 5 | 项目自提供命令 | 写死 Java 工具链 | **A** | 用户 | A | P0 |
| Q3 | G3 是否纳入新 evidence 文件？ | 哈希覆盖 | config | 4 | 1 | 4 | 落在 evidence/** 并集 | 另开静态 paths | **A** | 用户 | A | P0 |
| Q4 | passing 是否禁止（示例）占位？ | 假绿防护 | coverage | 5 | 1 | 5 | 禁止并 selftest | 仅人工提醒 | **A** | 用户 | A | P0 |
| Q5 | refactor 空泛自述如何处置？ | 收口纪律 | refactor-log | 3 | 1 | 3 | ADVISORY 不单独 FAIL | 直接 FAIL | **A** | 用户 | A | P1 |
| Q6 | 跨能力交互如何成文？ | 拆解出口 | requirements-decomposition | 4 | 1 | 4 | WHEN→THEN 小表 | 声明无联动 | **A** | 用户 | A | P0 |

## 4. 假设

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | stdlib 足够解析 markdown 表 | 既有 verify.py | 功能残缺 | py_compile + selftest | engineering-backend-architect | validated | 2026-12-15 |
| A2 | 项目能提供度量命令或合法 N/A | 语言无关设计 | 度量行空 | quality-metrics 检查 | engineering-backend-architect | open | 2026-12-15 |
| A3 | 未授权不同步运行时副本可降级 | A/B 先例 | 死文档 | DoD 降级声明 | 主 Agent | validated | 2026-12-15 |

## 5. 决策账本

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |
|----|------|------|------|----------|------|
| D1 | 门禁分级 | advisory + `--strict`；不新增 fatal gate-id | 用户 | spec / AGENTS / verify | decided |
| D2 | 语言绑定 | 命令由项目提供；禁硬编码栈 | 用户 | design / AS / ops | decided |
| D3 | G3 覆盖 | evidence 新文件落在 evidence/** 并集 | 用户 | config / contract | decided |
| D4 | 假绿防护 | passing 禁（示例）；须追 test-results | 用户 | coverage / test-evidence | decided |
| D5 | refactor 空泛 | ADVISORY 行；不单独 FAIL | 用户 | design / ops | decided |
| D6 | 运行时副本 | 未授权降级；本轮用户一路归档已同步 | 用户 | spec / ops | decided |

## 6. DoR

- [x] 网格无未处置 Missing
- [x] 高影响问题已关闭
- [x] 假设有影响与验证
- [x] 验收可测
- [x] 非目标明确
- [x] 决策账本可追溯
- [x] 需求画像已定
- [x] REQ 条目已编号
