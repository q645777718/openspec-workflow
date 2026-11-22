# Design: architecture-fitness-gates

**Change**: `architecture-fitness-gates`  
**范围权威**: `proposal.md` + Phase 0 对齐记录 + 相关 ADR  
**前置假设**: Python 3 + 标准库；CodeGraph 可选（不可用走 D1 兜底）；用户未授权运行时副本同步（按降级路径）

> 用户已确认「按推荐一直到归档」：S1–S5 按 Phase 0 已确认范围视为 **human-ok**；带 stale 不得进 G2。

## 0′. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 架构一句话 | 模板填写 → 校验器 architecture-fitness → advisory/strict 报告 → 审查轴引用 |
| 关键 seam | 模板↔解析器；CLI↔ALL_CHECKS；Seam 证据↔CodeGraph/兜底 |
| 难回退决策 | 无新难回退 ADR；分级先 advisory（D2） |
| 人读 brief | 已与本设计同轮；见 change 根 `human-brief.md` |
| 构成深度 | 权威见 `constituent-depth.md` |
| 业务落地 | 拆解 BL1–BL5；机制支撑见 §3′ |

## 0. 填写顺序（AI 填 / 人工逐步确认）

| 步 | 填充章节 | 人工确认焦点 | 状态 |
|----|----------|--------------|------|
| S1 | §1 Overview + proposal Non-Goals / 主路径 | 范围遗漏或越界 | **human-ok** |
| S2 | §4 Seams + §7 API/Contract | 边界与兼容性 | **human-ok** |
| S3 | §2 QAS + §3 候选 + §5 决策/ADR | 难回退是否够硬 | **human-ok** |
| S4 | §6 失败模式 + §10 W0 + §12 落地顺序 + §14 逻辑流 | 逻辑断层与闭环 | **human-ok** |
| S5 | 转入 acceptance-samples + execution-contract | 可测性与票粒度 | **human-ok** |

## 1. Architecture Overview

本 change 扩展 **openspec-workflow 规则集量具**：新增适应度四节产物与校验器子检查，并接线规则文档 / 执行文档 / 配置清单。无新业务进程、无跨 FE·BE HTTP/MQ。

```text
[Phase 1 填写 architecture-fitness]
        │
        ├─► design §2 高优 QAS（命令+频率）──► fitness §2 行
        ├─► design §4 Seams ──► fitness §3（CodeGraph|兜底+输出）
        └─► 被引用 ADR ──► fitness §4（Consequences/Revisit）
                │
                v
        [verify.py architecture-fitness] ──► ADVISORY / --strict FAIL
                │
                v
        [Phase 4 Architecture & Risk] ──► 引用证据或 N/A+理由
```

## 2. Architecture Drivers / Quality Attribute Scenarios

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|---------------|
| QAS-1 设计 fitness 可执行 | design 高优 QAS | architecture 检查 PASS | 不可执行 fitness ⇒ FAIL | design §2 + architecture | `python3 scripts/verify.py architecture --change architecture-fitness-gates` |
| QAS-2 Seam 证据落盘 | Seam 行 | §3 指向 evidence/architecture 实际输出 | print 占位/玩具串 ⇒ strict FAIL | fitness §3 + rg | `rg -n evidence/architecture openspec/changes/architecture-fitness-gates/architecture-fitness.md` |
| QAS-3 ADR 节可再访 | 引用 ADR | Consequences/Revisit 可 rg 命中 | 缺节 ⇒ FAIL | docs/adr + rg | `rg -n Consequences docs/adr/0006-verify-json-summary.md` |
| QAS-4 默认可发现 | 新人跑校验 | 子命令在命令表与 ALL_CHECKS | commands 差集空 | 接线 | `python3 scripts/verify.py commands` |
| QAS-5 拒假证据 | selftest | 抓住 print 占位与自指 | 漏检假证据 ⇒ selftest 红 | ADVISORY_CHECKS + 负样本 | `python3 scripts/verify.py selftest` |

## 3. Candidate Options and Trade-offs

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| A 扩展 verify.py + 新模板 | 同源量具、stdlib | 单一入口 | 单文件增大 | 高 | **采纳** | 文件不可维护时拆包 |
| B 独立 fitness 脚本 | 隔离演进 | 边界清晰 | 双入口漂移 | 中 | 否决：单一校验器入口 | 规则层强制拆包 |
| C fatal 新 gate-id | 强阻断 | 强制补证 | 误伤存量 | 低 | 否决：D2 | 用户授权升 fatal |

## 3′. 机制如何支撑（业务落地支撑）

| 映射行 ID | 支撑说明（机制 → 可观察结果） |
|-----------|------------------------------|
| BL1 | fitness §2 + 检查解析命令/频率 ⇒ 高优 QAS 可机械证伪；人工对照负样本 FAIL |
| BL2 | fitness §3 + CodeGraph/兜底规则 ⇒ Seam 有证据或合法降级；双无可检出 |
| BL3 | fitness §4 + ADR 节核对 ⇒ 被引用 ADR 可解析且可再访 |
| BL4 | ALL_CHECKS + 命令表 + config paths + selftest ⇒ 接线可发现、可复跑 |
| BL5 | review-report Architecture & Risk 强制引用/N/A ⇒ 审查轴不丢架构证据 |

## 4. Seams

| Seam | 位置 | Interface 要点 | 删除测试 |
|------|------|----------------|----------|
| S-FitTpl | 适应度模板 ↔ 校验器解析 | 四节表头；命令反引号；频率列；N/A 理由 | 删模板节后存在性/形状 FAIL |
| S-FitCli | CLI 子命令 ↔ ALL_CHECKS / ADVISORY_CHECKS | `architecture-fitness`；`--strict` | 未注册 ⇒ commands/selftest 红 |
| S-SeamEv | design §4 ↔ fitness §3 证据 | CodeGraph 命令+摘要 **或** 兜底命令+实际输出 | 双无 ⇒ advisory/strict |
| S-AdrRef | fitness §4 ↔ docs/adr 被引用文件 | 可解析；Consequences；Revisit Triggers | 缺节 ⇒ advisory/strict |
| S-Review | review-report 轴 ↔ fitness 证据 | 必须引用或 N/A+理由 | 无引用且无 N/A ⇒ 报告形状不成立 |

> Seams 证据权威落点 = 本 change `architecture-fitness.md` §3（指向本表 S-*）。

## 5. Decision Records

| 决策 | 候选 | 裁决 | 理由 | ADR |
|------|------|------|------|-----|
| D1 CodeGraph 不可用 | 兜底 vs blocked | 兜底+输出；双无 ADVISORY/strict | Phase 0 用户接受推荐 | —（规程决策，非难回退选型） |
| D2 分级 | advisory vs fatal gate-id | advisory + `--strict` | 先不误伤存量 | — |
| D3 ADR 范围 | 被引用全核 vs 仅文件名 | 可解析+Consequences/Revisit | 可再访 | — |
| D4 难回退无 ADR | advisory/strict vs 忽略 | advisory；strict FAIL | 增强既有 architecture 检查 | — |
| D5 整表 N/A | 仅无触发 vs 任意 | 仅无触发；有触发须逐行理由 | 防假 N/A | — |
| D6 运行时副本 | 未授权不改 | 死文档声明降级 | 用户硬约束 | — |

> 本 change **无新难回退架构 ADR**；引用既有 ADR-0005/0006 作 §4 形状样例。

## 6. Failure Modes and Blast Radius

| 失败模式 | 触发条件 | 影响范围 | 检测信号 | 缓解 / 补偿 |
|----------|----------|----------|----------|-------------|
| 缺适应度文件 | 活动 change 应有未建 | G2 advisory/strict | 存在性检查 | 模板脚手架 T00 |
| 高优 QAS 人工对照 | fitness 写「人工检查」 | 假绿 | 命令/频率解析失败 | design §2 纪律 + B 样本 |
| CodeGraph 不可用且无兜底 | 环境缺工具且未声明兜底 | Seam 无证 | 双无 ADVISORY/strict | D1 |
| 伪造输出 | 空输出/占位 | 假绿 | 要求实际输出非空 | selftest 负样本 |
| 非法整表 N/A | 有触发却整表 N/A | 掩盖义务 | N/A 规则 | D5 |
| 命令表漏行 | 只实现未接线 | 判据不可达 | commands 差集 | T02 |
| 副本未同步 | 未授权 | 运行时死文档 | revision/台账声明 | DoD 降级 |

### 结构影响面证据（CodeGraph）

| 字段 | 值 |
|------|-----|
| 触发？ | **是（量具公共接口）** — 改校验器/模板公共形状（S-FitTpl / S-FitCli）；非业务仓跨进程 |
| 查询 | verify.py ALL_CHECKS / 模板解析 / 规则文档接线（模块级） |
| 命令 | CodeGraph 不可用时的合法兜底：`python3 scripts/verify.py architecture`；`rg -n architecture-fitness templates/` 与 `AGENTS.md`（输出落盘 evidence/architecture/） |
| 摘要 | 见 `architecture-fitness.md` §3 + `evidence/architecture/*.txt`（PASS=/rg 命中）；**禁止** print 占位 |
| 对设计的含义 | 影响面限于规则集量具；W0 = 模板+检查+selftest；无新中间件 |

## 7. API / Contract Changes

| 契约 | 变更 | 兼容性 | 验证 |
|------|------|--------|------|
| 校验器子命令 `architecture-fitness` | 新增 | 向后兼容（新命令） | commands + selftest |
| 全局 `--strict` | 覆盖本检查 | 既有行为扩展 | soft/strict 夹具 |
| 适应度 markdown 四节表 | 新增产物形状 | 新文件；旧 change 缺文件 advisory | 存在性规则 |
| design §2/§4 纪律 | 模板改写 | 新 change 生效 | G2 质检清单 |
| review Architecture & Risk | 强制引用/N/A | 模板增强 | 审查形状 |

**跨端契约适用？** 否。N/A 理由：无 FE·BE / HTTP·MQ / 事件跨端；契约面为 CLI 与 markdown 表。

## 8. Data Model Changes

**持久化适用？** 否。N/A 理由：无数据库/DDL；证据为仓库内 markdown 与命令输出文本。

## 9. Migration Strategy

- 存量活动 change：缺 `architecture-fitness.md` 时默认 ADVISORY，不阻断；鼓励下次改 design 时补齐。
- `--strict` 供 CI/本 change 自证升严。
- 无数据迁移、无双写、无特性开关。

## 10. Walking Skeleton / Viability Spike (W0)

| 字段 | 值 |
|------|-----|
| 待验证假设 | 四节表可被解析；advisory/strict 行为正确；接线可发现 |
| 最薄路径 | 模板 → check 实现 → 注册 → selftest 正负样本 |
| 退出判据 | `python3 scripts/verify.py selftest` 绿；含 architecture-fitness soft/strict |
| 失败路由 | 回 §3/§5 改解析约定或 N/A 规则 |
| 票号 | 并入 T00→T03（规程类；无独立跨进程 W0） |

> **W0 N/A（跨进程骨架）**：无跨进程契约；量具走通以 selftest 为 W0 等价物。

## 11. Evolution / Revisit Triggers

| 决策 | 复评触发条件 | 复评动作 |
|------|--------------|----------|
| D2 advisory | 连续 ≥2 次假绿事故且用户授权 | 评估升 fatal gate-id（另开 change） |
| D1 兜底 | CodeGraph 成为强制装机基线 | 收紧「仅兜底」路径 |
| D5 整表 N/A | 对抗发现假 N/A 漏检 | 收紧触发判定 / selftest |

## 12. Landing Order

1. T00 模板（architecture-fitness + design §2/§4 + review 轴）
2. T01 `check_architecture_fitness`（+ 难回退 ADR advisory）
3. T02 接线 AGENTS / WORKFLOW / config / ALL_CHECKS
4. T03 selftest 正负样本
5. T04 evidence 实跑输出

## 13. 质量属性覆盖自查

- [x] 每个高优先级 QAS 有机制与 fitness check（命令+频率）
- [x] 每个难回退决策至少两个候选（§3）
- [x] 每个候选有可逆性与改选触发
- [x] 失败模式覆盖缺文件/假绿/双无/漏接线
- [x] 跨 seam 业务 W0 N/A + 理由；量具 W0=selftest
- [x] §0 S1–S5 无 stale
- [x] §14 主路径逻辑流已填

## 14. 主路径逻辑流（逐步）

| 步 | 输入 | 处理 / 不变量 | 输出 | 失败分支 |
|----|------|----------------|------|----------|
| 1 | design 高优 QAS | 须命令+频率；禁人工对照 | fitness §2 行 | 缺 ⇒ advisory/strict |
| 2 | Seam 触发 | CodeGraph 或兜底+非空输出 | fitness §3 行 | 双无 ⇒ advisory/strict |
| 3 | 被引用 ADR | 可解析+Consequences+Revisit | fitness §4 行 | 缺节 ⇒ advisory/strict |
| 4 | CLI 调用 | 解析表；写入 Report | PASS/ADVISORY/FAIL | 未注册 ⇒ commands 红 |
| 5 | Phase 4 开审 | 引用 fitness 或 N/A+理由 | 审查轴成立 | 双无 ⇒ 报告不成立 |

## 15. 设计期探针（可选）

| probe | 命令 | 预期 | 失败路由 |
|-------|------|------|----------|
| architecture 冒烟 | `python3 scripts/verify.py architecture` | 本 design 候选/QAS 形状 PASS 或可解释 | 回 §2/§3 |
| seam 兜底 | `python3 scripts/verify.py architecture` + `rg` 模板/规则 | PASS=/命中写入 evidence/architecture/ | 回 §4/§6 与 fitness §3 |
