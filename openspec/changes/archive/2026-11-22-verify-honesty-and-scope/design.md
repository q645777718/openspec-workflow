# Design: verify-honesty-and-scope

**Change**: `verify-honesty-and-scope`
**范围权威**: `proposal.md` + Phase 0 对齐记录 + `requirements-decomposition.md`
**前置假设**: 仓库内校验器与配置清单可写；运行时副本同步需用户授权（未授权则 advisory 死文档）

> 本模板是 Phase 1 设计说明的权威形状。小型 change 可对不适用章节写“N/A + 理由”，但不得删除章节标题。

## 0′. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 架构一句话 | CLI/`all`/`selftest` → Report 三分计 + change 过滤 → G3 绑定集复算 / 双结论出口 |
| 关键 seam | 汇总计数；`--change` 过滤；G3 `gate_files` 成员集 |
| 难回退决策 | G3 整份台账出局 + 证据角色入绑定（Q1=A / Q2=A） |
| 人读 brief | 已与本设计同轮产出；路径见 change 根 `human-brief.md` |
| 构成深度 | 权威见 `constituent-depth.md`（L1/L2/L5/L6 deep；L3/L4/L7 N/A） |
| 业务落地 | 拆解 BL1–BL5；本节 §3′ 机制支撑；禁止用构成深度表冒充 |

## 0. 填写顺序（AI 填 / 人工逐步确认）

> **本轮**：用户 blanket APPROVED 共享理解并授权全流程（可中途微调）。S1–S5 一律标 **human-ok**（用户 blanket）。

| 步 | 填充章节 | 人工确认焦点 | 状态 |
|----|----------|--------------|------|
| S1 | §1 Overview + proposal Non-Goals / 主路径 | 范围遗漏或越界 | **human-ok**（用户 blanket APPROVED） |
| S2 | §4 Seams + §7 API/Contract | 边界与兼容性 | **human-ok**（用户 blanket APPROVED） |
| S3 | §2 QAS + §3 候选 + §5 决策/ADR | 难回退是否够硬 | **human-ok**（用户 blanket APPROVED） |
| S4 | §6 失败模式 + §10 W0 + §12 落地顺序 + §14 逻辑流 | 逻辑断层与闭环 | **human-ok**（用户 blanket APPROVED） |
| S5 | 转入 `acceptance-samples.md` + `execution-contract.md` | 可测性与票粒度 | **human-ok**（用户 blanket APPROVED） |

> 状态行仅会话提示；**权威状态仍在 workpad**。

## 1. Architecture Overview

本 change 硬化**流水线量具**（校验器）与 **Phase 3 出口（G3）核验绑定**，不引入业务运行时服务。

```text
[调用方: Agent/CI]
    → verify CLI（可选 --change <name>）
    → 检查清单（all ≡ selftest 集合）
    → Report 行（PASS|FAIL|SKIP）
    → 汇总三分计 + 双结论块
    → 退出码（任一 FAIL ⇒ ≠0；纯 SKIP 仍 0）

并行路径（同清单消费）:
    G3 baseline 复算 ← 配置清单 G3 artifacts/paths
                     ← 成员：规约集 + 契约 + 实现落地 + 证据角色
                     ← 排除：整份台账
```

外部依赖：配置清单、执行文档、词汇表、规则集修订；无 DB / MQ / FE·BE HTTP。

## 2. Architecture Drivers / Quality Attribute Scenarios

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|---------------|
| QAS-1 诚实汇总 | 混合 PASS/FAIL/SKIP 行结束 | 分列计数；SKIP 不进「通过」；有 FAIL ⇒ 非 0 | 汇总行数字 + 退出码 | Report 三分计 | `python3 scripts/verify.py all`（及 selftest 夹具）断言计数与退出码 |
| QAS-2 量具自证 | 跑 selftest | 好样本全 PASS；坏样本在预期检查 FAIL | selftest 退出 0 / 抓到预期 | 共用检查清单 | `python3 scripts/verify.py selftest` |
| QAS-3 G3 绑定诚实 | 只改台账进度 vs 改证据/规约 | 进度不改 baseline；改证据/规约 ⇒ 哈希变 | 哈希前后相等/不等 | G3 核验绑定集 | `python3 scripts/verify.py workpad` + 夹具比对 |
| QAS-4 作用域隔离 | `--change A` 且 B 有坏报告 | 只查 A；不因 B FAIL | A 相关检查 PASS | change 过滤 | selftest：指定 A + 污染 B |
| QAS-5 双结论 | 一次 verify 结束 | 两段结论文案；任段 FAIL ⇒ 非 0 | 输出含两段 + 退出码 | 双结论出口 | `python3 scripts/verify.py all` 输出形状断言 |

## 3. Candidate Options and Trade-offs

### G3 覆盖集（难回退）

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| A 规约+契约+实现落地+证据角色；整份台账出局 | 进度追加 ≠ 验收内容变更 | 与「状态在台账、内容在产物」一致；证据改动必复核 | 改 config/paths 与复算逻辑 | 高 | **采纳**（Q1=A / Q2=A） | 仍出现「只改进度却 drift」或「改证据不 drift」 |
| B 半文件哈希（仅门禁记录进哈希） | 想钉结论行 | 看似保留台账结论可复算 | 切片算法脆弱；与「整份文件内容」算法冲突 | 中 | **否决**（Phase 0） | 稳定、可机械复算的半文件算法经独立 change 证明 |

> 其它候选（隐式扫依赖 change、拆双 CLI）见 proposal §3；已否决。

## 3′. 机制如何支撑（业务落地支撑）

| 映射行 ID | 支撑说明（机制 → 可观察结果） |
|-----------|------------------------------|
| BL1 | Report 分列 PASS/FAIL/SKIP + 修复「SKIP 计通过」⇒ 人/CI 汇总不再把跳过当通过（QAS-1） |
| BL2 | G3 paths 重钉为规约+契约+落地+证据；台账出局 ⇒ 改实现/证据必重过；只写进度不改哈希（QAS-3） |
| BL3 | `--change` + `change_dirs` 消费者过滤 ⇒ 指定 A 不受 B 污染（QAS-4） |
| BL4 | 缺必需证据文件的检查记 FAIL；双结论第二段为否 ⇒ 不放行（QAS-5） |
| BL5 | `all` 与 `selftest` 共用同一检查项集合；夹具对齐 ⇒ 同一把尺（QAS-2） |

## 4. Seams

| Seam | 位置 | Interface 要点 | 删除测试 |
|------|------|----------------|----------|
| S-summary | 校验器 Report 汇总出口 | 输入：各检查行状态；输出：三分计 + 退出码规则；不变量：SKIP∉通过分母 | 删除三分计 ⇒ QAS-1 / VH-R1 样本红 |
| S-filter | CLI `--change` → `change_dirs` 消费者 | 输入：可选 change 名；输出：活动目录子集；错误：未知名 FAIL | 删过滤 ⇒ 隔离样本红 |
| S-g3-bind | 配置清单 G3 + `gate_files` 复算 | 输入：artifacts/paths；输出：baseline 成员文件集；不变量：不含台账、含证据角色 | 把台账加回 paths ⇒ QAS-3 进度无关性失败 |
| S-dual | 双结论打印块 | 输入：检查行分组；输出：两段人读结论；任一 FAIL ⇒ 非 0 | 删一段或忽略 FAIL ⇒ VH-R7 红 |

## 5. Decision Records

| 决策 | 候选 | 裁决 | 理由 | ADR |
|------|------|------|------|-----|
| D1 G3 覆盖集 | A / B | A | 用户明确选择；台账仍为状态权威但不进内容哈希 | —（可逆、已在 Phase 0 钉死；不单开 ADR） |
| D2 证据角色 | 全进 vs 语义过滤 | 全进 | Q2=A；内容过滤属 Non-Goals | — |
| D3 作用域 | 只查 A vs 隐式依赖 | 只查 A | Q3=A | — |
| D4 双结论形态 | 同跑两段 vs 双子命令 | 同跑两段 | Q4=A | — |
| D5 本轮门禁范围 | 仅 G3 vs 连 G4/G5 | 仅 G3 | Q6=A；G4/G5 入 Non-Goals | — |

## 6. Failure Modes and Blast Radius

| 失败模式 | 触发条件 | 影响范围 | 检测信号 | 缓解 / 补偿 |
|----------|----------|----------|----------|-------------|
| 汇总假绿 | SKIP 仍计入通过 | CI/Agent 误放行 | selftest / 汇总断言 | 三分计公式硬化 |
| 作用域泄漏 | `--change` 未接到某消费者 | 其它 change 误伤本 change | 隔离夹具 | T03 全消费者过滤 |
| G3 假绑定 | paths 仍仅台账或漏证据 | reconcile 假阴性/假阳性 | workpad 复算夹具 | T01+T04 同步 config/WORKFLOW |
| 缺证据 SKIP | 必需文件缺失记 SKIP | 业务门禁假过 | 缺证据夹具 | 缺必需 ⇒ FAIL |
| 双结论漏段 | 只打一段或 FAIL 仍 0 | 调用方误判 | 输出形状断言 | T02 双结论 + 退出码 |
| 副本未同步 | 用户未授权写用户作用域副本 | 运行时死文档 | T06 advisory 声明 | 记遗留风险；不伪造同步 |

### 结构影响面证据（CodeGraph）

| 字段 | 值 |
|------|-----|
| 触发？ | **N/A** —— 本 change 仅改规则集表述与校验器行为，不触及目标系统 Seam / 跨进程 / 新基础设施 / 架构体检加深 |
| 查询 | — |
| 命令 | — |
| 摘要 | — |
| 对设计的含义 | 无需改写 §4 / §10；影响面由契约落地文件集枚举 |

## 7. API / Contract Changes

**跨端契约适用？** 否。

**N/A 理由**：无 FE·BE / HTTP·MQ·事件跨端；仅仓库内 CLI 与配置。CLI 标志与输出形状由 capability `verify-honesty` 与执行契约描述，不单独产 OpenAPI。

| 契约 | 变更 | 兼容性 | 验证 |
|------|------|--------|------|
| — | N/A | — | — |

## 8. Data Model Changes

**持久化适用？** 否。

**N/A 理由**：不触及业务持久化模型；无 DDL/迁移。

## 9. Migration Strategy

- 活动 change：G3 baseline 在本 change 落地并过门禁后按**新**覆盖集写入；旧「仅台账」哈希作废语义由新 paths 自然取代。
- 归档 change：不追溯（Non-Goals）。
- 运行时副本：规则集冻结后同步；未授权 ⇒ advisory + 死文档风险入台账。

## 10. Walking Skeleton / Viability Spike (W0)

| 字段 | 值 |
|------|-----|
| 待验证假设 | — |
| 最薄路径 | — |
| 退出判据 | — |
| 失败路由 | — |
| 票号 | **W0 N/A** |

**N/A 理由**：单仓库规则集 + 校验器硬化；无跨 seam / 新基础设施 / 跨进程契约需走通的运行时骨架。可行性由 selftest 夹具承担。

## 11. Evolution / Revisit Triggers

| 决策 | 复评触发条件 | 复评动作 |
|------|--------------|----------|
| D1 G3 覆盖 | 进度改仍触发 drift，或证据改不触发 | 重开 change 调整成员或算法 |
| D5 仅 G3 | 下次改 G4/G5 覆盖集 | 独立 change 重钉 paths |
| D3 隔离 | 需要显式多 change 依赖图 | 新 capability；禁止静默扫 |

## 12. Landing Order

1. T01：WORKFLOW + config G3 artifacts/paths + glossary 术语
2. T02：verify 汇总三分计 + 双结论
3. T03：`--change` 过滤接到 `change_dirs` 消费者
4. T04：G3 `gate_files` 覆盖规约/契约/落地/证据、排除台账
5. T05：selftest 夹具（隔离 + 哈希 + 汇总）
6. T06：运行时副本同步或 advisory 死文档声明

## 13. 质量属性覆盖自查

- [x] 每个高优先级 QAS 有机制与 fitness check
- [x] 难回退决策至少两个候选（G3 A vs B）
- [x] 每个候选有可逆性与改选触发
- [x] 失败模式覆盖假绿 / 泄漏 / 缺证据 / 副本
- [x] W0 N/A + 理由
- [x] §0 S1–S5 均为 human-ok（用户 blanket）
- [x] §14 主路径逻辑流已填（校验器路径）

## 14. 主路径逻辑流（逐步）

> 无跨进程业务主路径；下列为**量具主路径**（校验器一次 `all`）。

| 步 | 输入 | 处理 / 不变量 | 输出 | 失败分支 |
|----|------|----------------|------|----------|
| 1 | CLI 调用（可选 `--change`） | 解析根与过滤目录 | 活动 change 目录集 | 未知 change 名 ⇒ FAIL |
| 2 | 检查清单 | 对每个检查产 PASS/FAIL/SKIP | Report 行 | 单项 FAIL 记入行 |
| 3 | Report 行 | 三分计；SKIP 不计通过 | 汇总块 | — |
| 4 | 行分组 | 拼「OpenSpec 产物齐全」「业务门禁通过」 | 双结论块 | 任段含 FAIL ⇒ 退出 ≠0 |
| 5 | G3 复算（workpad 检查内） | 按绑定集取文件哈希 | baseline 可比对 | 成员缺失 / 配置不一致 ⇒ FAIL |

## 15. 设计期探针（可选）

| probe | 命令 | 预期 | 失败路由 |
|-------|------|------|----------|
| 现状基线 | `python3 scripts/verify.py all` | 记录当前失败（实现前可能已红） | 不阻塞设计；T02+ 消化 |
| selftest 现状 | `python3 scripts/verify.py selftest` | 记录量具缺口 | T05 对齐共用清单 |
