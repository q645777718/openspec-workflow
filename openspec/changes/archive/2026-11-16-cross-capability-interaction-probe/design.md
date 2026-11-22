# Design: cross-capability-interaction-probe

**Change**: `cross-capability-interaction-probe`  
**范围权威**: `proposal.md` + `requirements-decomposition.md`  
**前置假设**: 用户授权一路推进至归档；运行时副本可写（已授权并完成）

> 用户授权「中间微调直接做、无需对齐则归档」：S1–S5 视为 **human-ok**。

## 0. 填写顺序

| 步 | 填充章节 | 人工确认焦点 | 状态 |
|----|----------|--------------|------|
| S1 | §1 + Non-Goals | 范围 | **human-ok** |
| S2 | §4 Seams + §7 | 边界 | **human-ok** |
| S3 | §2 QAS + §3 + §5 | 难回退 | **human-ok** |
| S4 | §6 + §10 + §12 + §14 | 闭环 | **human-ok** |
| S5 | AS + contract + spec | 可测性 | **human-ok** |

## 1. Architecture Overview

本 change 增强 **Phase 0 需求拆解形状**与机械门禁，不是业务应用。目标：强制把能力间业务触发写成 WHEN→THEN，或合法声明无联动。

```text
[业务点 ≥2 / 联动话术]
        │
        v
[cross-capability-probe] → [需求拆解·跨能力业务交互表]
        │
        +--> [无跨能力联动 + 理由] （合法空表出口）
        │
        v
[verify.py delivery-chain] --形状 FAIL--> 不得宣称 G0 结束
        │
       PASS
        v
[Phase 1+]
```

**结构影响面证据**：规则/文档 change，三触发不命中产品代码 seam → **N/A + 理由**。

## 2. Architecture Drivers / Quality Attribute Scenarios

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|---------------|
| QAS-1 防并列孤岛 | 两能力且存在触发语义 | 交互表有 IX 行 | delivery-chain PASS | 强制交互节 + 探针 | `verify.py delivery-chain` |
| QAS-2 合法空表 | 单能力或确认无触发 | 勾选无联动+非空理由 | 形状 OK | 无联动出口 | 种红去掉理由 → FAIL |
| QAS-3 技能可挂载 | Phase 0 派发 | skill 存在且计入 31 | skill-count PASS | 本仓自建技能 | `verify.py skill-count` / `skills` |

## 3. Candidate Options and Trade-offs

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 | 改选触发 |
|------|----------|------|------|--------|------|----------|
| A 薄探针+拆解节 | 对准失败模式 | 轻、可机械核对 | 不覆盖完整 Event Storm | 高 | **采纳** | 反复漏交互且形状仍绿 |
| B vendor event-storm | 更完整 | 过程墙丰富 | 与 grilling 重叠、重 | 中 | 否决 | 用户显式要求工作坊默认化 |

## 4. Seams

| Seam | 位置 | Interface 要点 | 删除测试 |
|------|------|----------------|----------|
| S-DecompShape | 需求拆解模板 ↔ G0/delivery-chain | 交互节字段；无联动出口 | 删节 → delivery-chain FAIL |
| S-ProbeSkill | `cross-capability-probe` ↔ product-manager | 一次一问；只写拆解 | 删技能 → preflight/清单漂移 |
| S-VerifyShape | delivery-chain ↔ 活动拆解文件 | IX 行或无联动+理由 | 空表活动拆解 → FAIL |

## 5. Decision Records

| 决策 | 裁决 | 理由 | ADR |
|------|------|------|-----|
| D1 参考选型 | Event Storm Policy 记法，不整包 vendor | 对准 Policy 缺口 | — |
| D2 fatal 范围 | 只卡形状与声明 | 语义不可复算 | — |
| D3 技能形态 | 本仓薄技能进清单 | 可 preflight；计数 31 | — |

## 6. Failure Modes and Blast Radius

| 失败模式 | 触发 | 影响 | 检测 | 缓解 |
|----------|------|------|------|------|
| 空表放行 | 无 IX 且无无联动 | 孤岛复发 | delivery-chain | FATAL 形状 |
| 借口清单冒充 | 只填接口表 | 无触发关系 | 探针纪律 | 模板分节说明 |
| 副本不同步 | 未 rsync | 运行时死文档 | revision | DoD；已同步 |
| 勾选逃避 | 假无联动 | 漏交互 | 对抗探针 | 人工确认 |

## 7. API / Contract

**条件强制**：本 change **无**跨 FE·BE HTTP/消息业务契约 → **N/A + 理由**（交付物为规则集模板与校验器）。

机械契约：`verify.py delivery-chain` 输出 ERROR/WHY/FIX。

## 8. Persistence / DDL

**N/A + 理由**：无持久化模型变更。

## 9–11. 安全 / W0 / 可观测

- 安全：文档与脚本；无新攻击面。  
- W0：**N/A + 理由** — 单规则集、无跨进程运行时骨架；以 delivery-chain 种红闭环代替。  
- 可观测：verify 子命令输出即证据。

## 12. 落地顺序

1. 模板 + glossary + AGENTS/WORKFLOW  
2. skill + product-manager 边界  
3. verify + invariants + record-skills  
4. 种红证据 + 运行时同步  

## 13. 结构影响面证据

**N/A + 理由**：规则集变更，未触及目标仓产品 seam / 公共接口实现。

## 14. 逻辑流

见 §1 文本图；闭环 = 空表 FAIL + 有 IX PASS + revision 对齐。
