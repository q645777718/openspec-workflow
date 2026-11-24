# Clarify: requirement-ambiguity-mapping

**Change**: `requirement-ambiguity-mapping`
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
| 可 N/A 维度及理由 | 交互与 UX 流程: 无终端 UI；领域与数据模型: 无业务 DDL；非功能质量属性: 可复跑/advisory 由 QAS 覆盖；术语与一致性: 新术语入词汇表 |
| 本轮问题预算 | 6 |
| 停止条件 | 画像与 REQ 齐备且 DoR 全勾；用户确认一路归档 |

## 0′. 方向锚

| 项 | 内容 | 来源（用户/假设） |
|----|------|-------------------|
| 谁 + 场景 | 主 Agent / product-manager 在 Phase 0 澄清；校验器在 G0 前复跑 | 用户 |
| 成功标准（可度量） | ambiguity-scan 与 clarify 双绿；commands 39/39；selftest 三坏样本抓住；本 change clarify 含 §2′/§2″/§7 | 用户 |
| 非目标 | 不重写 grill-with-docs；不改上游技能；不做 Event Storm | 用户 |
| 硬约束 | Python 标准库；advisory 默认；单一权威落点 | 用户 |

## 1. 需求对象卡

| 字段 | 内容 |
|------|------|
| 角色 | product-manager、主 Agent、CI |
| 任务/旅程 | 填 clarify → 歧义扫描 → 示例映射 → 召回统计 → verify |
| 数据与实体 | 歧义行、示例行、问题卡来源、召回计数 |
| 接口/集成 | verify.py ambiguity-scan / clarify |
| 质量属性 | 可复跑、默认不误伤、strict 可升严 |
| 约束 | 不改 .opencode/skills/** |
| 未知 | 无阻断未知 |

## 1′. 需求条目

| REQ-ID | 需求陈述 | 来源（用户/推断/假设） | 优先级 | 验收信号 | 状态 |
|--------|----------|------------------------|--------|----------|------|
| REQ-SCAN | §2′ 适用时 ≥4 行 ≥2 类；例子含 WHEN/THEN；处置落到 Q/A/接受 | 用户 | P0 | ambiguity-scan | done |
| REQ-EXMAP | 每个 P0 REQ ≥1 可判定例子 | 用户 | P0 | ambiguity-scan | done |
| REQ-SRC | 问题卡来源 ∈ 四枚举；Agent 推断须答或转假设 | 用户 | P0 | clarify | done |
| REQ-RECALL | §7 漏问与加戏双计数存在 | 用户 | P0 | ambiguity-scan | done |
| REQ-WIRE | 八件套接线 + 规则层 advisory | 用户 | P0 | commands + selftest | done |
| REQ-XREF | proposal 维度 4 引用摘要；拆解 §8 维度 | 用户 | P1 | 模板存在 | done |

## 2. 覆盖网格

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | 六条 REQ | 必答 | Clear | REQ-*；proposal |
| 2 | 领域与数据模型 | 业务实体 | N/A | Clear | N/A: 量具增强，无 DDL |
| 3 | 交互与 UX 流程 | UI | N/A | Clear | N/A: 无 UI |
| 4 | 非功能质量属性 | 独立 SLO | 条件 | Clear | 可复跑/advisory；QAS 见 design |
| 5 | 集成与外部依赖 | verify 接线 | 必答 | Clear | REQ-WIRE |
| 6 | 边界与失败处理 | 缺节/越域/少计数 | 必答 | Clear | selftest 三坏样本 |
| 7 | 约束与权衡 | 不改上游技能 | 必答 | Clear | Non-Goals |
| 8 | 术语与一致性 | 三新术语 | 条件 | Clear | glossary |
| 9 | 完成信号 | selftest+commands 39 | 必答 | Clear | DoR/DoD |
| 10 | 占位符/模糊表述 | TBD | 必答 | Clear | 无待补 |

## 2′. 歧义扫描

| # | 歧义类 | 候选缺口（原文 / 代码事实） | 为何两者都合理 | 变成例子（WHEN…THEN…） | 处置（Q-id / A-id / 接受） |
|---|--------|------------------------------|----------------|------------------------|---------------------------|
| 1 | 边界 | 「适用」含不含风险 medium | medium 既可扫亦可免 | WHEN 风险=medium 且未知度=low THEN 允许 N/A+理由 | Q1 |
| 2 | 术语 | 「接受」是否等于接受推荐 | 处置列 vs 来源列 | WHEN 处置写「接受」THEN 不要求来源=接受推荐 | Q2 |
| 3 | 失败语义 | advisory 缺节非 strict 是否算绿 | 默认不阻断 vs 升严失败 | WHEN 缺 §2′ 且非 strict THEN PASS+ADVISORY；strict THEN FAIL | A1 |
| 4 | 度量 | 「≥2 类」按行还是按去重类 | 重复类是否凑数 | WHEN 4 行同属「术语」THEN 类数=1 不合格 | Q3 |

## 2″. 示例映射

| 规则 ID | 规则（一句话） | 例子（WHEN…THEN…） | 待决问题 | 落到（Q-id / AS-id / Non-Goal） |
|---------|----------------|-------------------|----------|--------------------------------|
| REQ-SCAN | 适用时扫描表齐备 | WHEN 未知度=medium THEN §2′≥4 行且 ≥2 类 | 无 | AS-SCAN |
| REQ-EXMAP | P0 必有可判定例子 | WHEN 存在 P0 REQ-X THEN §2″ 含 REQ-X 的 WHEN/THEN | 无 | AS-EX |
| REQ-SRC | 来源越域失败 | WHEN 来源=猜测 THEN clarify FAIL | 无 | Q2 |
| REQ-RECALL | 双计数必在 | WHEN 删「加戏」行 THEN ambiguity-scan strict FAIL | 无 | AS-RECALL |
| REQ-WIRE | 命令表含子命令 | WHEN 跑 commands THEN 差集空且含 ambiguity-scan | 无 | AS-WIRE |

## 3. 问题卡

> **来源**列枚举固定为 `{用户明确, 系统现状, Agent 推断, 接受推荐}`。

| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 | 默认假设（若用户不答） | 优先级 |
|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|------------------------|--------|
| Q1 | 风险 medium 是否强制 §2′？ | 适用条件 | clarify / verify | 4 | 1 | 4 | 仅 unknown medium/high 或 risk high/critical | medium 一律强制 | **A**（与指令一致） | 用户明确 | A | P0 |
| Q2 | 旧来源「用户」是否继续合法？ | 枚举迁移 | clarify / 样例 | 5 | 1 | 5 | 改为用户明确并同步样例 | 兼容别名 | **A** | 用户明确 | A | P0 |
| Q3 | 类数如何计数？ | 去重口径 | ambiguity-scan | 3 | 1 | 3 | 按歧义类去重 | 按行数 | **A** | 接受推荐 | A | P1 |
| Q4 | advisory 默认是否保留？ | 门禁分级 | AGENTS / verify | 5 | 1 | 5 | advisory + --strict | 直接 fatal | **A** | 用户明确 | A | P0 |

## 4. 假设

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | advisory 默认 + strict 升严足够 | 既有 intake/trace 模式 | 误伤绿仓 | selftest soft/strict | engineering-backend-architect | validated | 2026-12-15 |
| A2 | 样例 order-export 同步后正样本可过 | _seed_cc_change 拷贝样例 | 能力补全正样本红 | selftest 正样本 | engineering-backend-architect | validated | 2026-12-15 |
| A3 | 不改上游技能不影响本能力 | Non-Goals | 技能漂移误责 | verify.py skills | 主 Agent | validated | 2026-12-15 |

## 5. 决策账本

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |
|----|------|------|------|----------|------|
| D1 | 适用条件 | unknown medium/high 或 risk high/critical | 用户 | spec / design / test | decided |
| D2 | 来源枚举 | 四值；旧「用户」不再合法 | 用户 | design / AS / test | decided |
| D3 | 门禁分级 | advisory + --strict | 用户 | spec / AGENTS / verify | decided |
| D4 | 类数口径 | 按歧义类去重 | 接受推荐 | design / test | decided |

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
| 漏问 | 0（已核对） | 无 — 指令已枚举落点 |
| 加戏 | 0（已核对） | 无 |
