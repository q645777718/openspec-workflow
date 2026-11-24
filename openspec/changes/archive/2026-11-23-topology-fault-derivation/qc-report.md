# QC Report: topology-fault-derivation

**Change**: `topology-fault-derivation`
**结论**: `pass`
**返工模式**: `—`
**attempt**: `2`
**审查者角色**: `project-manager-senior`（只审不修）
**isolation**: `new-context`（本轮独立 subagent context；未复用首轮推理，未读取实现者中间推理）
**被审产物集**: `specs/fault-derivation/spec.md`、`execution-contract.md`、`design.md`、`acceptance-samples.md`、`acceptance-samples/samples.md`、`acceptance-samples/adversary.md`、`equivalence-inventory.md`、`acceptance-attack-list.md`、`human-brief.md`、`constituent-depth.md`、`selection-matrix.md`、`architecture.md`、`architecture-fitness.md`、`test-strategy.md`、`requirement-trace.md`、`coverage-matrix.md`、`requirements-decomposition.md`、`clarify.md`（对照 `proposal.md` / `CONTEXT.md` / `adr/0001-fault-derivation-advisory.md`；佐证 `workpad.md` / `evidence/**`）
**独立验证判定（裁判）**: `verified: true`

> **硬隔离**：本报告在独立 context 中产出。`isolation=new-context` 成立，结论效力不降级。
> **填空纪律（N7）**：下方「语义对抗」三节均给出 finding，无 `N/A` 空节。

## 结论

**结论**：`pass`
**返工模式**：`—`
**依据**：首轮 4 项 Blocking 在**被审产物集内**已全部关闭，且 9 条指定命令与 `all` 全绿（`PASS=39 FAIL=0 SKIP=0`）：
① 双向样本已按 6 个新增验证项成对（`test-strategy.md` §4‴ + `acceptance-samples.md` 12 条 G-/B-），`FD-R1-2` 已合并入 `FD-R1-1`，Validation Matrix / R↔V / 缺口登记同步；
② `equivalence-inventory.md` 定义 6 个 EQ（含 `EQ-WIRE` / `EQ-REV`）并新增「活库勾选」段，逐条处置 4 个探针；
③ 双份样本/攻击清单已收敛为指针，根 `acceptance-samples.md` / `acceptance-attack-list.md` 为唯一表体，S1/S4 触发口径与实测「触发 2/7」一致；
④ 业务落地映射的 BL1–BL4 全部落在真实存在的 VM/样本 ID 上，`FD-R3-2` / `G-FD-3` / `REQ-FD-5` 悬空与 `T-FD-S1/S4` 分叉已消除。

**独立验证判定**：`verified: true`（本裁判判定；由主 Agent 写入台账，裁判不写台账）。

> **覆盖声明**：本结论**只对上述被审产物集与本次 9 条复跑命令的覆盖范围成立**，**不等于「没有问题」**。未覆盖实现正确性、性能/安全、Phase 4 三轴审查；残留的非阻断项（尤其 `design/` 陈旧副本与攻击清单旧 ID）须在 G3/归档前清理。

## Mechanical checks（fatal 七项 + 既有）

| 检查 | 结论 |
|------|------|
| Validation Matrix | pass（6 列；6 行：FD-R1-1、R2-1、R3-1、R4-1、R4-2、R4-3；分级均 ∈ {fatal, advisory}） |
| Definition of Done | pass（含「运行时副本已同步，且其派生标记的 `revision` 已更新」条） |
| R↔V 覆盖 | pass（R1→FD-R1-1；R2→FD-R2-1；R3→FD-R3-1；R4→FD-R4-1/2/3；双向差集为空） |
| 规约无路径/代码片段 | pass（除 frontmatter 与术语 `revision` 外无路径/代码块） |
| 双向样本 G/B | pass（6/6 VM 项成对；`test-strategy.md` §4‴ 承载；缺口登记＝无 + 触发条件） |
| 边界类 R↔E | pass（本 change 无新增/修改 seam ⇒ 差集为空；标准表头与零触发 N/A 已声明）；10 类「整节 N/A」显式声明仍缺 → advisory |
| 可证伪证据 | pass（`evidence/fault/{fault-derivation-out,selftest-catch,commands-out,revision-out}.txt` + `evidence/test-results.md`；三负样本均抓住） |
| AS 同轮非空 | pass（根 `acceptance-samples.md` 唯一表体；子目录两文件已改为指针） |
| design §0 无 stale 入 G2 | pass（root `design.md` §0 S1–S5 齐且非 stale）；`design/` 陈旧副本仍在 → advisory |
| 术语入表 | pass（词汇表含三术语；`CONTEXT.md` 的 S1–S7 已与模板/词汇表对齐） |

### 增列 fatal 核对（完备度 / 人读 / 构成深度 / 业务落地 / 接线）

| 检查 | 结论 |
|------|------|
| 等价类清单与样本映射完备 | pass（6 个 EQ 均定义；`coverage-matrix` 引用的 `EQ-OK/MISS/FLAKY/NOT-CAUGHT/WIRE/REV` 全部可解析）；5 条 G- 样本未回填 EQ 行 → advisory |
| 验收对抗攻击清单存在且角色分离 | pass（adversary 角色 + Maker≠Checker 声明；`samples.md`/`adversary.md` 已指针化）；模板「依据（清单行/活库）」列缺失 → advisory |
| 对抗项均已分级且关闭合法 | pass（4 项均 high、均有具名关闭机制与样本）；A-FD-2/A-FD-3 关闭栏仍写旧 ID `B-FD-3`/`B-FD-2` → advisory |
| 漏测探针活库勾选纪律 | pass（`P-CLEAN-CTX`/`P-COUPLE-FAIL`/`P-SCALE-LADDER` 判 N/A 附理由；`P-AS-LAZY-CLASS` 已勾选） |
| 人读摘要形状 | pass（`human-brief` 必填节非空） |
| 构成深度表存在或合法整表 N/A | pass（合法整表 N/A + 理由 + 触发条件） |
| 业务结果与验收映射完备 | pass（BL1→FD-R1-1/G-FD-R1-1；BL2→FD-R3-1/G-、B-FD-R3-1；BL3→FD-R4-2/G-、B-FD-R4-2；BL4→FD-R4-1、FD-R4-3/G-FD-R4-1、G-FD-R4-3；全部 ID 存在） |
| 选型候选两方案或合法 N/A | pass（A/B 两候选 + 本地基线 + 敏感性 + Kill + Spike + ADR-0001） |
| 命令表双向差集 | pass（子命令 42 / 命令表 42 行） |
| 运行时副本 revision 对齐 | pass（复算 revision = `5aeb55b09ad0`；两份副本同 revision、同 sha256） |

### 复跑命令与关键输出（本轮实际执行）

| 命令 | 关键输出 |
|------|----------|
| `python3 scripts/verify.py all --change topology-fault-derivation` | `PASS=39 FAIL=0 SKIP=0`；「OpenSpec 产物齐全」pass；「业务门禁通过」pass |
| `python3 scripts/verify.py specs --change topology-fault-derivation` | `specs: PASS`；检查 29 份规约；`PASS=1 FAIL=0 SKIP=0` |
| `python3 scripts/verify.py reports --change topology-fault-derivation` | `reports: PASS`；核对 1 份报告（1 份命中，attempt 2 重写后字段可解析） |
| `python3 scripts/verify.py workpad --change topology-fault-derivation` | `workpad: PASS`；核对 2 行门禁记录（1 份台账） |
| `python3 scripts/verify.py completion --change topology-fault-derivation` | `completion: PASS`；必需产物齐（`workpad.md` 已建立） |
| `python3 scripts/verify.py test-evidence --change topology-fault-derivation` | `test-evidence: PASS`（无 advisory） |
| `python3 scripts/verify.py quality-metrics --change topology-fault-derivation` | `quality-metrics: PASS`；`evidence/quality-metrics.md` 整表 N/A（规则集增量，无应用代码度量） |
| `python3 scripts/verify.py fault-derivation --change topology-fault-derivation` | `fault-derivation: PASS`；`test-strategy.md: checked（触发 2/7）` |
| `python3 scripts/verify.py selftest` | `exit=0`；好样本 39 项检查全过；`删已触发 S1` / `断言写线程刚好醒来` / `§4″ 结论未抓住` 三负样本均抓住 |

## 语义对抗（默认 advisory；导致不可测或范围漂移 → Blocking）

### 1. 一致性

- **finding（advisory，须 G3/归档前修）**：`acceptance-attack-list.md` 的 A-FD-2 关闭栏写 `B-FD-3`、A-FD-3 写 `B-FD-2`，而本轮样本已统一为 `B-FD-R3-1` / `B-FD-R2-1`；旧 ID 不再存在。关闭机制（§4″ / `_FAULT_FLAKY`）仍具名，故属标签陈旧而非关闭失效。
- **finding（advisory，须归档前清理）**：`design/` 子目录仍保留 5 份 18:00 陈旧副本；`design/test-strategy.md` 仍用另一套 S1–S7（S7=「跨能力策略冲突」且标触发），与模板/词汇表/root `test-strategy.md`（S7=多实例、未触发）相反；`design/business-landing.md` 仍引用未定义的 `V-FD-*`。该目录已不被任何根产物引用（root `acceptance-samples.md` 的表体权威已改指 root `test-strategy.md`），但作为 change 目录内的第二真相仍有漂移风险。
- **finding（advisory）**：`architecture-fitness.md` §4 仍把 ADR 一致性标 N/A，而 `adr/0001-fault-derivation-advisory.md` 存在且在 `selection-matrix.md` §7 被引用；建议填写 Consequences / Revisit Triggers 对照。

### 2. 遗漏

- **finding（advisory）**：`equivalence-inventory.md` 只回填了 7/12 条样本 ID；`G-FD-R2-1`、`G-FD-R4-1`、`G-FD-R4-2`、`B-FD-R4-2`、`G-FD-R4-3` 未出现在「映射样本」列。EQ 分区本身成立、6 个 VM 项也都有 G-/B-，故不阻断；建议补一列「样本」或说明 G- 样本归入哪个分区。
- **finding（advisory）**：`acceptance-samples.md` 的「边界类」未按模板写「本 change 无新增 seam ⇒ `test-quality` R1 十类整体不适用 + 理由」；当前只列 3 行边界。差集为空（无 seam），但显式声明缺失。
- **finding（advisory）**：`evidence/test-results.md` 记录时间 `2026-11-23T09:20+0800` 与 `workpad.md` 的 `23:1x+0800` 不一致；建议统一时间戳口径，避免证据时序复算歧义。

### 3. 过度设计

- **finding（advisory）**：`design/` 五份副本（`design.md` / `test-strategy.md` / `architecture-fitness.md` / `constituent-depth.md` / `business-landing.md`）是首轮遗留的无 QAS 驱动重复产物层，未被任何根产物引用；建议在 Phase 5 归档前删除或改为指针，收敛为单份权威。

### 对抗 → AS 落点（N10 / T6）

| 对抗项 | 影响 | 建议 | 落到 AS-id 或「新建 AS」 |
|--------|------|------|-------------------------|
| 攻击清单关闭栏旧 ID `B-FD-3` / `B-FD-2` | 第三方按 ID 复核会落空 | 改为 `B-FD-R3-1` / `B-FD-R2-1` | 修订 A-FD-2 / A-FD-3 关闭栏 |
| `design/` 陈旧副本（含相反 S1–S7、V-FD-*） | 归档后仍可能被误读为第二权威 | 删除或将五份改为指向根产物的指针 | 无新增 AS；归档前清理 |
| 5 条样本未回填 EQ 行 | EQ↔样本映射不完整 | 补「映射样本」列 | 修订 `EQ-OK` 等行 |
| 十类边界未显式整节 N/A | 模板形状缺口 | 加一行「无新增 seam ⇒ 十类不适用 + 理由」 | 修订边界类节 |
| `architecture-fitness` §4 ADR 一致性 N/A | ADR 追溯弱 | 填 ADR-0001 的 Consequences / Revisit Triggers | 修订 §4 |

## Structured issues（可选 JSON 围栏，N9）

```json
[
  {
    "issue": "acceptance-attack-list.md 的 A-FD-2/A-FD-3 关闭栏仍引用已删除的 B-FD-3/B-FD-2",
    "impact": "按 ID 复核关闭会落空；不阻断（机制已具名、样本以新 ID 存在）",
    "suggestion": "改为 B-FD-R3-1 / B-FD-R2-1",
    "as_ref": "A-FD-2 / A-FD-3 关闭栏"
  },
  {
    "issue": "design/ 仍保留五份陈旧副本，design/test-strategy.md 的 S1–S7 与 canonical 相反",
    "impact": "change 目录内存在第二真相；归档后可能误读",
    "suggestion": "Phase 5 归档前删除或改为指针",
    "as_ref": "无新增 AS；归档清理"
  },
  {
    "issue": "equivalence-inventory 只回填 7/12 条样本 ID",
    "impact": "EQ↔样本映射不完整（不阻断，6 个 VM 项均有 G/B）",
    "suggestion": "补映射列或说明 G- 样本所属分区",
    "as_ref": "EQ-OK / EQ-MISS 等行"
  },
  {
    "issue": "十类边界未写整节 N/A 声明；test-results 时间戳与 workpad 不一致",
    "impact": "模板形状与证据时序有轻微缺口",
    "suggestion": "补 N/A 声明；统一时间戳口径",
    "as_ref": "acceptance-samples 边界类节；evidence/test-results.md"
  },
  {
    "issue": "architecture-fitness §4 ADR 一致性标 N/A，但 ADR-0001 存在",
    "impact": "ADR 追溯弱",
    "suggestion": "填 Consequences / Revisit Triggers 对照",
    "as_ref": "architecture-fitness §4"
  }
]
```

## Blocking (fatal)

**无。** 首轮 4 项 Blocking 已在本轮被审产物集内全部关闭（逐条映射见「复核记录（回归验证）」）。上述语义对抗项均不导致「不可测」或「范围漂移」，按模板归入 Non-blocking；其中 `design/` 陈旧副本与攻击清单旧 ID 须在 G3/归档前清理。

## Non-blocking (advisory)

1. **`acceptance-attack-list.md` 关闭栏旧 ID**：A-FD-2 → `B-FD-R3-1`、A-FD-3 → `B-FD-R2-1`（当前写 `B-FD-3` / `B-FD-2`，已不存在）。
2. **`design/` 五份陈旧副本**：须在 Phase 5 归档前删除或改为指针；`design/test-strategy.md` 的 S1–S7 与 canonical 相反，`design/business-landing.md` 用 `V-FD-*`。
3. **`equivalence-inventory.md` 样本回填**：7/12 条样本 ID 已映射；补齐 `G-FD-R2-1`、`G-FD-R4-1`、`G-FD-R4-2`、`B-FD-R4-2`、`G-FD-R4-3` 或说明其分区。
4. **十类边界整节 N/A**：补「无新增 seam ⇒ `test-quality` R1 十类不适用 + 理由」。
5. **`acceptance-attack-list.md` 缺「依据（清单行/活库）」列**：模板要求列缺失，建议补齐。
6. **`architecture-fitness.md` §4**：ADR-0001 存在却标 N/A，建议填 Consequences / Revisit Triggers。
7. **`evidence/test-results.md` 时间戳**（09:20）与 workpad（23:1x）不一致，建议统一。
8. **VM `FD-R1-1` 通过判据文本**只写失败侧（缺行/非法层次 FAIL），标准表头 PASS 由 `G-FD-R1-1` 覆盖；建议在判据中一并写明，避免读表者误以为未覆盖。
9. **`test-strategy.md` §4‴ 标题**为「双向样本（VM → G/B）」，R7 文本为「双向样本（good / bad）」；实质齐备，建议对齐标题用词。

## limitations

- **本结论覆盖不到**：实现正确性、真实运行性能/安全/a11y、Phase 4 三轴审查；本报告只对 Phase 2 的规约/设计/验收/契约形状与语义一致性成立。`pass` **不等于「没有问题」**。
- **未执行的验证**：目标项目 dogfood（proposal 列为 Change E）；`design/` 陈旧副本未纳入本次被审产物集（故按 advisory 处理，而非 fatal）。
- **未解决的未知**：台账当前只有 G2 attempt 1 的 `return` 行；attempt 2 的 `pass` 行须由主 Agent 写入，本报告不代写。`design/` 副本是否会被归档保留，取决于主 Agent 的 Phase 5 清理动作。
- **职责边界**：本报告只新增/覆盖 `qc-report.md`；未修改任何被审产物，未写台账。

## 复核记录（回归验证）

| 首轮 Blocking | 本轮证据 | 判定 |
|---------------|----------|------|
| #1 双向样本未按新增验证项成对；缺口登记写「无」 | `test-strategy.md` §4‴ 按 6 个 VM 项给 G-/B-（FD-R1-1、R2-1、R3-1、R4-1、R4-2、R4-3）；`acceptance-samples.md` 12 条成对样本；`FD-R1-2` 合并入 `FD-R1-1`；VM 6 行、R↔V 同步；§4⁗ 缺口登记「无」+ 触发条件 | **关闭** |
| #2 等价类未闭合（`EQ-WIRE`/`EQ-REV` 未定义）且缺活库勾选 | `equivalence-inventory.md` 定义 EQ-OK/MISS/FLAKY/NOT-CAUGHT/WIRE/REV；`coverage-matrix.md` 引用的 EQ 全部可解析；新增「活库勾选」逐条处置 4 个探针 | **关闭**（样本回填 7/12 → advisory #3） |
| #3 双份样本/攻击清单、同 ID 异义、S7 判定矛盾、表体权威指旧副本 | `acceptance-samples/samples.md` 与 `adversary.md` 已改为指针；根 `acceptance-samples.md` / `acceptance-attack-list.md` 唯一表体；S1/S4 与实测「触发 2/7」一致；表体权威改指 root `test-strategy.md` | **关闭**（`design/` 陈旧副本仍在、攻击清单旧 ID → advisory #1/#2） |
| #4 业务落地映射悬空（`FD-R3-2` / `G-FD-3` / BL2 维度错配） | `design.md` 与 `requirements-decomposition.md` §7：BL1→FD-R1-1/G-FD-R1-1；BL2→FD-R3-1/G-、B-FD-R3-1；BL3→FD-R4-2/G-、B-FD-R4-2；BL4→FD-R4-1、FD-R4-3/G-、G-FD-R4-3；`REQ-FD-5`→`REQ-FD-4`；`T-FD-1..4` 统一 | **关闭** |

**上轮 advisory 的回归**：

- `CONTEXT.md` 的 S1–S7 枚举已与模板/词汇表一致 → **关闭**。
- `evidence/**` 为空 → 已落盘 `fault/*.txt`、`test-results.md`、`coverage-matrix.md`、`requirement-trace.md`、`quality-metrics.md`；`test-evidence` / `quality-metrics` / `completion` 转 PASS → **关闭**。
- `implement-trace` 的 T04 缺 `path:line` → 已补 `archive-report.md:1`，机械核无 advisory → **关闭**。
- `workpad.md` 缺失 → 已建立（G0 pass / G2 attempt 1 return），`guard` / `completion` / `workpad` 均 PASS → **关闭**。
- 仍残留：`design/` 陈旧副本、攻击清单旧 ID、样本→EQ 回填不全、十类边界 N/A 未显式、ADR 一致性 N/A → 转为本轮 advisory。

**本轮机械事实**：`all` = `PASS=39 FAIL=0 SKIP=0`；`selftest` `exit=0` 且三负样本均抓住；`fault-derivation` 触发 2/7（S1、S4）。

## Routing

- **`pass` → 主 Agent 写 G2 台账行**：由主 Agent 计算 G2 baseline-hash（被审产物集按配置清单展开），在 `workpad.md` 追加 `G2 | 被审产物集 | <baseline-hash> | pass | — | 2 | <时间戳> | true`；裁判不写台账，本报告只给判定 `verified: true`。
- **前置**：台账现有 G2 attempt 1 `return` 行；本次为 attempt 2 `pass`，须新增行而非改写历史行（历史行不可覆盖）。
- **下游**：G2 pass 后可派发 Phase 3 复核 / G3；G3 前建议顺手清理 advisory #1（攻击清单旧 ID）与 10 类边界 N/A 声明；advisory #2（`design/` 副本）须在 Phase 5 归档前完成，否则归档会携带第二真相。
- **复跑口径**：`python3 scripts/verify.py all --change topology-fault-derivation` 应保持 `FAIL=0`；任何被审产物变更须重算 G2 基准哈希并按 `reconcile` 判 drift。
