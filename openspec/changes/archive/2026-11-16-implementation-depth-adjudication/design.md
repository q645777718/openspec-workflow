# Design: implementation-depth-adjudication

**Change**: `implementation-depth-adjudication`  
**范围权威**: `proposal.md` + Phase 0  
**前置假设**: 无

## 0′. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 架构一句话 | 模板定形状 → 架构师填表 → G2 形状+映射 → G3 证据落点 → verify |
| 关键 seam | 构成深度表 ↔ G2；deep 行 ↔ VM/DoD；deep 证据 ↔ G3 |
| 难回退决策 | 与 DEEPENING 正交；整表 N/A 有条件 |
| 人读 brief | 已与本设计同轮产出 |
| 构成深度 | 权威见同目录 `constituent-depth.md` |

## 0. 填写顺序

| 步 | 填充章节 | 人工确认焦点 | 状态 |
|----|----------|--------------|------|
| S1 | §1 Overview + Non-Goals | 范围 | human-ok（用户授权一路归档） |
| S2 | §4 Seams | 边界 | human-ok |
| S3 | §2 QAS + §3 候选 + §5 | 难回退 | human-ok |
| S4 | §6 失败 + §10 W0 + §12 | 闭环 | human-ok |
| S5 | AS + contract | 可测 | human-ok |

## 1. Architecture Overview

```text
[Phase1 架构师] → [constituent-depth.md + design 链接节]
       ↓
[G2 verify constituent-depth] → 表/映射/shallow-upgrade
       ↓
[Phase3 实现] → [deep 证据落点]
       ↓
[G3 verify] → 证据形状非空非纯占位
```

无业务运行时服务；变更面 = 规则集与校验器。

## 2. Architecture Drivers / Quality Attribute Scenarios

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|---------------|
| QAS-1 | 活动 change 有 design 但缺深度表且非整表 N/A | G2 FAIL | 退出码 1 | constituent-depth 子命令 | `python3 scripts/verify.py constituent-depth` |
| QAS-2 | deep 行无 VM 映射 | G2 FAIL | 退出码 1 | 同左 | 同左 |
| QAS-3 | shallow 无 upgrade | G2 FAIL | 退出码 1 | 同左 | 同左 |
| QAS-4 | deep 证据仅为 TODO | G3/形状 FAIL | 退出码 1 | 证据占位词拒绝 | 同左 |

## 3. Candidate Options and Trade-offs

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 | 改选触发 |
|------|----------|------|------|--------|------|----------|
| 独立文件+verify | 可复算 | 权威清晰 | 多一产物 | 高 | 采纳 | — |
| 仅 design 节 | 少文件 | 难机械核 | 高 | 否决：Q3=C | — |
| AST 空心扫 | 更严 | 误报 | 中 | 否决：Non-Goals | 误报可接受时 |

## 4. Seams

| Seam | 位置 | Interface 要点 | 删除测试 |
|------|------|----------------|----------|
| S-depth | 构成深度表 ↔ 门禁 | 缺表/缺映射/缺 upgrade ⇒ 不得 pass | 删 verify 接线后 QAS 红 |
| S-evidence | deep 证据 ↔ G3 | 占位词唯一证据 ⇒ FAIL | 证据改 TODO 后红 |
| S-orthogonal | 本表 ↔ DEEPENING | 不互相冒充 | 用 DEEPENING 报告充表 ⇒ QC 不认 |

## 5. Decision Records

| 决策 | 候选 | 裁决 | 理由 | ADR |
|------|------|------|------|-----|
| D-ortho | 合并 vs 正交 | 正交 | Phase 0 Q6/IX4 | — |
| D-na | 无出口 vs 有条件 N/A | 有条件 | Q5 | — |

## 6. Failure Modes and Blast Radius

| 失败模式 | 触发条件 | 影响范围 | 检测信号 | 缓解 / 补偿 |
|----------|----------|----------|----------|-------------|
| 静默跳过表 | 未注册产物 | G2 假绿 | verify FAIL | config paths |
| N/A 滥用 | 乱勾整表 N/A | 漏裁决 | QC 语义+条件写死 | return P1 |
| 形式主义 deep | 无映射 | 假深 | verify 映射核 | return P1 |

### 结构影响面证据（CodeGraph）

| 字段 | 值 |
|------|-----|
| 触发？ | N/A + 理由：未命中三触发（无业务 seam / 无新基础设施 / 非架构体检加深） |
| 查询 | — |
| 命令 | — |
| 摘要 | — |
| 对设计的含义 | — |

## 7. API / Contract Changes

**跨端契约适用？** 否（N/A 理由：无 HTTP/MQ/跨 FE·BE；产物为 Markdown 与校验器子命令）

## 8. Data Model Changes

**持久化适用？** 否（N/A 理由：无业务持久化模型）

## 9. Migration Strategy

无运行时数据迁移。规则集发布后新活动 change 生效；不追溯历史 change。

## 10. Walking Skeleton / Viability Spike (W0)

| 字段 | 值 |
|------|-----|
| 待验证假设 | verify 能种红/种绿深度表形状 |
| 最薄路径 | 模板 → 本 change 填表 → verify PASS |
| 退出判据 | `verify.py constituent-depth` PASS + selftest 夹具 |
| 失败路由 | 回 §3/实现改校验器 |
| 票号 | T03（规则仓无跨进程 W0；DoD 以校验器闭环代替 L3 运行时） |
| DoD 层 | N/A + 理由：无跨进程/MQ/UI 运行时；以可复跑校验器为闭环 |

## 11. Evolution / Revisit Triggers

| 决策 | 复评触发条件 | 复评动作 |
|------|--------------|----------|
| 不做 AST | 空心假绿复发且形状核不够 | 新 change 加深空心核 |
| 种子层集合 | 漏层类攻击反复命中同一缺失层 | 增种子 |

## 12. Landing Order

1. 模板 + config 产物/G2 paths  
2. glossary 已有 → AGENTS/WORKFLOW/gate-quality 接线  
3. `verify.py constituent-depth` + 命令表  
4. 本 change 规约 delta + 共享规约  
5. 专家边界句  
6. 运行时副本 revision（授权后）

## 13. 质量属性覆盖自查

- [x] QAS 有 fitness
- [x] 难回退双候选
- [x] 失败模式
- [x] W0/闭环 N/A 理由
- [x] S1–S5 human-ok（用户授权）
- [x] §14 N/A

## 14. 主路径逻辑流（逐步）

N/A + 理由：单仓规则/校验器 change，无跨 seam 运行时消息流。

## 15. 设计期探针（可选）

| probe | 命令 | 预期 | 失败路由 |
|-------|------|------|----------|
| depth-shape | `python3 scripts/verify.py constituent-depth` | PASS | 回 T03 |
