# Design: 规格增量对齐上游（路线 b 方言共存）

## 现状证据（必须带 path:line）

- `scripts/osw_ship.py:70-140`：ship() 只做 MANIFEST/freeze/memory，无任何 specs 合并调用。
- `scripts/verify.py:1273-1274`：`MATRIX_HEAD`/`DOD_HEAD` 只锚定 `## Validation Matrix` / `## Definition of Done`，不识别操作头。
- `templates/proposal.md:1-61`：0–7 节无 Capabilities 节。
- `openspec/specs/INDEX.md:9-11`：8 列行格式（change/归档路径/同步时间/新增/更新/标注/冲突/结果）已机器可写。
- `openspec/specs/completion-verification/spec.md`：主 spec = `### R<n> 标题` + `## Validation Matrix`，方言与上游 `### Requirement:` 不同。
- 上游参照（raw.githubusercontent.com 实测）：`schemas/spec-driven/templates/spec.md` = `## ADDED|MODIFIED|REMOVED Requirements` + `### Requirement:` + `#### Scenario:` + WHEN/THEN。

## 候选：方案分析

### 方案 A：全量迁移主 spec 到上游内联语法（路线 a）

- 做法：39 份主 spec 重写为 Requirement+Scenario，合并器直接操作上游语法。
- 优点：与上游完全同构，未来可用上游 CLI。
- 缺点：重写量巨大；丢失 V-ID 逐条覆盖核对（本地强项）；回归面覆盖全部规约检查。

### 方案 B（采纳）：增量层用上游操作头，主 spec 保持本地方言

- 做法：change 规约增量带 `## ADDED|MODIFIED|REMOVED Requirements` 头 + `### Requirement:` 条目；合并器把这三种操作翻译到本地 R-方言主 spec 上。
- 优点：0 份存量迁移；V-ID 覆盖核对保留；改动集中（模板 2 处 + 校验器 1 处 + ship 1 处 + schema 1 字段）。
- 缺点：增量与主 spec 语法不同（方言共存），需要明确的翻译规则（见下）。

**取舍**：采纳 B。用户已明确路线 b；A 的收益（上游 CLI 互操作）对个人 harness 无实际价值。

## 6. 候选方案与取舍

| 候选 | 裁决 | 决策因素 | 可逆性 | 否决理由 | 改选触发 |
|------|------|----------|--------|----------|----------|
| A 增量层用上游操作头，主 spec 保持本地方言（路线 b） | **采纳** | 机器可判差异；39 份存量零迁移；V-ID 覆盖核对保留 | 高：合并器独立模块，回退即删 ship 接线 | — | 上游 CLI 互操作成为硬需求时重评 |
| B 全量迁移主 spec 到上游内联语法（路线 a） | 否决 | 与上游完全同构 | 低：39 份重写 + 全量回归 | 重写量巨大；丢失 V-ID 逐条覆盖核对强项 | 用户改选路线 a 时 |
| C 只加校验不自动合并 | 否决 | 实现最小 | 高 | 手工同步痛点不解决，与本 change 动机相低 | — |
| D 合并放在 ship 之后 | 否决 | 实现简单 | — | 失败会留下已发布状态下的不一致事实源 | — |

## 关键设计：操作头 → 本地方言的翻译规则

| 增量操作头 | 对主 spec 的动作 | V-ID 矩阵处理 |
|------------|------------------|----------------|
| `## ADDED Requirements` | 在 `## Requirements` 节末尾追加 `### R<next> <标题>`（R 号自动接续最大值） | 增量条目内含矩阵行则一并追加 |
| `## MODIFIED Requirements` | 按标题定位同名 `### R<n>` 段，整段替换（保留原 R 号） | 矩阵行按 V-ID 替换，新增行追加 |
| `## REMOVED Requirements` | 按标题定位并删除该 `### R<n>` 段 | 对应矩阵行删除 |
| Requirement 匹配键 | `Requirement:` 后的标题文本（与 `### R<n> <标题>` 的标题部分比对，空白归一） | — |

- 增量语法里的 `#### Scenario:` 块在翻译时**降级为 R 段内的要点列表**（本地方言无内联 Scenario），Scenario 名与 WHEN/THEN 保留为 `- 场景：<名>：WHEN … THEN …` 行——语义不丢，方言归一。
- 校验等价规则：每条增量 Requirement 必须 ≥1 个 `#### Scenario:` **或** ≥1 行 V-ID 矩阵行（对应 D2，不强制上游原文格式）。

## 合并器（osw_ship 内，MANIFEST 之前）

1. 读 change `specs/*/spec.md` 的 front-matter `capability:` → 目标 `openspec/specs/<cap>/spec.md`。
2. 逐节解析操作头（严格匹配 `## ADDED Requirements` 等三种；其他 `##` 头不视作增量 → N1 不静默）。
3. 无任何操作头 → 视为全篇重写，**不自动合并**，只在 ship 输出诊断提示（与现状行为一致，兼容存量）。
4. MODIFIED/REMOVED 目标不存在 → 抛错拒绝发布（fail closed，D8）；ADDED 目标不存在 → 创建骨架（D7）。
5. 原子写：tmp + `os.replace`（N2）。
6. INDEX.md 追加/更新一行（幂等：同 change 已有行则更新「同步时间/新增/更新/冲突/结果」，D9）。
7. `skip_specs: true`（`.openspec.yaml`）→ 整个合并步骤跳过（D3）。

## 校验器升级（verify.py check_specs）

- 新增操作头识别正则；识别到操作头时按「每 Requirement ≥1 Scenario 或 ≥1 V-ID 行」检查（D1/D2）。
- `skip_specs: true` 豁免（D3）。
- 既有 MATRIX_HEAD/DOD_HEAD 锚定检查对**全篇重写型**规约保持不变（兼容存量）。

## 防伪造与边界

- 合并只发生在 `osw ship`（S6 入口，已在 HITL 门禁之后），无旁路脚本。
- 主 spec 被合并后哈希变化 → 后续 `verify.py specs` 漂移检查仍适用（合并是合法写入，不绕过冻结机制）。
- 诚实边界：合并器不做语义冲突检测（如同名 Requirement 内容矛盾），冲突只报「同名已存在且 ADDED」（INDEX.md 冲突列登记），语义冲突留给冷评审/人工。

## 影响面

- 新增：`templates/spec-delta.md`、`scripts/wf/spec_merge.py`（合并器实现，ship 调用）、`tests/test_delta_merge.py`。
- 修改：`templates/proposal.md`（+Capabilities 节）、`scripts/verify.py`（check_specs）、`scripts/osw_ship.py`（调用合并器）、`scripts/osw_new.py`（skip_specs 字段说明）。
- 不动：39 份主 spec、S0–S6 状态机、HITL 门禁、osw check。

## 8. 质量属性 / QAS

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|---------------|
| QAS-1 机器可读 | change 规约带合法操作头 | 校验器走增量分支，ship 执行对应操作 | `verify.py specs` 识别并报告操作头增量数 | `OP_HEAD` 正则 + `parse_delta` | `pytest -q tests/test_delta_merge.py -k added_head_recognized` |
| QAS-2 fail closed | MODIFIED/REMOVED 目标缺失 / ADDED 同名冲突 / 缺矩阵行 | 拒绝合并，发布失败且无 MANIFEST | 抛 MergeError，ship 非零退出 | 合并先于 mark_shipped/MANIFEST | `-k ship_rejects_missing_requirement`、`-k added_conflict_rejected` |
| QAS-3 幂等 | 同一 change 重复 ship | 合并 no-op，INDEX 不重复登记 | 二次合并 skipped_idempotent=1，INDEX 行数不变 | 同标题同正文检测 + INDEX 行替换 | `-k merge_idempotent`、`-k index_registration_idempotent` |
| QAS-4 存量零伤 | 全量回归 + verify all | 39 份主 spec 不变，specs 检查全绿 | pytest 833 passed；verify all PASS | 增量分支只在 change 目录生效，全篇重写不合并 | `verify.py all`（specs PASS） |
| QAS-5 原子写 | 合并写入中途失败 | 不留半成品主 spec | 无 *.tmp 残留 | tmp + os.replace | `-k atomic_write_no_partial` |

## 9. 机制如何支撑业务落地

| 业务结果 | 方案机制 | 可证伪验收 |
|----------|----------|------------|
| 增量机器可读 | 操作头正则识别 + 增量校验分支 | D1 / D2 |
| 发布即同步 | ship 在 MANIFEST 前调用合并器 + INDEX 登记 | D4–D6 |
| 合并不猜 | MergeError 全分支 fail closed | D8 |
| 零 delta 变更合法 | skip_specs 声明豁免 | D3 |
| 存量零迁移 | 全篇重写不自动合并 + 增量分支只限 change 目录 | N3 / verify all specs PASS |
