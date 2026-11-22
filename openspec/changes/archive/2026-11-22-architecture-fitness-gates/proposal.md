# Proposal: architecture-fitness-gates

**Change**: `architecture-fitness-gates`  
**范围权威**: Phase 0 对齐记录（`human-brief.md` / `clarify.md` / `requirements-decomposition.md`）+ 相关 ADR  
**前置**: Change A（`intent-adaptive-intake`）已归档；本仓为规则集/校验器量具增强

## 0. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 问题 | 架构断言停留在 design 散文，高优 QAS / Seam / ADR 缺可复跑量具 |
| 交付 | architecture-fitness 模板 + 校验器检查 + 规则/配置/selftest 接线 |
| 不做 | Change C；不升 fatal gate-id；未授权不同步运行时副本 |
| 人读 brief | `human-brief.md`（与 design 同轮） |

## 1. Problem Statement

流水线已有「结构影响面」纪律与 `check_architecture`（候选方案 / QAS 形状），但仍可出现：高优 QAS 只写「人工对照」、Seam 变更无 CodeGraph/兜底输出、被引用 ADR 缺 Consequences/Revisit、审查轴不引用适应度证据。结果是架构「看起来写过了」却无法机械证伪，假绿可进入 G2/G3。

## 2. Proposed Solution

- 新增适应度四节模板（约束 / QAS fitness / Seam 影响面 / ADR 一致性），并改设计模板 §2/§4 与审查报告 Architecture & Risk 轴引用纪律。
- 新增校验器检查 `architecture-fitness`：存在性、命令+频率/证据、Seam 的 CodeGraph|兜底输出、整表 N/A 合法性、被引用 ADR 可解析且含 Consequences/Revisit。
- 增强既有架构检查：难回退决策缺 ADR ⇒ advisory / `--strict` FAIL。
- 默认 advisory；`--strict` 升 FAIL；接入命令表、规则文档 advisory、配置清单 G2/G3 paths、量具自证正负样本。

## 3. Alternative Approaches Considered

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| A 扩展既有校验器 + 新模板 | 与现有量具同源；stdlib | 单一入口、selftest 可复用 | 校验器文件继续增大 | 高 | **采纳**（D2） | 单文件不可维护时拆模块 |
| B 独立 fitness 脚本 | 边界清晰 | 演进隔离 | 双入口与命令表双维护 | 中 | 否决：违背单一校验器入口 | 规则层强制拆包时重评 |
| C 新建 fatal gate-id | 强阻断 | 强制补证据 | 误伤存量 change | 低 | 否决：D2 先 advisory | 误报率可接受且用户授权升 fatal |

## 4. Impact Analysis

| 影响面 | 说明 |
|--------|------|
| 模块 / 服务 | 规则集模板、校验器子命令、配置清单 paths；无新业务运行时服务 |
| 上游 / 下游 | Phase 1 填写适应度表 → Phase 2/3 机械核 → Phase 4 审查轴引用 |
| 数据 / 契约 | 无持久化；CLI 子命令与 markdown 表形状为契约面 |
| 运维 / 部署 | 未授权 ⇒ 运行时副本死文档声明；默认不阻断规则层验收 |
| 风险 | CodeGraph 缺失被静默跳过 → D1 双无 ADVISORY/strict FAIL |

结构影响面：本 change **触及校验器/模板公共接口**（量具 seam），证据落在本 change 的 `architecture-fitness.md`（见 design §4 / §6）。

## 5. Source Items

- `S1`：可执行架构适应度四节表（REQ-FIT / REQ-TPL 模板侧）
- `S2`：Seam 影响面 CodeGraph|兜底（REQ-SEAM）
- `S3`：被引用 ADR 可解析 + Consequences/Revisit；难回退缺 ADR advisory/strict（REQ-ADR）
- `S4`：校验接线 ALL_CHECKS / 命令表 / AGENTS / config / selftest（REQ-WIRE）
- `S5`：design §2/§4 与审查轴引用纪律（REQ-TPL）

### 5.1 范围表（含 REQ ID）

| 源条目 | REQ ID | 内容 | 三态 | 落点/依据 |
|--------|--------|------|------|-----------|
| S1 | REQ-FIT | 高优 QAS fitness = 命令+频率+证据；禁人工对照 | 本次纳入 | 本 change |
| S2 | REQ-SEAM | Seam 须 CodeGraph 或兜底命令+实际输出 | 本次纳入 | 本 change |
| S3 | REQ-ADR | 被引用 ADR 可解析+Consequences/Revisit；难回退缺 ADR advisory/strict | 本次纳入 | 本 change |
| S4 | REQ-WIRE | architecture-fitness 接线与 selftest | 本次纳入 | 本 change |
| S5 | REQ-TPL | 模板 + design/review 纪律 | 本次纳入 | 本 change |

> **原理上限登记**：
> 1. **输入不可枚举**（触发条件 = 未来以散文追加 fitness 规则而未编号时，须先编号化再闭包）；
> 2. **源材料自身不完整**（触发条件 = Change C 细节未展开时，本提案只保证 Change B 左集合不丢）。

## 6. Explicit Non-Goals

- **不实现 Change C**（test-evidence / quality-metrics 等）。
- **不把 architecture-fitness 升为独立 fatal gate-id**（保持 advisory + `--strict`）。
- **未授权时不同步用户作用域运行时副本**（降级为 advisory 死文档声明）。
- 不 vendor CodeGraph 引擎源码；不以全局安装为唯一故事。
- 不硬编码某一语言栈的 lint/构建命令作为唯一合法 fitness。

## 7. Success Criteria

- Seam 无影响面证据：非 strict ADVISORY；`--strict` FAIL。
- CodeGraph 不可用但兜底有实际输出：可通过。
- 高优 QAS 仅「人工检查/人工对照」：`--strict` FAIL。
- 模板 + `check_architecture_fitness` + 接线 + selftest 正负样本绿。

## 8. Open Questions

无阻塞开放项。OQ-REV：默认不授权运行时副本（见 DoD 降级）。
