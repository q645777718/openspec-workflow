# QC Report: verify-honesty-and-scope

**Change**: `verify-honesty-and-scope`
**结论**: `pass`
**返工模式**（`return` 时必填）：`—`
**attempt**: `1`
**审查者角色**: `project-manager-senior`（只审不修）
**isolation**: `new-context`
**被审产物集**: `specs/verify-honesty/spec.md` + `execution-contract.md` + `design.md` + `acceptance-samples.md` + `acceptance-attack-list.md` + `equivalence-inventory.md` + `human-brief.md` + `constituent-depth.md` + `requirements-decomposition.md` + `proposal.md`（对照 CONTEXT / ADR / 词汇表）

> **硬隔离**：本轮独立 subagent、`isolation=new-context`；未携带实现者中间推理。
> **填空纪律（N7）**：下方「语义对抗」三节均有 finding 或显式处理。

## 结论

**结论**：`pass`
**返工模式**：`—`
**依据**：
1. 机械核对（Validation Matrix / DoD 含运行时副本条 / R↔V 空差集 / 规约无路径代码 / 双向 G·B / 边界规程 N/A / 可证伪节 / 等价类映射 / 对抗分级关闭 / 人读 brief / 构成深度 / 业务落地）均成立；仓库内 `verify.py specs|human-brief|constituent-depth|business-landing|acceptance-coverage|test-quality|delivery-chain|scope` 对本活动 change 相关形状均为 PASS。
2. 范围与提案 Non-Goals 一致（仅重钉 G3；不扩 G4/G5；不新增 gate-id）。
3. 仅存文档元数据陈旧与 Phase 1 对抗者代填降级，不阻断可测性；按用户授权「仅微小文档缺口可 advisory 仍 pass」处置。

## Mechanical checks（fatal 七项 + 既有）

| 检查 | 结论 |
|------|------|
| Validation Matrix | pass（VH-R1-1…VH-R7-1 fatal 六列齐；VH-X-1 advisory） |
| Definition of Done | pass（含「运行时副本已同步，且其派生标记的 `revision` 已更新」；规则变更类满足） |
| R↔V 覆盖 | pass（R1–R7 ↔ VH-R1–R7；差集空；`verify.py specs` PASS） |
| 规约无路径/代码片段 | pass（手工启发式 0 命中；资产角色名表述） |
| 双向样本 G/B | pass（新增 VH-R1…R7 均成对；INV-20 / 既有未改项已登记触发） |
| 边界类 R↔E | pass（规程类整表 N/A + 理由；失败注入由 B-VH-* 覆盖） |
| 可证伪证据 | pass（acceptance-samples「可证伪固定样本」节存在；证据落点 Phase 3） |
| AS 同轮非空 | pass（与 design 同轮；非空表 + Failure↔AS） |
| design §0 无 stale 入 G2 | pass（S1–S5 均为 human-ok / blanket APPROVED） |
| 等价类清单与样本映射 | pass（INV-1…19 → AS；INV-20 推迟+触发；活库 4 探针勾选） |
| 对抗清单角色分离 + 分级关闭 | pass（独立文件；ATK-1…10 均有严重度与关闭；独立复核见下） |
| 人读摘要形状 | pass（`verify.py human-brief` PASS） |
| 构成深度表 | pass（L1/L2/L5/L6 deep 映射齐；L3/L4/L7 N/A；`verify.py constituent-depth` PASS） |
| 业务落地主路径 | pass（BL1–BL5 + design §3′；两候选 A/B；`verify.py business-landing` PASS） |
| 术语入表 | advisory（词汇表已含 G3 核验绑定 / change 作用域隔离 / 双结论出口 + `_Avoid_`；VH-X-1） |

## 语义对抗（默认 advisory；导致不可测或范围漂移 → Blocking）

### 1. 一致性

- finding：台账仍为「单一权威状态」、G3 内容哈希排除整份台账——规约 R4 与提案 AA2 / design D1 一致；未与「状态在台账」ADR/词汇表冲突（词汇表 `_Avoid_` 已钉「不得用状态权威推导哈希必含台账」）。
- finding（非阻塞）：`requirements-decomposition.md` 文首仍写「Phase 0 待用户确认」，与 workpad「用户已 APPROVED」及 proposal 范围权威不一致——**元数据陈旧**，不改行为语义。
- finding（非阻塞）：`.openspec.yaml` `phase: 0` 未随阶段推进更新——台账进度为准，不构成规约冲突。

### 2. 遗漏

- finding：ATK-5（`--change` 未接到全部 `change_dirs` 消费者）为 high；契约 T03 已要求「枚举一切调用点」+ B-VH-R6-1。**独立复核**：关闭合法，但实现前呼叫点清单仍开放——属 Phase 3 执行风险，已有可证伪夹具，不构成 Phase 2 不可测。
- finding：ATK-1（派生「通过率」仍含 SKIP）——B-VH-R1-1 已禁 SKIP 进通过计数；若实现另增通过率展示面须同禁。关闭合法。
- finding：边界 10 类整表 N/A（规程类）合法；清洁上下文 / 耦合 / 量级探针 N/A 理由充分。
- `N/A + 理由`：无业务并发/幂等/权限脱敏运行时——本 change 为量具硬化。

### 3. 过度设计

- finding：候选 B（半文件哈希）、隐式依赖扫、双子命令均已否决并入 Non-Goals；本轮不扩 G4/G5、不新增 gate-id——无 MVP 外抽象层。
- finding：双结论明确「不新增 gate-id」——避免第三套门禁分级（AA6）。不过度。

### 对抗 → AS 落点（N10 / T6）

| 对抗项 | 影响 | 建议 | 落到 AS-id 或「新建 AS」 |
|--------|------|------|-------------------------|
| ATK-1 通过率假绿 | high | 实现时断言通过计数与任何派生率均不含 SKIP | `B-VH-R1-1` |
| ATK-2 selftest 子集假绿 | high | 检查名双向差集 | `G/B-VH-R2-1` |
| ATK-3 缺证据 SKIP | high | FAIL + 第二段否 | `B-VH-R3-1` |
| ATK-4 paths 仍仅台账 | high | T01/T04 同步 | `B-VH-R4-1` |
| ATK-5 过滤漏消费者 | high | T03 全消费者；隔离夹具 | `B-VH-R6-1` |
| ATK-6 双结论退出码漏挂 | high | 任段 FAIL⇒非0 | `B-VH-R7-1` |
| ATK-7 空 evidence churn | low | 推迟保留 | 推迟（触发=无意义 drift） |
| ATK-8 静默收窄全扫 | high | R6 未传=全扫 | `G-VH-R6-1` |
| ATK-9 deep 无 CLI 证据 | low | 已绑命令 | 已覆盖 |
| ATK-10 顺手改 G4/G5 | high | Non-Goals + 票禁改 | DoD「未扩大」 |

## Structured issues（可选 JSON 围栏，N9）

```json
[
  {"issue": "requirements-decomposition 文首状态仍写 Phase 0 待确认", "impact": "读者误判 G0 未过", "suggestion": "Phase 3 顺手改文首为 APPROVED 或删陈旧句；非回流", "as_ref": "N/A-doc"},
  {"issue": "Phase 1 对抗清单由架构师代填（Maker≠Checker 降级）", "impact": "攻击视角可能偏软", "suggestion": "本轮 G2 已独立复核 ATK-1…10；后续 change 应分派 testing-acceptance-adversary", "as_ref": "ATK-1,ATK-5"},
  {"issue": "拆解 BL 映射列用非正式『G-/B- 汇总形状』而非 VH-R*", "impact": "扫读略糊", "suggestion": "可选微调为 VH-R1-1 等；design §3′ 与 INV 已可追溯", "as_ref": "BL1-BL5"}
]
```

## Blocking (fatal)

（无）

## Non-blocking (advisory)

- 🟡 `requirements-decomposition.md` / `.openspec.yaml` 阶段元数据陈旧——不阻断；实现期可顺手对齐。
- 🟡 Phase 1 对抗者声音为架构师代填；本轮独立复核通过 ATK 分级与关闭合法性；登记提醒后续分派真·adversary。
- 🟡 拆解 BL 的 VM 列措辞偏笼统；不构成映射缺失（机械核已 PASS；design §3′ + INV 可追溯到 VH-R*）。
- 🟡 词汇表三术语似已提前写入权威源——T01 应核对「已齐则免重复改写」，避免无意义 diff。
- 💭 样本密度 / 对抗严重度文笔 / 人读文笔：adequacy OK；不升 fatal。
- 💭 ATK-7 推迟触发条件保留；不得在实现中静默加语义过滤（Non-Goals）。

## limitations

- 本结论覆盖不到：实现正确性、`--change` 全部调用点是否在代码中真实接满、运行时副本是否获用户授权同步、G4/G5 可复算债务。
- 未解决的未知：当前仓库 `verify.py` 尚无 `--change`（属本 change 待实现；样本已按实现后行为书写）。
- `pass` **只**表示本门禁覆盖范围内五门机械/形状成立，**不得**读成「校验器已修好」或「代码没问题」。

## 复核记录（回归验证）

- 上轮：无（首轮 G2；`attempt=1`）
- 本轮：首检；Blocking 空；机械命令复跑见上表。

## Maker≠Checker 独立复核（ATK-1 / ATK-5）

| ATK | 独立结论 |
|-----|----------|
| ATK-1 | 关闭充分：R1 + B-VH-R1-1 + INV-4；实现须覆盖任何「通过率」派生面 |
| ATK-5 | 关闭充分：R6 + B-VH-R6-1 + T03 笔记；Phase 3 须交付消费者枚举证据（命令+输出），否则自证夹具应红 |

## Routing

- `pass` → 主 Agent 写 G2 baseline-hash + `verified=true`（裁判不写台账门禁行）
- `return` → 不适用
