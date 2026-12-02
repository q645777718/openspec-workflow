# Design: cursor-sdd-e2e-dogfood

**Change**: `cursor-sdd-e2e-dogfood`  
**范围权威**: `proposal.md` + Phase 0 对齐记录 + 需求基线 `dec-adffe860396ace92`  
**前置假设**: approval-profile READY（cursor/fallback）；HMAC 需求密钥可用；CodeGraph/项目画像可用

> Phase 1 设计说明。按 S1→S5 渐进；带 stale 不得进 G2。

## 0′. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 架构一句话 | Cursor H1 会话 → SDD 主 Agent → 既有脚本门禁 → 证据落 change → 归档 |
| 关键 seam | 人机审批（H1 chat）↔ decision_ctl；主 Agent ↔ flow_gate/verify |
| 难回退决策 | 无（验证既有路径；不引入新中间件） |
| 人读 brief | 与本设计同轮产出 / `human-brief.md` |
| 构成深度 | 权威见 `constituent-depth.md`（后续同轮） |
| 业务落地 | 无新业务语义；主路径 N/A（验证流水线本身） |

## 0. 填写顺序（AI 填 / 人工逐步确认）

| 步 | 填充章节 | 人工确认焦点 | 状态 |
|----|----------|--------------|------|
| S1 | §1 Overview + proposal Non-Goals / 主路径 | 范围遗漏或越界 | **human-ok**（2026-12-02） |
| S2 | §4 Seams + §7 API/Contract | 边界与兼容性 | **human-ok**（2026-12-02） |
| S3 | §2 QAS + §3 候选 + §5 决策/ADR | 难回退是否够硬 | **human-ok**（2026-12-02） |
| S4 | §6 失败模式 + §10 W0 + §12 落地顺序 + §14 逻辑流 | 逻辑断层与闭环 | **human-ok**（2026-12-02） |
| S5 | 转入 acceptance-samples + execution-contract | 可测性与票粒度 | **human-ok**（2026-12-02） |

## 1. Architecture Overview

本 change **不引入新运行时组件**。架构即既有 SDD 控制面在 Cursor 宿主上的一次通跑：

```text
[人类 amireux / Cursor H1 chat]
        │  decision_ctl respond (host-mediated)
        ▼
[SDD 主 Agent]
        │  flow_gate / verify.py / req_ctl / intent_gate
        ▼
[仓内既有脚本与门禁]
        │  命令 + 实际输出
        ▼
[change 证据 / workpad / archive]
```

**入口**：`/sdd` 主会话（本会话）。  
**核心**：阶段进入协议 + 决策门禁 + 需求硬化 + 复用分析（已产生）。  
**出口**：G5 归档目录 + 可复跑证据。  
**存储**：仅 change 内产物与 `.decisions` / `.flow`；无业务 DB。

### 主路径（与 proposal 一致）

对齐(G0) → 设计/规约 → QC(G2) → **[H1 决策门禁]** → 复跑证据(G3) → 审查(G4) → 归档(G5)

### Non-Goals（引用 proposal §6）

不新增业务功能；不修主线洞；无新可执行代码；不做 ZCode H3；不补 quarantine 正式归档。

## 2. Architecture Drivers / Quality Attribute Scenarios

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|---------------|
| QAS-1 未批阻断 | Phase 入口缺已批 L3 / PENDING 决策 | 阶段不得 PASS；输出含 NEEDS_DECISION 或等价 | exit≠0；无「已启动阶段」宣称 | Decision Gate + flow_gate | `python3 scripts/flow_gate.py phase --change-dir <change> --phase N` 在缺批时 FAIL；断言输出含决策阻塞 |
| QAS-2 证据可复跑 | 任意已宣称 pass 的门禁 | workpad 有 baseline+verified；evidence 含命令+输出 | 复算 baseline 一致；证据文件存在 | 台账单一状态 + 证据目录 | `python3 scripts/verify.py workpad --change cursor-sdd-e2e-dogfood`；抽查 evidence 非空 |
| QAS-3 宿主诚实 | Cursor 会话中的审批 | 仅 H1 chat/CLI；不声称弹窗 | profile/probe 为 fallback/H1；无 smoke-ok 冒充 | intent_gate bootstrap + decision adapter cursor | `python3 scripts/decision_ctl.py probe --host cursor` 输出 level=H1 |

## 3. Candidate Options and Trade-offs

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 | 证据来源（本地 / 外查 / 实验） | 本地满足硬约束? |
|------|----------|------|------|--------|-----------------|--------------|--------------------------------|-----------------|
| A 复用既有控制面通跑（采纳） | Q3=A；reuse-analysis=REUSE | 不扩代码；真实验证宿主路径 | 可能撞上 light 与 fatal 形状张力 | 高 | **采纳**（用户已批 technology_route=reuse） | G2/G3 因「无代码 diff」系统性不可过 | 本地：reuse-analysis + 已通 flow_gate | 是 |
| B 新增 change 内 harness | 想主动制造可证伪红绿 | 易满足「有实现切片」叙事 | 违反 Q3；增加维护面 | 高 | **否决**：用户明确选 A | 用户改判 Q3=B | 本地：Phase0 决策账本 | 否（违反约束） |
| C 本轮直接改主线补洞 | 想一次过门禁 | 可能消除形状缺口 | 违反 Q2；把狗粮与修洞耦合 | 中 | **否决**：洞→另开修复 change | 出现阻断验收的实现洞且用户改判 | 本地：Q2=A | 否（违反约束） |

## 3′. 机制如何支撑（业务落地支撑）

> N/A + 理由：无新业务结果语义；本 change 验证流水线可用性。业务落地主路径见拆解「无跨能力联动」声明。

| 映射行 ID | 支撑说明（机制 → 可观察结果） |
|-----------|------------------------------|
| — | N/A：无 BL 业务映射行；机制支撑的是门禁/决策/证据可观察性（QAS-1..3） |

## 4. Seams

| Seam | 位置 | Interface 要点 | 删除测试 | 影响面证据（→ architecture-fitness） | 下游实现票（T-id） |
|------|------|----------------|----------|--------------------------------------|---------------------|
| Seam-H1 | 人类 ↔ `decision_ctl`（Cursor H1） | 输入：结构化选项+challenge；输出：APPROVED/REJECTED；错误：缺 challenge/哈希/host-session ⇒ REJECTED；不变量：L3 未批不得推进阶段 | 去掉真实 respond 后 `flow_gate phase` 应保持 NEEDS_DECISION / 不放行 | N/A+理由：不改公共模块边界，仅复用既有决策 SPI | T-h1 |
| Seam-Gate | 主 Agent ↔ `flow_gate`/`verify` | 输入：change-dir + phase；输出：PASS/FAIL + 规则包加载；错误：缺证据/基线/决策 ⇒ FAIL；不变量：exit≠0 不得宣称阶段启动 | 删除/跳过 flow_gate 则无合法阶段入口 | N/A+理由：验证既有入口而非新 seam 实现 | T-replay |
| Seam-Evidence | 脚本输出 ↔ change `evidence/` + workpad | 输入：命令实际 stdout；输出：证据文件与门禁行；错误：无输出/假绿禁止；不变量：pass 须可复跑 | 无证据文件则 G3/G5 形状不成立 | N/A+理由：证据落点在 change 内 | T-replay / T-archive |

### 结构影响面证据（CodeGraph）

| 字段 | 值 |
|------|-----|
| 触发？ | N/A + 理由：本 change 不修改 Seam/模块边界/对外公共接口实现，不引入跨进程新基础设施；仅复用既有控制面做宿主通跑 |
| 查询 | — |
| 命令 | — |
| 摘要 | 结构影响由既有 `decision_ctl` / `flow_gate` 行为承担；本轮取证为命令+输出，不改调用图 |
| 对设计的含义 | 无需改写 seam；若验收中被迫改主线 ⇒ 按 Q2 另开修复 change 并重评触发 |

## 5. Decision Records

| 决策 | 候选 | 裁决 | 理由 | ADR |
|------|------|------|------|-----|
| D-tech 技术路线 | A 复用 / B harness / C 改主线 | **A 复用** | 用户 technology_route=reuse；reuse-analysis=REUSE | —（非难回退新中间件） |
| D-data 数据风险 | 接受无风险 / 升档 | **接受无风险** | 无持久化变更；用户已批 | — |
| D-accept 验收标准 | 确认 / 修改 | **确认** G0–G5+H1+证据+不改主线 | 用户已批 | — |
| D-host 宿主交互 | H1 chat / 冒充弹窗 | **H1 chat** | Cursor 无已验证弹窗工具 | — |

> 无新 ADR：未引入难回退基础设施或数据模型。

## 7. API / Contract Changes

N/A + 理由：无 FE·BE / HTTP·MQ·事件跨端契约变更；人机契约为既有 `decision_ctl` 协议，本 change 不扩展其 schema。

**跨端契约适用？** 否（N/A 理由：验证流水线宿主路径，无新跨端 API）

## 8. Data Model Changes

无。

**持久化适用？** 否（N/A 理由：无业务持久化模型；仅 change 产物与既有 `.decisions` 存储）

## 6. Failure Modes and Blast Radius

| 失败模式 | 触发条件 | 影响范围 | 检测信号 | 缓解 / 补偿 |
|----------|----------|----------|----------|-------------|
| 未批推进 | Agent 跳过 decision_ctl / 把 PENDING 当 READY | 阶段假绿 | flow_gate NEEDS_DECISION；store 无 APPROVED | 停派发；补真实 respond |
| L3 无哈希绑定 | request 未带 input_hash/gate_hash | respond REJECTED；阶段卡住 | 决策库自校验失败 | 取消无绑定记录；带哈希重提 |
| 需求基线漂移 | findings 导入导致 hash 前进 | 旧 scope 批准失效 | req_ctl baseline REJECTED / hardening FAIL | 再批绑定新 hash 的 requirement_scope |
| 证据空洞 | 只写结论不贴命令输出 | G3/G5 不成立 | verify workpad / evidence 形状 FAIL | 回放脚本并把 stdout 落入 evidence/ |
| 主线洞 | light 狗粮撞 fatal 形状 | 本轮无法过 G2/G3 | verify FAIL；QC return | 按 Q2 停住登记，另开修复 change |
| 宿主冒充弹窗 | 声称 AskUserQuestion / smoke-ok | 证据不诚实 | probe=H1 与叙述矛盾 | 仅 H1 chat；profile 保持 fallback |

## 9. Migration Strategy

无。无数据迁移、无灰度开关、无双写。

## 10. Walking Skeleton / Viability Spike (W0)

| 字段 | 值 |
|------|-----|
| 待验证假设 | 既有控制面在 Cursor H1 上能从阶段入口走到可复跑证据，而无需新代码 |
| 最薄路径 | 人类批准 → flow_gate phase PASS → verify 子命令 PASS → 证据落盘 |
| 退出判据 | `flow_gate.py phase --phase 1` PASS（已发生）；后续每阶段同形命令+输出入 evidence |
| 失败路由 | 回 §3：若系统性不可过则改选须用户改判 Q2/Q3，否则停住另开修复 change |
| 票号 | W0 |

**跨 seam 新基础设施？** 否。W0 为控制面通跑探针，非独立 worktree spike。

## 11. Evolution / Revisit Triggers

| 决策 | 复评触发条件 | 复评动作 |
|------|--------------|----------|
| D-tech 复用 | G2/G3 因「无代码 diff」连续不可过 | 用户改判 Q3 或新开修形状 change |
| D-host H1 | Cursor 提供已验证结构化提问工具 | 新 change 评估升 H2/H3；禁止静默改称弹窗 |
| D-data 无风险 | 后续被迫改持久化/决策存储语义 | 升档 + 新 ADR |

## 12. Landing Order

1. W0：阶段入口 + 决策门禁可过（已部分完成）
2. 设计/规约齐套（S5 后）
3. QC G2
4. Phase3 前再确认 H1（本轮已有多次 L3；入口处再留证）
5. 复跑证据 G3 → 审查 G4 → 归档 G5

## 13. 质量属性覆盖自查

- [x] 每个高优先级 QAS 有机制与 fitness check，或有“不适用 + 理由”
- [x] 每个难回退决策至少两个候选，或有“Phase 0 已决策 + 编号”
- [x] 每个候选有可逆性与改选触发
- [x] 失败模式覆盖未批推进/哈希绑定/基线漂移/证据空洞/主线洞/宿主冒充
- [x] 跨 seam change 有 W0 或 N/A + 理由（W0=控制面探针）
- [x] §0 S1–S5 无 stale 带入 G2（S5 未完）
- [x] §14 主路径逻辑流已填或 N/A + 理由

## 14. 主路径逻辑流（逐步）

| 步 | 输入 | 处理 / 不变量 | 输出 | 失败分支 |
|----|------|----------------|------|----------|
| 1 | 人类确认范围 | 对齐产物 + G0 哈希 | workpad G0 pass | clarify 形状 FAIL → 补产物 |
| 2 | 阶段入口 | flow_gate 加载规则包；决策/基线必须合法 | phase PASS | NEEDS_DECISION / hardening FAIL → 停 |
| 3 | 设计 S1–S5 | 渐进 human-ok；无 stale | proposal/design/spec | 范围越界 → 回 Phase0 |
| 4 | QC | 独立质检 fatal 项 | G2 pass 或 return | return → Phase1 微调 |
| 5 | 复跑脚本 | 不改主线；命令+输出入 evidence | G3 证据 | 洞 → 停住另开 change |
| 6 | 审查/归档 | 三轴 + 归档产物 | G4/G5 | 缺绑定/缺决策 → 不宣称完成 |

## 15. 设计期探针（可选）

| probe | 命令 | 预期 | 失败路由 |
|-------|------|------|----------|
| phase1-entry | `python3 scripts/flow_gate.py phase --change-dir openspec/changes/cursor-sdd-e2e-dogfood --phase 1` | PASS | 回决策/基线/reuse |
| probe-host | `python3 scripts/decision_ctl.py probe --host cursor` | level=H1 | 禁止升格叙述 |
