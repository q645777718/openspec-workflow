---
capability: spec-delta-sync
change: delta-parity
status: active
---

# 规约：spec-delta-sync

> 由增量合并创建（osw ship）。

## Requirements

### R1 操作头增量语法

change 的能力增量规约（`specs/<capability>/spec.md`）SHALL 用且仅用三种严格操作头声明差异：`## ADDED Requirements`、`## MODIFIED Requirements`、`## REMOVED Requirements`（大小写敏感）；每个操作头下至少一条 `### Requirement:` 条目；操作头之外的 `##` 节不构成增量。

#### Scenario: 合法操作头被识别
- **WHEN** 校验器读到一个含合法操作头的 change 增量
- **THEN** 该文件走增量语法检查，不按主规约锚定诊断

#### Scenario: 错拼头不静默
- **WHEN** 增量含 `## Added Requirements` 等大小写非法的头
- **THEN** 校验 FAIL 并点名大小写非法，不静默当作全篇重写

场景（源自增量 Scenario，方言归一）：
- 合法操作头被识别
- 错拼头不静默

### R2 增量条目完整性

每条 ADDED/MODIFIED 的 Requirement SHALL 满足以下之一：至少一个 `#### Scenario:` 块，或至少一行矩阵表格行（含 `-R{}-` 占位或真实 R 号的 V-ID）。REMOVED 条目的正文可省略。ADDED 的矩阵行 `R{}` 占位 SHALL 在合并时按主 spec 现有 R 号自动落号（V-ID 与覆盖列一并落号）。

#### Scenario: 裸需求被拒
- **WHEN** ADDED 条目既无 Scenario 也无矩阵行
- **THEN** 校验 FAIL 并点名该 Requirement

#### Scenario: 占位落号
- **WHEN** 含 `R{}` 占位矩阵行的 ADDED 被合并
- **THEN** 主 spec 新 R 段获得接续 R 号，矩阵行 V-ID 与覆盖列同步落号

场景（源自增量 Scenario，方言归一）：
- 裸需求被拒
- 占位落号

### R3 合并语义与 fail closed

`osw ship` SHALL 在任何发布产物写入之前执行合并：ADDED 在主 spec Requirements 节末尾追加接续 R 号（同名同正文幂等跳过，同名不同正文拒绝）；MODIFIED 按标题定位并保留原 R 号整段替换（目标缺失拒绝）；REMOVED 删除 R 段及其全部矩阵行（目标缺失拒绝）；ADDED 缺矩阵行拒绝。合并写入 SHALL 原子（tmp + replace），被拒时不得留下 MANIFEST。

#### Scenario: 目标缺失拒绝发布
- **WHEN** MODIFIED/REMOVED 指向主 spec 不存在的标题
- **THEN** 合并抛错，ship 失败且无 MANIFEST 落盘

#### Scenario: 重复发布幂等
- **WHEN** 同一 change 的 ADDED 二次合并（标题与正文归一后相同）
- **THEN** 跳过不重复追加，INDEX 登记不重复

场景（源自增量 Scenario，方言归一）：
- 目标缺失拒绝发布
- 重复发布幂等

### R4 能力骨架与豁免

增量引用不存在的能力目录且全部为 ADDED 时，ship SHALL 创建主 spec 骨架（front-matter + 标题）后落入内容；含 MODIFIED/REMOVED 时拒绝。change 的 `.openspec.yaml` 声明 `skip_specs: true` 时，增量合并与增量校验 SHALL 全部豁免（纯重构/文档变更零 delta 合法）。

#### Scenario: 新能力建骨架
- **WHEN** 增量指向不存在的能力目录且只含 ADDED
- **THEN** 自动创建 `openspec/specs/<cap>/spec.md` 骨架并落入内容

#### Scenario: skip_specs 豁免
- **WHEN** change 声明 `skip_specs: true`
- **THEN** 校验与合并均跳过该 change 的增量

场景（源自增量 Scenario，方言归一）：
- 新能力建骨架
- skip_specs 豁免

### R5 全篇重写不自动合并

不含任何操作头的 change 规约（全篇重写型）SHALL NOT 被自动合并——存量兼容路径维持人工同步 + INDEX 手工登记；主 spec（`openspec/specs/**`）保持本地 R + V-ID 方言，不被本机制改写方言。

#### Scenario: 存量零迁移
- **WHEN** 全量校验在引入本机制后运行
- **THEN** 既有 39 份主 spec 内容不变，specs 检查保持通过

场景（源自增量 Scenario，方言归一）：
- 存量零迁移

### R6 INDEX 幂等登记

合并发生时，ship SHALL 在 `openspec/specs/INDEX.md` 为该 change 登记一行（新增/更新计数 + 自动合并标记）；同 change 已有行 SHALL 被替换而非重复追加。

#### Scenario: 二次登记不重复
- **WHEN** 同一 change 两次触发 INDEX 登记
- **THEN** 该 change 只保留一行且内容为最新

场景（源自增量 Scenario，方言归一）：
- 二次登记不重复

### R7 模板与脚手架供给

仓库 SHALL 提供 `templates/spec-delta.md`（语法契约 + 占位示例）供 change 作者按需取用；proposal 模板 SHALL 含 `## 2′. Capabilities` 节（New/Modified Capabilities + skip_specs 勾选）作为增量路由声明；`osw new` SHALL 在 `.openspec.yaml` 写入 `skip_specs: false` 默认声明。

#### Scenario: 模板齐备
- **WHEN** 检查模板与 `osw new` 产物
- **THEN** spec-delta 模板含三操作头示例，proposal 含 Capabilities 节，新 change 声明含 skip_specs

场景（源自增量 Scenario，方言归一）：
- 模板齐备

## Validation Matrix

| 验证项 ID | 验证方式 | 输入 | 预期 | 覆盖 | 分级 |
| `sync-R1-1` | 单元 | 合法/错拼操作头样本 | 识别/点名 | R1 | fatal |
| `sync-R2-2` | 单元 | 裸需求样本 / 占位落号样本 | FAIL / 落号正确 | R2 | fatal |
| `sync-R3-3` | 单元 | 缺失目标/幂等样本 | 拒绝/跳过 | R3 | fatal |
| `sync-R4-4` | 单元 | 新能力样本 / skip_specs 样本 | 骨架创建 / 豁免 | R4 | fatal |
| `sync-R5-5` | 单元 | 全篇重写样本 + 存量回归 | 不合并/存量全绿 | R5 | fatal |
| `sync-R6-6` | 单元 | 二次登记样本 | 行数不变 | R6 | fatal |
| `sync-R7-7` | 单元 | 模板 + 脚手架样本 | 节/字段齐备 | R7 | fatal |

## Definition of Done

- [ ] R1 操作头增量语法（`sync-R1-1` 通过）。
- [ ] R2 增量条目完整性（`sync-R2-2` 通过）。
- [ ] R3 合并语义与 fail closed（`sync-R3-3` 通过）。
- [ ] R4 能力骨架与豁免（`sync-R4-4` 通过）。
- [ ] R5 全篇重写不自动合并（`sync-R5-5` 通过）。
- [ ] R6 INDEX 幂等登记（`sync-R6-6` 通过）。
- [ ] R7 模板与脚手架供给（`sync-R7-7` 通过）。

