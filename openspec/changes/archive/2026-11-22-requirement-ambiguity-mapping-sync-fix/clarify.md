# Clarify: requirement-ambiguity-mapping-sync-fix

**Change**: `requirement-ambiguity-mapping-sync-fix`
**Owner**: product-manager
**状态**: dor-ready

## 0. 需求画像

| 字段 | 值 |
|------|-----|
| 需求类型 | bugfix |
| 变更面 | API |
| 风险等级 | low |
| 未知度 | low |
| 必答维度 | 功能范围与行为, 边界与失败处理, 约束与权衡, 完成信号, 占位符/模糊表述 |
| 可 N/A 维度及理由 | 交互与 UX: 无 UI；领域与数据模型: 无 DDL；非功能: 无独立 SLO；集成: 仅索引/量具；术语: 沿用词汇表 |
| 本轮问题预算 | 3 |
| 停止条件 | 五条收口落地 |

## 0′. 方向锚

| 项 | 内容 | 来源（用户/假设） |
|----|------|-------------------|
| 谁 + 场景 | 主 Agent 收口 A 的 G5 | 用户 |
| 成功标准 | INDEX 有行；status=synced；VM 与正文一致；DoD 全勾；selftest 三新样本绿；QC 模板形状；all/strict 绿 | 用户 |
| 非目标 | 不重做 A；不改归档；不启动 D | 用户 |
| 硬约束 | 归档只读；单一权威 | 用户 |

## 1. 需求对象卡

| 字段 | 内容 |
|------|------|
| 角色 | 主 Agent / technical-writer |
| 任务/旅程 | 修共享规约 → 增 selftest → 写 QC/证据 → verify → 归档 |
| 数据与实体 | INDEX 行、VM 分级、DoD |
| 接口/集成 | verify selftest / all |
| 质量属性 | 可复跑 |
| 约束 | 不改 .opencode/skills |
| 未知 | 无 |

## 1′. 需求条目

| REQ-ID | 需求陈述 | 来源（用户/推断/假设） | 优先级 | 验收信号 | 状态 |
|--------|----------|------------------------|--------|----------|------|
| REQ-INDEX | INDEX 登记 | 用户 | P0 | INDEX 有行 | done |
| REQ-STATUS | status=synced | 用户 | P0 | frontmatter | done |
| REQ-GRADE | VM 与正文一致 | 用户 | P0 | advisory 三行 | done |
| REQ-SAMPLES | 三坏样本 | 用户 | P0 | selftest | done |
| REQ-QC | QC 形状+证据命令 | 用户 | P0 | 模板节 | done |

## 2. 覆盖网格

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | 五条 F | 必答 | Clear | proposal |
| 2 | 领域与数据模型 | DDL | N/A | Clear | N/A: 无 |
| 3 | 交互与 UX 流程 | UI | N/A | Clear | N/A: 无 |
| 4 | 非功能质量属性 | SLO | N/A | Clear | N/A: 量具收口 |
| 5 | 集成与外部依赖 | — | N/A | Clear | N/A: 无新依赖 |
| 6 | 边界与失败处理 | 样本漏检 | 必答 | Clear | selftest |
| 7 | 约束与权衡 | 归档只读 | 必答 | Clear | Non-Goals |
| 8 | 术语与一致性 | — | N/A | Clear | N/A: 无新术语 |
| 9 | 完成信号 | all 绿 | 必答 | Clear | DoD |
| 10 | 占位符/模糊表述 | — | 必答 | Clear | 无 |

## 2′. 歧义扫描

> N/A: 未知度 low 且风险 low — 收口范围由用户五条写死，无双合理解释分叉。

## 2″. 示例映射

| 规则 ID | 规则（一句话） | 例子（WHEN…THEN…） | 待决问题 | 落到（Q-id / AS-id / Non-Goal） |
|---------|----------------|-------------------|----------|--------------------------------|
| REQ-INDEX | INDEX 必有行 | WHEN 打开 INDEX THEN 可见 #19 requirement-ambiguity-mapping | 无 | AS-INDEX |
| REQ-STATUS | status=synced | WHEN 读共享 frontmatter THEN status=synced | 无 | AS-STATUS |
| REQ-GRADE | VM=advisory | WHEN 读 AM-R1-1 THEN 分级=advisory | 无 | AS-GRADE |
| REQ-SAMPLES | 三坏样本抓住 | WHEN 跑 selftest THEN 同类/P0/坏例子三行抓住 | 无 | AS-SAMPLES |
| REQ-QC | QC 有机械表 | WHEN 读 qc-report THEN 含 Mechanical checks 表 | 无 | AS-QC |

## 3. 问题卡

> **来源**列枚举固定为 `{用户明确, 系统现状, Agent 推断, 接受推荐}`。

| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 | 默认假设（若用户不答） | 优先级 |
|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|------------------------|--------|
| Q1 | VM 改 advisory 还是改正文为 fatal？ | 分级唯一 | spec | 5 | 1 | 5 | 与 AGENTS advisory 对齐 | 升 fatal gate | **A** | 用户明确 | A | P0 |

## 4. 假设

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 不改 AGENTS/WORKFLOW/glossary ⇒ revision 不变 | revision_set | 误同步 | verify revision | 主 Agent | validated | 2026-12-01 |
| A2 | 双路径纳入 invariants 使 copies 默认可复跑 | 用户建议 | SKIP | verify copies | 主 Agent | validated | 2026-12-01 |

## 5. 决策账本

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |
|----|------|------|------|----------|------|
| D1 | 分级对齐 | AM-R1/R2/R4=advisory | 用户 | spec | decided |
| D2 | 归档只读 | 新 change 收口 | 用户 | design / ops | decided |
| D3 | copies 配置 | invariants 双路径 | 用户 | ops / test | decided |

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
| 漏问 | 0（已核对） | 无 — 用户五条已枚举 |
| 加戏 | 0（已核对） | 无 |
