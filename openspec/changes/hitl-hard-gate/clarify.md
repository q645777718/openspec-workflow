# Clarify: hitl-hard-gate

**Change**: `hitl-hard-gate`
**Owner**: `engineering-software-architect`
**状态**: `dor-ready`

> Phase 0 澄清工作纸。先定需求画像与 REQ 条目，再按适用性深挖覆盖网格；假设与决策账本须可追溯到回答与来源。

## 0. 需求画像

| 字段 | 值 |
|------|-----|
| 需求类型 | enhancement |
| 变更面 | API, data |
| 风险等级 | medium |
| 未知度 | low |
| 必答维度 | 功能范围与行为, 非功能质量属性, 边界与失败处理, 约束与权衡 |
| 可 N/A 维度及理由 | 交互与 UX 流程: 纯 CLI 阻断与错误文案，无图形交互；集成与外部依赖: 仅消费仓内决策存储，无网络 |
| 本轮问题预算 | 6 |

## 1. 问题清单与回答

| ID | 问题 | 回答 | 来源 |
|----|------|------|------|
| Q1 | 未初始化是否放行？ | 否，fail closed | 用户明确 |
| Q2 | `--force` 能否跳过决策？ | 否，只跳阶段序 | 用户明确 |
| Q3 | 门禁在哪几处判定？ | `state advance` / `run` / `ship` / `verify decision` | 系统现状 |
| Q4 | 归档 change 是否追溯？ | 否，豁免 | 系统现状 |
| Q5 | 是否代用户记录批准？ | 否 | 用户明确 |
| Q6 | 新 change 如何开始已配置？ | `osw new` 自动写配置 | 接受推荐 |

## 2. 覆盖网格

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | 三个执法点是否都能阻断与放行 | 必答 | Clear | `test_hitl_hard_gate.py` |
| 2 | 领域与数据模型 | 阶段键归一化与决策类型映射 | 必答 | Clear | `test_unconfigured_blocks` |
| 3 | 交互与 UX 流程 | 是否存在图形交互 | N/A | Clear | 纯 CLI 文本 |
| 4 | 非功能质量属性 | 不可绕过 / 不误伤 / 可诊断 | 必答 | Clear | QAS-1..QAS-5 |
| 5 | 集成与外部依赖 | 是否依赖外部服务 | N/A | Clear | 仅读仓内文件 |
| 6 | 边界与失败处理 | 未初始化 / 缺类型 / 篡改 / 归档 | 必答 | Clear | V-R1..V-R6 |
| 7 | 约束与权衡 | 强制门禁 vs 迁移成本 | 必答 | Clear | selection-matrix §4 |
| 8 | 术语与一致性 | `phase_key` / `require_decisions_ok` 命名 | 条件 | Clear | spec REQ-2 |
| 9 | 完成信号 | 未配置阻断 + 获批放行 | 必答 | Clear | D1 / D4 |
| 10 | 占位符/模糊表述 | 是否残留 `<…>` 占位 | 条件 | Clear | 门禁 `verify.py clarify` 已核 |

## 3. 问题卡

> **来源**列枚举固定为 `{用户明确, 系统现状, Agent 推断, 接受推荐}`。
> **Agent 推断**行在 DoR 前必须被用户回答，或转成假设（回答/默认假设列含 `A-id` 或「假设」字样）。

| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 | 默认假设（若用户不答） | 优先级 |
|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|------------------------|--------|
| Q1 | 未初始化是否放行 | DC1 fail closed | design | 5 | 1 | 5 | 阻断：门禁真实存在 | 放行：门禁等于不存在 | 否，fail closed | 用户明确 | 无（已答） | P0 |
| Q2 | `--force` 能否跳过决策 | DC3 强制力 | design | 4 | 1 | 4 | 不跳：门禁不可绕 | 跳过：万能钥匙 | 否，只跳阶段序 | 用户明确 | 无（已答） | P0 |
| Q3 | 门禁在哪几处判定 | DC2 执法点 | design | 4 | 1 | 4 | 命令入口 + verify | 仅 verify：可绕过 | 三入口 + verify | 系统现状 | 无（已答） | P0 |
| Q4 | 归档是否追溯 | DC5 历史豁免 | spec | 3 | 1 | 3 | 豁免：不误伤历史 | 追溯：归档 change 变红 | 豁免 | 系统现状 | 无（已答） | P1 |
| Q5 | 是否代用户记录批准 | DC1 边界 | design | 5 | 1 | 5 | 不代记：保持诚实 | 代记：伪造人工确认 | 不代记 | 用户明确 | 无（已答） | P0 |
| Q6 | 新 change 如何开始已配置 | DC4 初始化 | design | 3 | 2 | 6 | 自动 init：默认已配置 | 手工 init：易漏 | 自动 init | 接受推荐 | A3 | P1 |

## 4. 假设台账

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 阶段键 `0`..`6` 与 `S0`..`S6` 需要归一化 | 矩阵与状态机键不同 | 门禁静默失效 | `test_unconfigured_blocks` | architect | validated | 2026-12-31 |
| A2 | 库层 `advance()` 不内置门禁不会造成绕过 | 命令入口 + verify 双重执法 | 直接调库可绕过 | `test_cli_advance_blocks_unconfigured` | architect | validated | 2026-12-31 |
| A3 | 既有活动 change 已配置决策门禁 | `verify.py all` 显示 store_verified=True | 立刻变红 | `verify.py all` | architect | validated | 2026-12-31 |
| A4 | 归档 change 不追溯 | 基线哈希守护 | 误伤历史 | `test_archived_exempt` | architect | validated | 2026-12-31 |
| A5 | `--force` 只跳阶段序 | 文档约定 | 门禁失效 | `test_force_does_not_bypass_decisions` | architect | validated | 2026-12-31 |

## 5. 决策账本

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |
|----|------|------|------|----------|------|
| DC1 | 未初始化即阻断（fail closed） | 阻断 | clarify Q1 / design §5 | design, contract | decided |
| DC2 | 判定只在命令入口 | 入口 | clarify Q3 / design §5 | design, test | decided |
| DC3 | `--force` 不跳过决策 | 不跳 | clarify Q2 / design §5 | design, test | decided |
| DC4 | `osw new` 自动初始化 | 自动 | clarify Q6 / design §3 | design, test | decided |
| DC5 | 归档 change 豁免 | 豁免 | clarify Q4 / spec REQ-5 | spec, test | decided |

## 6. DoR

- [x] 需求画像已定（§0）
- [x] REQ 条目已编号（`specs/hitl/spec.md` R1–R6）
- [x] 覆盖网格十维已填（§2）
- [x] 假设台账可验证（§4）
- [x] 决策账本已裁决（§5）
- [x] 问题卡全闭环（§3）
- [x] 选型顺序已走（`selection-matrix.md`）
- [x] 业务点拆解可执行（`requirements-decomposition.md`）
