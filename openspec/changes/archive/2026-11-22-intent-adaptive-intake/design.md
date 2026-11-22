# 设计说明：intent-adaptive-intake

## §0 设计会话状态（S1–S5）

| 步 | 状态 | 备注 |
|----|------|------|
| S1 范围冻结 | human-ok | proposal 左集合 S1–S5 |
| S2 驱动/QAS | human-ok | 见 §2 |
| S3 候选 | human-ok | 无多方案；selection N/A |
| S4 契约/模板 | human-ok | clarify / requirement-trace / AS 映射 |
| S5 落地序 | human-ok | T00→T05 |

## 1. Architecture Overview

在既有 `verify.py` Report 管线上增加两个检查函数与模板形状；规则层声明 advisory 分级与命令可达性。无新运行时服务。

## 2. Architecture Drivers / Quality Attribute Scenarios

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|----------------|
| QAS-1 可发现性 | 新人写 clarify | 模板引导画像与 REQ | 画像字段非空 + ≥1 REQ | templates/clarify.md | `verify.py intake` |
| QAS-2 可追溯性 | G2/G3 审 REQ | 每条 REQ 有设计/任务/AS 或测试/证据 | 差集空 | requirement-trace 双落点 | `verify.py trace` |
| QAS-3 默认不误伤 | 旧 change 缺画像 | `all` 仍可 PASS | 非 strict 无 FAIL | ADVISORY_CHECKS | selftest soft intake |
| QAS-4 可升严 | CI 传 `--strict` | 缺口 ⇒ FAIL | exit≠0 | set_strict | selftest strict 夹具 |
| QAS-5 防 drift | Phase 3 填证据 | 不废 G2 哈希 | G2/G3 分文件 | config 注释 + 模板纪律 | `python3 scripts/verify.py presence` + `workpad` 哈希复算 |

## 3. Candidate Options and Trade-offs

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| A 扩展既有 verify.py | 与现有量具同源 | 无新依赖、命令表可复用 | 单文件变大 | 高 | **采纳** | 单文件不可维护时拆模块 |
| B 独立 intake-trace 脚本 | 隔离演进 | 边界清晰 | 双入口漂移、commands 双维护 | 中 | 否决：违背单一校验器入口 | 校验器强制拆包时重评 |
| C 新建 fatal gate-id | 强阻断 | 强制补画像 | 误伤存量 change | 低 | 否决：用户要求先 advisory | 误报率可接受且用户授权升 fatal |

## 3′. 机制如何支撑（业务落地支撑）

| ID | 业务结果 | 机制 | 映射 |
|----|----------|------|------|
| BL1 | Phase 0 画像可机械核对 | check_intake + 模板 §0 | IA-R1 / REQ-PROFILE |
| BL2 | REQ 不丢追溯 | check_trace + 双落点 | IA-R2 / REQ-TRACE |
| BL3 | 人知道要跑检查 | 命令表 + AGENTS advisory | IA-R3 / REQ-WIRE |
| BL4 | 报告字段可解析 | A-T00 selftest | IA-R4 / REQ-AT00 |
| BL5 | 样例可套用 | order-export + selftest 夹具 | IA-R5 / REQ-EXAMPLE |

## 4. Seams

- 模板 ↔ 解析器（节标题 / 列数）
- CLI ↔ ALL_CHECKS 注册
- G2 trace 文件 ↔ G3 evidence 副本（禁止共用路径）

结构影响面：**N/A**（本 change 为规则集/校验器增强，无跨进程契约、无新中间件）。

**探深 N/A**：未命中跨进程/新基础设施触发；DEEPENING / design-it-twice 不适用。

## 5. 决策记录

见 clarify 决策账本 D1–D5；无独立 ADR（无架构选型）。

## 6. 失败模式

见 architecture.md §3。

## 7. API / Contract

- 子命令：`intake`、`trace`
- 全局：`--strict`（ADVISORY_CHECKS 升 FAIL）
- 检查名属于 BUSINESS_SEGMENT

## 8. Data Model

无持久化；内存 Report 行 + markdown 产物。

## 9. Migrations

旧 change：缺画像时非 strict 仅 ADVISORY；鼓励下次改 clarify 时补齐。

## 10. Walking Skeleton

W0：合规 clarify + G2/G3 trace → `intake`/`trace` PASS → `selftest` 含 A-T00。DoD 层 L3（量具）。

## 11. Evolution

若将 intake/trace 升 fatal，须单独 change 改 AGENTS 门禁分级表。

## 12. 落地顺序

T00 脚手架 → T01 模板 → T02 检查实现 → T03 规则/配置接线 → T04 样例+selftest → T05 证据。

## 13. 自查

- [x] advisory 默认
- [x] G2/G3 分文件
- [x] 命令表可达
- [x] 无新依赖
- [x] 运行时副本降级路径写明

## 14. 逻辑流

```text
clarify 解析 → 画像枚举/REQ 行/必答维
trace 解析 → REQ 覆盖 + 相位列约束 + 孤儿 AS
→ _advisory_status → Report.add
```
