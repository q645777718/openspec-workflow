# Clarify: evidence-based-selection-order-redo

**Change**: `evidence-based-selection-order-redo`
**Owner**: product-manager（本 change）
**状态**: dor-ready

## 0. 需求画像

| 字段 | 值 |
|------|-----|
| 需求类型 | enhancement |
| 变更面 | API |
| 风险等级 | medium |
| 未知度 | medium |
| 必答维度 | 功能范围与行为, 集成与外部依赖, 边界与失败处理, 约束与权衡, 完成信号, 占位符/模糊表述 |
| 可 N/A 维度及理由 | 交互与 UX 流程: 无终端 UI；领域与数据模型: 无业务 DDL；非功能质量属性: advisory/可复跑由 QAS 覆盖；术语与一致性: 新术语入词汇表 |
| 本轮问题预算 | 4 |
| 停止条件 | 画像与 REQ 齐备；用户确认指令 B 为范围权威 |

## 0′. 方向锚

| 项 | 内容 | 来源（用户/假设） |
|----|------|-------------------|
| 谁 + 场景 | 架构师在 Phase 1 填选型矩阵；校验器在 G2 前复跑 | 用户 |
| 成功标准（可度量） | selection-order 绿；commands 41/41；selftest 三坏样本抓住；本 change §0 落本地优先 | 用户 |
| 非目标 | 不新开选型文档；不强制每次外查；不替代 ADR | 用户 |
| 硬约束 | Python 标准库；advisory 默认；单一权威落点；不改上游技能 | 用户 |

## 1. 需求对象卡

| 字段 | 内容 |
|------|------|
| 角色 | engineering-software-architect、主 Agent、CI |
| 任务/旅程 | 填 §0 → 本地判定 → 条件外查 → Spike → verify |
| 数据与实体 | 四步行、外查摘录、候选、Kill、Spike |
| 接口/集成 | verify.py selection-order / selection |
| 质量属性 | 可复跑、默认不误伤、strict 可升严 |
| 约束 | 不改 .opencode/skills/** |
| 未知 | 无阻断未知 |

## 1′. 需求条目

| REQ-ID | 需求陈述 | 来源（用户/推断/假设） | 优先级 | 验收信号 | 状态 |
|--------|----------|------------------------|--------|----------|------|
| REQ-SO | §0 四步行齐且退出条件非空 | 用户 | P0 | selection-order | done |
| REQ-LOCAL | 候选含沿用现状或最小扩展 | 用户 | P0 | selection + selection-order | done |
| REQ-EXT | ③ 未触发有理由；触发含「改变」 | 用户 | P0 | selection-order | done |
| REQ-SPIKE | Spike 未验证 ⇒ Kill 非空 | 用户 | P0 | selection-order | done |
| REQ-WIRE | 八件套 + 规则层 advisory 11 | 用户 | P0 | commands + selftest | done |
| REQ-NA | 非技术选型可 N/A 但须沿用判定句 | 用户 | P1 | selection-order | done |

## 2. 覆盖网格

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | 六条 REQ | 必答 | Clear | REQ-* |
| 2 | 领域与数据模型 | 业务实体 | N/A | Clear | N/A: 量具增强 |
| 3 | 交互与 UX 流程 | UI | N/A | Clear | N/A: 无 UI |
| 4 | 非功能质量属性 | 独立 SLO | 条件 | Clear | advisory/可复跑 |
| 5 | 集成与外部依赖 | verify 接线 | 必答 | Clear | REQ-WIRE |
| 6 | 边界与失败处理 | 缺§0/外查无改变/纯外部候选 | 必答 | Clear | selftest |
| 7 | 约束与权衡 | Non-Goals | 必答 | Clear | proposal |
| 8 | 术语与一致性 | 三新术语 | 条件 | Clear | glossary |
| 9 | 完成信号 | commands 41 | 必答 | Clear | DoR |
| 10 | 占位符/模糊表述 | TBD | 必答 | Clear | 无待补 |

## 2′. 歧义扫描

| # | 歧义类 | 候选缺口（原文 / 代码事实） | 为何两者都合理 | 变成例子（WHEN…THEN…） | 处置（Q-id / A-id / 接受） |
|---|--------|------------------------------|----------------|------------------------|---------------------------|
| 1 | 边界 | 「未触发」可否只写两字 | 可极简 vs 须理由 | WHEN ③ 仅写「未触发」THEN FAIL | Q1 |
| 2 | 术语 | 「改变」是否必须「改变哪个选择」全文 | 含「改变」即可 vs 须完整句 | WHEN 行含「改变 A→B」THEN PASS | A1 |
| 3 | 失败语义 | advisory 缺§0 非 strict 是否绿 | 默认不阻断 vs 升严 | WHEN 缺§0 且非 strict THEN PASS+ADVISORY | A2 |
| 4 | 度量 | N/A 是否豁免沿用句 | 整节 N/A vs ②仍须句 | WHEN N/A 无「沿用」THEN FAIL | Q2 |

## 2″. 示例映射

| 规则 ID | 规则（一句话） | 例子（WHEN…THEN…） | 待决问题 | 落到（Q-id / AS-id / Non-Goal） |
|---------|----------------|-------------------|----------|--------------------------------|
| REQ-SO | §0 四步齐 | WHEN 缺 ③ 行 THEN selection-order FAIL（strict） | 无 | AS-SO |
| REQ-EXT | 外查须改变 | WHEN ③ 有 https 外链无「改变」THEN FAIL | 无 | AS-EXT |
| REQ-LOCAL | 本地基线 | WHEN 候选仅 Kafka/Redis THEN selection FAIL | 无 | AS-LOCAL |
| REQ-SPIKE | 未验证⇔Kill | WHEN Spike 写「未验证」且 Kill=无 THEN FAIL | 无 | AS-SPIKE |
| REQ-WIRE | 双入口 | WHEN 命令表无 selection-order THEN commands FAIL | 无 | AS-WIRE |
| REQ-NA | N/A 沿用句 | WHEN N/A 理由无沿用 THEN FAIL | 无 | AS-NA |

## 3. 问题卡

| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 | 默认假设（若用户不答） | 优先级 |
|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|------------------------|--------|
| Q1 | ③「未触发」是否必须带理由后缀 | 机判严格度 | design/verify | 3 | 2 | 6 | 必须 `未触发: 理由` | 仅「未触发」 | 必须 `未触发: 理由` | 用户明确 | 同 A | P0 |
| Q2 | N/A 是否仍须沿用判定句 | N/A 出口 | selection-matrix | 4 | 2 | 8 | 须含「沿用」 | 豁免 | 须含「沿用」 | 用户明确 | 同 A | P0 |

## 4. 假设

见 assumptions.md（同仓权威）。

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 「改变」子串足以机判外查纪律 | 指令示例 | 需改校验器为完整句式 | selftest 外查样本 | engineering-backend-architect | open | 2026-12-15 |
| A2 | order-export 样例作正样本基线仍适用 | 既有夹具 | 更新 _seed_cc_change | selftest 正样本 | engineering-backend-architect | validated | 2026-12-15 |

## 5. 决策账本

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |
|----|------|------|------|----------|------|
| D1 | 分级 | advisory + --strict | 用户明确 | spec / verify | decided |
| D2 | 预落模板 | 并入本 change 承接 | 接受推荐 | design / ops | decided |
| D3 | 选型文档体系 | 不新开第二套 | 用户明确 | spec / design | decided |

## 6. DoR

- [x] 网格无未处置 Missing
- [x] 高影响问题已关闭
- [x] 假设有影响与验证
- [x] 验收可测
- [x] 非目标明确
- [x] 决策账本可追溯
- [x] 需求画像已定
- [x] REQ 条目已编号

## 7. 问题召回双统计

| 指标 | 计数 | 清单（可写「无」） |
|------|------|-------------------|
| 漏问 | 0（已核对） | 无 |
| 加戏 | 0（已核对） | 无 |
