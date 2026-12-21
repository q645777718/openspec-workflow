# Proposal: delta-parity

> 扫读摘要（30 秒版）：变更规格增量机器读不出「增/改/删」，发布不自动合并回事实源。
> 本 change 用上游操作头（ADDED/MODIFIED/REMOVED）补增量层，ship 归档时自动合并 +
> INDEX 登记；主 spec 39 份保持本地方言零迁移（路线 b，用户裁决）。

## 0. 扫读摘要

- **一句话**：规格增量可机器判定、发布即同步事实源。
- **类型**：enhancement（工具仓自身格式契约）。
- **最大风险**：合并器误写主 spec —— 以 fail closed + 原子写 + 幂等防护（QAS-2/3/5）。

## 1. Problem Statement

现状（`osw_ship.py` 无合并逻辑、`verify.py:1273` 只锚两节）：change 规约是整篇重写，
无操作头；ship 后 INDEX 与主 spec 靠 agent 手工同步；格式与上游 OpenSpec（GitHub 实测
模板）无法对账。

## 2. Proposed Solution

- 增量层：`templates/spec-delta.md` 定义三操作头语法（含 `R{}` 占位）。
- 校验器：`check_specs` 识别操作头走增量分支（每 Requirement ≥1 Scenario 或 ≥1 V-ID 行）。
- 合并器：`wf/spec_merge.py` 三操作翻译到本地 R 方言（落号/替换/删除）+ 幂等 + 原子写。
- ship：MANIFEST 之前自动合并 + INDEX 登记；skip_specs 声明豁免。

## 2′. Capabilities（增量路由，上游对齐）

> 上游 OpenSpec 语义：此节是 `specs/<capability>/spec.md` 增量落点的机器依据。
> 无任何能力增量的纯重构/文档变更：勾选 skip_specs 并在 `.openspec.yaml` 写 `skip_specs: true`。

### New Capabilities

- `spec-delta-sync` —— 规格增量同步（操作头语法、合并语义、fail closed、豁免、INDEX 登记）

### Modified Capabilities

（无——本 change 不修改既有能力的规约，故主 spec 层零改写。）

- [ ] skip_specs：本变更无规格增量（纯重构/工具/文档）

## 3. Alternative Approaches Considered

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| A 路线 b（增量层操作头 + 主 spec 本地方言） | 用户裁决；存量零迁移 | V-ID 覆盖核对保留；改动集中 | 增量与主 spec 方言不同需翻译规则 | 高（合并器独立模块） | **采纳** | 上游 CLI 互操作成为硬需求 |
| B 路线 a（主 spec 全量迁移上游语法） | 完全同构 | 与上游 CLI 互认 | 39 份重写 + 全量回归 | 低 | 否决（用户未选） | 用户改选路线 a |
| C 只加校验不自动合并 | 实现最小 | 改动最小 | 手工同步痛点仍在 | 高 | 否决（与动机相悖） | — |

## 4. Impact Analysis

| 面 | 影响 |
|----|------|
| 新增 | `templates/spec-delta.md`、`scripts/wf/spec_merge.py`、`tests/test_delta_merge.py`（20 用例） |
| 修改 | `templates/proposal.md`（+2′节）、`scripts/verify.py`（check_specs 增量分支）、`scripts/osw_ship.py`（合并接线）、`scripts/osw_new.py`（skip_specs 声明） |
| 不动 | 39 份主 spec、S0–S6 状态机、HITL 门禁、osw check |
| 兼容 | 全篇重写型不自动合并（存量 change 走人工路径）；错误一律 fail closed 拒绝发布 |

## 5. Source Items

| REQ | 陈述 | 落点 |
|-----|------|------|
| R1 | 操作头增量语法 | specs/spec-delta-sync R1 |
| R2 | 增量条目完整性 + 占位落号 | specs R2 |
| R3 | 合并语义 fail closed + 幂等 | specs R3 |
| R4 | 骨架创建 + skip_specs 豁免 | specs R4 |
| R5 | 全篇重写不合并 + 存量零迁移 | specs R5 |
| R6 | INDEX 幂等登记 | specs R6 |
| R7 | 模板与脚手架供给 | specs R7 |

## 6. Explicit Non-Goals

- 不把 39 份主 spec 迁移到上游内联语法（路线 a 已否决）。
- 不做 npm CLI / 多宿主 slash commands 分发。
- 不做合并时语义冲突检测（同名内容矛盾留给冷评审/人工）。
- 不改变 S0–S6 状态机与 HITL 门禁语义。

## 7. 需求对抗清单（Phase 0 出口 · 随提案携带）

| # | 对抗点 | 回应 |
|---|--------|------|
| 1 | 合并器写坏主 spec 怎么办 | fail closed（目标缺失/冲突/缺行拒绝）+ tmp+replace 原子写 + 幂等（QAS-2/3/5） |
| 2 | 作者忘带 V-ID 行 | ADDED 缺矩阵行拒绝合并；模板给占位示例（A3） |
| 3 | 存量 change 会不会被误合并 | 无操作头 ⇒ 不合并（N3）；实测 verify all 存量全绿 |
