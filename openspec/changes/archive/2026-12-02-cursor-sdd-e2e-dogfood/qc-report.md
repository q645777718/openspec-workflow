# QC Report: cursor-sdd-e2e-dogfood

**Change**: `cursor-sdd-e2e-dogfood`
**结论**: `pass`
**返工模式**：`—`
**attempt**: `2`
**审查者角色**: `project-manager-senior`（只审不修）
**isolation**: `new-context`
**review_mode**: `fresh-session`
**identity_verified**: `false`
verified: true
**baseline-hash**: `61506eb4ed4c`
**被审产物集**: `openspec/changes/cursor-sdd-e2e-dogfood/proposal.md` + `design.md` + `specs/cursor-sdd-e2e-dogfood/spec.md` + `execution-contract.md` + `acceptance-samples.md` + `acceptance-attack-list.md` + `equivalence-inventory.md` + `architecture-fitness.md` + `constituent-depth.md` + `human-brief.md` + `requirement-trace.md` + `selection-matrix.md` + `test-strategy.md` + `tasks.md` + `clarify.md`（范围/DoR）+ `requirements-decomposition.md`（业务落地主路径 N/A）+ `CONTEXT.md` + `docs/adr/INDEX.md`（冲突核对）

> **硬隔离**：attempt 2 回归仍为独立新 context 审文件；未继承实现者中间推理；未把 workpad 门禁行当作质量真相。Cursor H1 fallback，`identity none` ⇒ `identity_verified=false`。不得把本通道叙述为原生弹窗。
> **本轮原因**：G2 原 baseline `21a98e7cbc4c` 之后，Phase 3 改写了被审集成员 `execution-contract.md` ⇒ G2 drift；须本轮重过。新聚合 **baseline-hash**: `61506eb4ed4c`。
> **填空纪律（N7）**：下方「语义对抗」三节每节均有 finding 或 `N/A + 理由`。
> **变更类型**：Type A 宿主狗粮（验证既有 SDD 控制面；非产品代码变更；非规则层变更 ⇒ 运行时副本 DoD 条 N/A）。

## 结论

**结论**：`pass`
**返工模式**：`—`
**依据**（**本结论只对本报告「被审产物集」覆盖范围内成立；G2 重过不等于 G3–G5 已成立**）：
- **契约 delta 仅为状态/AS-ref**：`Status` designed→implementing；T-design/T-qc/T-h1/T-replay → `done`（含 T-design AC `[x]`）；T-h1 `AS refs` 增列既有 `AS-H1-3`。无新票、无新需求、无范围扩大、无主线代码。
- 上轮 fatal G2 形状抽查仍成立：R1–R5 ↔ V1-R1-1…V5-R5-1 差集空；spec 无路径/代码；G/B、边界类、构成深度/业务落地合法 N/A、选型 reuse 未改。
- 未发现使验收不可测或偷扩/偷减提案的缺口。trace 对 `AS-H1-1..3` 省略写法仍为 advisory。

## Mechanical checks（fatal 七项 + 既有）

| 检查 | 结论 |
|------|------|
| Validation Matrix | pass（6 列：验证项 ID / 场景/输入 / 期望 / 方法 / 证据落点 / 分级；8 行 V1-R1-1…V5-R5-1 均为 fatal） |
| Definition of Done | pass（可勾选可判定条齐全；**非规则层 change** ⇒ 运行时副本同步条 N/A） |
| R↔V 覆盖 | pass（R1↔V1-R1-1/2；R2↔V2-R2-1/2；R3↔V3-R3-1；R4↔V4-R4-1/2；R5↔V5-R5-1；差集空） |
| 规约无路径/代码片段 | pass（`spec.md` 无 `scripts/`、无代码围栏） |
| 双向样本 G/B | pass（spec「双向样本」8 个 V 项均成对；`acceptance-samples.md` 另有 B-H1-UNBOUND / B-GATE-PENDING） |
| 边界类 R↔E | pass（spec 10 类均有处置；7/8/10 为 N/A+理由；其余落到 AS-E2E / AS-H1 / V2） |
| 可证伪证据 | pass（负向：缺门禁行、无归档宣称完成、未批仍 PASS、无哈希答复、冒充弹窗；样本层可抓住） |
| AS 同轮非空 | pass（AS-E2E-1/2、AS-H1-1/2/3、AS-HOST-1、AS-REUSE-1；契约票均挂 AS refs） |
| design §0 无 stale 入 G2 | pass（S1–S5 均为 **human-ok**（2026-12-02）；无 stale 标记入 G2） |
| 等价类清单与样本映射 | pass（INV-1/2/3/4/5/9；样本表「清单行 ID」均填） |
| 攻击清单与角色分离 | pass（作者=`testing-acceptance-author`；对抗=`testing-acceptance-adversary`；Maker≠Checker） |
| 对抗分级与关闭 | pass（ATK-1..6 high → 补 AS 或活库；ATK-7 low → 推迟+触发「出现主线实现 diff」） |
| 漏测探针活库勾选 | pass（P-AS-LAZY-CLASS / P-COUPLE-FAIL 已覆盖；P-CLEAN-CTX / P-SCALE-LADDER N/A+理由） |
| 人读摘要形状 | pass（`human-brief.md` 一句话问题 / 关键决策 / 不做 / 验收一句话 / 任务依赖均非空） |
| 构成深度表或合法整表 N/A | pass（整表 N/A 勾选 + 理由 + 触发条件；无 deep 行 ⇒ 种子层/deep 映射 N/A） |
| 业务落地主路径或合法 N/A | pass（`requirements-decomposition.md` §7 主路径 N/A + 理由 + 触发；design §3′ 同口径） |
| 选型两方案或合法 N/A | pass（design §3 候选 A 采纳 / B harness 否决 / C 改主线否决；`selection-matrix.md` N/A reuse） |
| 术语入表 | advisory（通过）：未新造机制同义词；沿用词汇表「workpad / 门禁 / H1 / 回退」；CONTEXT 无本轮领域新词需求 |
| 意图↔REQ↔设计/任务/AS 追溯 | advisory（通过，有缺口须列明）：INT-1→REQ-1..5 已映射；`verify.py trace` 对 `AS-H1-1/2/3` 报 orphan（映射用 `AS-H1-1..3` 省略写法，未拆成独立 AS 列）。不使验收不可测 |
| architecture-fitness 证据路径 | advisory：QAS-2/QAS-3 证据列为「workpad / 探测 JSON / evidence/ 后续落盘」，路径形状宽松；G3 再落命令+输出即可 |

## 追踪链（意图 → 需求 → 设计/选型 → 任务 → 测试）

> 机械核 = `python3 scripts/verify.py trace`（advisory）。语义冲突由本裁判判断。

| 链路 | 结论 | 证据 / 缺口 |
|------|------|-------------|
| INT → REQ 映射完整 | pass | `requirement-trace.md` §0：INT-1 → REQ-1..5；与 `clarify.md` §0″/§1′ 一致 |
| REQ → design / ADR / selection | pass | REQ-1 主路径；REQ-2/3 Non-Goals / 失败模式；REQ-4 D-tech 复用；REQ-5 Seam-H1。无新 ADR；与 ADR-0001 单一状态、ADR-0002 blocked、ADR-0005 非图运行时无冲突 |
| REQ → task → AS / 测试 | advisory | 契约串行未变。T-h1 AS refs 本轮已含 AS-H1-1, AS-H1-2, **AS-H1-3**, AS-HOST-1。trace AS 列仍可能因 `AS-H1-1..3` 省略写法报 orphan |
| 缺失 / 冲突处置 | advisory | Phase 0 `REQ-n` 与规约 `R-n` **编号不对齐**（clarify REQ-4=复跑 ≈ spec R3；clarify REQ-5=H1 ≈ spec R4+R5；spec R2 合并 clarify REQ-2+REQ-3）。R↔V 在规约内部闭合，不挡 G2；Phase 3/4 引用时须以 spec R/V 为准 |

## 语义对抗（默认 advisory；导致不可测或范围漂移 → Blocking）

### 1. 一致性

> API/契约字段 vs 数据模型 vs 错误路径；术语 vs CONTEXT；与 ADR 冲突。

- **finding 1.1（advisory）**：Phase 0 `REQ-1..5` 与规约 `R1..R5` 不是一一同义。`clarify.md` REQ-4 是「G3=复跑脚本」，规约对应 **R3**；REQ-5 是「Phase3 前 H1」，规约拆成 **R4 未批不得推进** + **R5 宿主诚实**。`acceptance-samples.md`「REQ ↔ AS」按 Phase 0 编号，与 spec VM 的 `V*-R*` 前缀并存。第三方若按数字对齐会误读，但每条 spec R 均有 V 与 G/B，**不构成不可测**。
- **finding 1.2（advisory）**：`human-brief.md` 任务依赖写 `T-replay-evidence`，`execution-contract.md` / `tasks.md` 票号为 `T-replay`。人读层非行为权威，不挡 G2。
- **finding 1.3（advisory）**：`design.md` §13 勾选「§0 S1–S5 无 stale」同时括号仍写「S5 未完」，与 §0 表 S5 **human-ok** 字面矛盾。以 §0 状态列为准，判无 stale 入 G2。
- 无新 HTTP/数据模型字段可冲突；无新 ADR；未把 Cursor 写成 H3 弹窗。

### 2. 遗漏

> 并发与幂等、清洁上下文、耦合链路、量级阶梯、失败回滚、生命周期恢复、权限/脱敏；对照适用边界类。

- **N/A + 理由（并发/清洁/量级/权限脱敏）**：对象为控制面通跑、无业务会话缓存、无调用量阶梯、无新鉴权面。spec 边界类 #7/#8/#10 与活库 P-CLEAN-CTX / P-SCALE-LADDER 已给 N/A+理由。
- **finding 2.1（本轮闭合契约侧）**：T-h1 `AS refs` 现为 `AS-H1-1, AS-H1-2, AS-H1-3, AS-HOST-1`（补挂既有样本，非新行为）。`verify.py trace` 对 `AS-H1-1..3` 省略写法的 orphan 仍可能存在，属追溯列写法 advisory，不挡 G2。
- 失败注入、非法哈希、基线耦合已由 ATK-1..3 / AS-H1-1..3 覆盖。闭环 N/A（无跨业务 hop）合法。

### 3. 过度设计

> MVP / Explicit Non-Goals 外的抽象；无 QAS 驱动的额外层。

- **N/A + 理由**：候选 B（change 内 harness）与 C（本轮改主线）已否决；架构明确不引入新运行时组件；构成深度/业务落地均为合法整表/主路径 N/A。未见无 QAS 驱动的额外层或范围蔓延。

### 对抗 → AS 落点（N10 / T6）

| 对抗项 | 影响 | 建议 | 落到 AS-id 或「新建 AS」 |
|--------|------|------|-------------------------|
| 1.1 REQ vs R 编号偏移 | 可读性误读 | 追溯表注明「REQ-n → spec R-m」；不新建行为 | 现有 V1–V5 / AS-E2E / AS-H1；不新建 AS |
| 1.2 票号 T-replay vs T-replay-evidence | 人读扫读偏差 | 人读 brief 改与契约同名 | 现 `T-replay` / AS-REUSE-1 / AS-E2E-1 |
| 2.1 AS-H1-3 未进 T-h1 AS refs | 本轮已补挂 | 可选：trace 列写全 ID 消 orphan | 现 AS-H1-3（已有样本，不新建） |
| 1.3 design §13「S5 未完」陈留 | 扫读噪声 | 勾选文案与 §0 对齐 | N/A（非行为） |

## Structured issues（可选 JSON 围栏，N9）

```json
[
  {"issue": "Phase0 REQ-n 与 spec R-n 编号不对齐", "impact": "advisory 可读性", "suggestion": "trace 表显式写 REQ→R 对照", "as_ref": "V3-R3-1 / V4-R4-1 / V5-R5-1"},
  {"issue": "trace 可能仍 orphan AS-H1-*（省略写法）；契约 T-h1 已挂 AS-H1-3", "impact": "advisory 追溯形状", "suggestion": "trace AS 列拆开写全 ID", "as_ref": "AS-H1-1 / AS-H1-2 / AS-H1-3"},
  {"issue": "human-brief 票号 T-replay-evidence", "impact": "advisory 人读", "suggestion": "与 execution-contract T-replay 对齐", "as_ref": "AS-REUSE-1"}
]
```

## Blocking (fatal)

无。

## Non-blocking (advisory)

- 🟡 REQ 与 R 编号偏移：以规约 R/V 为验收权威，追溯表建议补对照，不改范围。
- 🟡 `AS-H1-*` trace 省略写法仍可能 orphan；T-h1 漏挂 AS-H1-3 **本轮已修**（仅 AS-ref）。
- 🟡 `human-brief.md` `T-replay-evidence` vs 契约 `T-replay`。
- 🟡 `design.md` §13 仍写「S5 未完」，与 §0 human-ok 不一致。
- 🟡 architecture-fitness QAS-2/QAS-3 证据路径形状宽松；G3 须把命令+实际输出落入 `evidence/`。
- 💭 样本密度：VM 8 项有 G/B；独立 AS 判据 7 条。V2 范围/停住主要挂在 VM 与质检，未另开 AS。对 Type A 复用狗粮可接受，不升 fatal。
- 💭 对抗严重度：ATK-1..6 标 high 与「未批推进/哈希/基线/宿主诚实/证据空洞」匹配；ATK-7 标 low 并给触发条件，合法推迟。分级质量不作 fatal。
- 💭 人读文笔：brief 可扫读；非 fatal。

## limitations

- 本结论覆盖不到：G3 在 G2 drift 后须重新成立（旧 G3 行作废直至 G2 重过并写新 baseline）；G4/G5 归档是否完成。本报告不把契约票 `done` 当作门禁 `pass`。
- 本结论不覆盖：正确性缺陷专项、安全渗透、性能退化判定（本流水线已知空白 / 非本轴）。
- 未解决的未知：light 狗粮撞上「无代码 diff」类 fatal 形状时，按 Q2 停住另开修复 change——该失败模式已设计，本轮未当作已发生的缺陷。
- `identity_verified=false`：H1 fallback，不得声称弹窗 smoke。

## 复核记录（回归验证）

- 上轮：`pass` attempt 1（fatal 形状齐；advisory：REQ/R 编号、AS-H1 orphan、T-h1 未挂 AS-H1-3）。
- 本轮：drift 因 `execution-contract.md` 状态/AS-H1-3（票 done + T-h1 补挂既有 AS-H1-3）；判定无范围漂移。
- 抽查：spec R/V/DoD/样本/对抗/N/A 表未改；无新需求、无主线代码。finding 2.1 契约侧已闭合。

## Routing

- `pass` → 主 Agent 写 G2 baseline-hash `61506eb4ed4c` + `verified=true`（裁判不写台账门禁行）
- 下游 G3 须在本 G2 重过之后才可重新成立；叙述保持 H1，禁止原生弹窗声称。
