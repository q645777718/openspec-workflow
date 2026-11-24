# Proposal: requirement-ambiguity-mapping

**Change**: `requirement-ambiguity-mapping`
**前置**: 无

| 项 | 内容 |
|----|------|
| 交付 | clarify 歧义扫描/示例映射/问题召回；ambiguity-scan 校验；clarify 来源枚举；规则层接线 |
| 不做 | 不重写 grill-with-docs；不改上游技能；不做完整 Event Storm |

### 1.0 源材料条目清单

- `A1`：templates/clarify.md 新增 §2′ 歧义扫描（8 类、适用条件、处置）
- `A2`：templates/clarify.md 新增 §2″ 示例映射（P0 REQ 例子）
- `A3`：templates/clarify.md §3 来源枚举固定 + Agent 推断纪律
- `A4`：templates/clarify.md §7 问题召回双统计
- `A5`：docs/examples/order-export/clarify.md 同步可读示例
- `A6`：templates/proposal.md §7 维度 4 改为引用 §2′ 摘要
- `A7`：templates/requirements-decomposition.md §8 业务解释歧义维度
- `A8`：verify.py ambiguity-scan（advisory）八件套 + clarify 两条 fatal
- `A9`：WORKFLOW/AGENTS/glossary 接线 + selftest 三坏样本
- `A10`：本 change 用新模板产出 clarify；commands 39/39

### 1.1 全量映射表

| 源条目 | 内容 | 三态 | 落点/依据 |
|--------|------|------|-----------|
| A1 | §2′ 歧义扫描 | 本次纳入 | templates/clarify.md §2′ |
| A2 | §2″ 示例映射 | 本次纳入 | templates/clarify.md §2″ |
| A3 | 来源枚举 | 本次纳入 | templates/clarify.md §3；verify clarify |
| A4 | 问题召回双统计 | 本次纳入 | templates/clarify.md §7 |
| A5 | order-export 示例 | 本次纳入 | docs/examples/order-export/clarify.md |
| A6 | proposal 维度 4 | 本次纳入 | templates/proposal.md §7 |
| A7 | 拆解 §8 | 本次纳入 | templates/requirements-decomposition.md §8 |
| A8 | ambiguity-scan | 本次纳入 | scripts/verify.py |
| A9 | 规则接线 | 本次纳入 | WORKFLOW.md / AGENTS.md / docs/glossary.md |
| A10 | 本 change 自证 | 本次纳入 | openspec/changes/requirement-ambiguity-mapping/ |

> 原理上限登记：① 输入不可枚举（触发=散文需求无编号）— 本轮已编号化。② 源材料自身不完整（触发=业务域未给更多歧义实例）— 以指令落点为完备上限。

## 6. Explicit Non-Goals

- 不重写 grill-with-docs
- 不改上游技能正文
- 不做完整 Event Storm

## 7. 需求对抗清单（Phase 0 出口 · 随提案携带）

| # | 维度 | 问题 | 处置（改需求 / 接受假设 / 入 Non-Goals） |
|---|------|------|------------------------------------------|
| 1 | 隐含假设 | 是否所有 change 强制 §2′？ | 接受假设：仅未知度 medium/high 或风险 high/critical |
| 2 | 边界条件 | 来源「用户」旧值是否兼容？ | 改需求：枚举改为用户明确等四值；样例同步 |
| 3 | 验收可测 | ambiguity-scan 如何证明抓住缺节？ | 改需求：selftest 删 §2′ / 少 §7 计数 |
| 4 | 歧义表述 | 见 clarify §2′ 摘要：4 类 / 4 行 → Q1,Q2 | 接受假设：规则变更类以模板与量具为主 |
| 5 | NFR（性能/安全/…） | 扫描是否引入外部依赖？ | 入 Non-Goals：不引入 Spec Kit/Cucumber 运行时 |
