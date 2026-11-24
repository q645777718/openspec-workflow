# Selection Matrix: evidence-based-selection-order-redo

**Change**: `evidence-based-selection-order-redo`
**Owner**: engineering-software-architect
**决策对象**: 如何强制选型顺序（本地优先）而不新开文档体系

## 0. 选型顺序（四步闸）

> **默认本地优先**。外查只在有缺口时发生，且每项外查必须回答「改变哪个选择」。

| 步 | 动作 | 退出条件 | 本次证据（命令 / 路径 / 链接） | 缺口与去向 |
|----|------|----------|--------------------------------|------------|
| ① | 明确决定因素：可机判、可复跑、不新开文档 | 硬约束可判定不合格 | 指令 B Non-Goals；clarify 硬约束 | 无 |
| ② | 查本地实现：先查本地状态表（既有 templates/selection-matrix §0、check_selection、AGENTS 结构）再决定是否外查；沿用现状=无顺序闸；最小扩展=§0+advisory | 本地基线判定完成（有依赖≠适用） | `rg selection-order scripts/verify.py`；`rg "选型顺序" templates/selection-matrix.md` | 无（未触发③） |
| ③ | 有缺口再外查 | 未触发: 本地两候选已满足硬约束，结论不依赖外部版本行为 | 未触发: 本地基线足够 | 无 |
| ④ | 最小实验定案 | 假设已验证：selftest 三坏样本抓住 | `python3 scripts/verify.py selftest` 摘要见 evidence/selection/ | 若误伤正样本过多 → 收窄机判 |

## 1. 评价标准

| 标准 | 来源（QAS/约束） | 权重 | 硬/软 | 说明 |
|------|------------------|------|-------|------|
| 可机判本地优先 | 硬约束 | — | 硬 | 缺 §0 / 纯外部候选可检出 |
| 不新开文档体系 | Non-Goals | — | 硬 | 只扩既有 selection-matrix |
| 默认可复跑 | QAS-1 | 5 | 软 | selftest + commands |
| 写作成本 | 约束与权衡 | 3 | 软 | 模板字段增量 |
| 误伤风险 | 运维 | 4 | 软 | advisory 默认 |

## 2. 候选

| 候选 | 做法 | 优点 | 失败模式 | 运维成本 | 迁移成本 | 可逆性 |
|------|------|------|----------|----------|----------|--------|
| 沿用现状·无顺序闸 | 仅靠既有 selection 加权表 | 零改动 | 外查无纪律；NameError 半截残留 | 低 | 低 | 可逆 |
| A 最小扩展·§0+advisory | 四步闸 + selection-order | 可复跑 | 形状≠真实选型质量 | 低 | 低 | 可逆 |
| B 新开选型手册站点 | 独立 docs 体系 | 叙述完整 | 违反 Non-Goals；双真相 | 高 | 高 | 难逆 |

## 3. 加权评分

| 标准 | 权重 | A | B |
|------|------|---|---|
| 默认可复跑 | 5 | 5 | 3 |
| 误伤风险 | 4 | 4 | 2 |
| 写作成本 | 3 | 4 | 1 |
| **加权分** | — | 53 | 26 |

## 4. 敏感性

A 稳胜；仅当「写作成本」权重升到 5 且 A 得分降到 1 时接近，仍不翻转。

## 5. Kill criteria

- 引入第二套选型文档体系 ⇒ 淘汰 B
- 无法机判「本地基线缺失」⇒ 淘汰沿用现状
- 把 advisory 升 fatal 且无语义审查通道 ⇒ 本 change 范围外（不采纳）

## 6. Spike（目标/方法/结果/结论）

- **目标**: 证伪「补 check_selection_order 会误伤 order-export 正样本」
- **方法**: 更新样例候选含沿用/最小扩展；跑 selection-order --strict + selftest 三坏样本
- **结果**: 见 evidence/selection/
- **结论**: 推进候选 A

## 7. ADR（链接/决策/Consequences/Revisit Triggers）

- **链接**: `openspec/changes/evidence-based-selection-order-redo/adr/0001-selection-order.md`
- **决策**: 采用最小扩展（§0 + selection-order advisory）
- **Consequences**: 活动 change 须填 §0；N/A 须含沿用句
- **Revisit Triggers**: selftest 正样本持续红；业务仓大规模误伤
