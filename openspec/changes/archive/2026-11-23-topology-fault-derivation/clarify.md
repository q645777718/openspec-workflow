# Clarify: topology-fault-derivation

**Change**: `topology-fault-derivation`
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
| 停止条件 | 画像与 REQ 齐备；用户确认指令 C 为范围权威 |

## 0′. 方向锚

| 项 | 内容 | 来源（用户/假设） |
|----|------|-------------------|
| 谁 + 场景 | 测试/架构在 Phase 1–3 填 test-strategy；校验器在 G3 前复跑 | 用户 |
| 成功标准（可度量） | fault-derivation 绿；commands 42/42；selftest 三坏样本抓住；本 change §4′ 七信号齐 | 用户 |
| 非目标 | 不引入 Temporal；不强制全做系统测试；不重复定义 10 类边界 | 用户 |
| 硬约束 | Python 标准库；advisory 默认；单一权威落点；不改上游技能 | 用户 |

## 1. 需求对象卡

| 字段 | 内容 |
|------|------|
| 角色 | testing-integration、主 Agent、CI |
| 任务/旅程 | 填 §4′ → 反向验证 → verify |
| 数据与实体 | S1–S7、变异行、AS-id |
| 接口/集成 | verify.py fault-derivation |
| 质量属性 | 可复跑、默认可观察断言、strict 可升严 |
| 约束 | 不改 .opencode/skills/**；不引入 Temporal |
| 未知 | 无阻断未知 |

## 1′. 需求条目

| REQ-ID | 需求陈述 | 来源（用户/推断/假设） | 优先级 | 验收信号 | 状态 |
|--------|----------|------------------------|--------|----------|------|
| REQ-FD-1 | §4′ S1–S7 逐行齐；触发证据/层次/AS-id 合规，或合法 N/A | 用户 | P0 | fault-derivation | done |
| REQ-FD-2 | 断言可观察；禁 flaky 措辞 | 用户 | P0 | fault-derivation | done |
| REQ-FD-3 | 触发时 §4″ ≥1 且结论=抓住 | 用户 | P0 | fault-derivation | done |
| REQ-FD-4 | 校验器接入 ALL_CHECKS/selftest；规则/词汇表/命令表接线；revision 对齐 | 用户 | P0 | commands + selftest | done |

## 2. 覆盖网格

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | 六条 REQ | 必答 | Clear | REQ-* |
| 2 | 领域与数据模型 | 业务实体 | N/A | Clear | N/A: 量具增强 |
| 3 | 交互与 UX 流程 | UI | N/A | Clear | N/A: 无 UI |
| 4 | 非功能质量属性 | 独立 SLO | 条件 | Clear | advisory/可复跑 |
| 5 | 集成与外部依赖 | verify 接线 | 必答 | Clear | REQ-WIRE |
| 6 | 边界与失败处理 | 缺行/flaky/未抓住 | 必答 | Clear | selftest |
| 7 | 约束与权衡 | Non-Goals | 必答 | Clear | proposal |
| 8 | 术语与一致性 | 三新术语 | 条件 | Clear | glossary |
| 9 | 完成信号 | commands 42 | 必答 | Clear | DoR |
| 10 | 占位符/模糊表述 | TBD | 必答 | Clear | 无待补 |

## 2′. 歧义扫描

| # | 歧义类 | 候选缺口（原文 / 代码事实） | 为何两者都合理 | 变成例子（WHEN…THEN…） | 处置（Q-id / A-id / 接受） |
|---|--------|------------------------------|----------------|------------------------|---------------------------|
| 1 | 边界 | 「高风险」是否强制触发全部七信号 | 高风险可全未触发 vs 须至少一触发 | WHEN 风险=高且七行皆未触发:理由 THEN PASS | A1 |
| 2 | 术语 | 「抓住」是否允许同义「已抓住」 | 严格字面 vs 同义 | WHEN 结论写「已抓住」THEN FAIL | Q1 |
| 3 | 失败语义 | advisory 缺节非 strict 是否绿 | 默认不阻断 vs 升严 | WHEN 缺 §4′ 且非 strict THEN PASS+ADVISORY | A2 |
| 4 | 度量 | AS-id 列写 N/A: 未触发是否算可解析 | 未触发行允许 N/A | WHEN 未触发行 AS=N/A: 未触发 THEN PASS | 接受 |

## 2″. 示例映射

| 规则 ID | 规则（一句话） | 例子（WHEN…THEN…） | 待决问题 | 落到（Q-id / AS-id / Non-Goal） |
|---------|----------------|-------------------|----------|--------------------------------|
| REQ-FD-1 | 七信号与字段齐 | WHEN 缺 S3 行或层次写 L4 THEN fault-derivation FAIL（strict） | 无 | AS-FD-1 |
| REQ-FD-2 | 禁 flaky | WHEN 断言含「线程刚好醒来」THEN FAIL | 无 | AS-FD-1 |
| REQ-FD-3 | 须抓住 | WHEN §4″ 结论=未抓住 THEN FAIL | 无 | AS-FD-2 |
| REQ-FD-4 | 双入口与运行时 | WHEN 命令表漏行或 revision 不一致 THEN commands/revision FAIL | 无 | AS-FD-3 |

## 3. 问题卡

| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 | 默认假设（若用户不答） | 优先级 |
|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|------------------------|--------|
| Q1 | 「抓住」是否必须字面 | 机判严格度 | verify | 3 | 2 | 6 | 仅「抓住」 | 允许同义 | 仅「抓住」 | 用户明确 | 同 A | P0 |

## 4. 假设

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 高风险可七行皆未触发若均有理由 | 指令允许未触发+理由 | 需强制≥1 触发 | selftest 好样本 | engineering-backend-architect | open | 2026-12-20 |
| A2 | order-export 夹具整表 N/A 足够 | 既有夹具 | 更新 _seed | selftest 正样本 | engineering-backend-architect | validated | 2026-12-20 |

## 5. 决策账本

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |
|----|------|------|------|----------|------|
| D1 | 分级 | advisory + --strict | 用户明确 | spec / test | decided |
| D2 | Temporal | 不引入 | 用户明确 | spec / design（Non-Goals 节） | decided |
| D3 | Phase3 fatal 形状 | 5→6 | 接受推荐 | spec / contract（Phase 3 检查项） | decided |
| D4 | 10 类边界 | 不重复定义 | 用户明确 | AS（样本指针） / spec | decided |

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
