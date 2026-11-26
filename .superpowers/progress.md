# Superpowers Progress —— 台账总表（跨 change 索引）

**本文件的角色 = 跨 change 的索引，不是任何 change 的状态载体。**

- **派生视图**：本表中的「阶段 / 状态」等字段是从各 change 的 workpad（台账）**派生**出来的索引值；**与 workpad 冲突时，一律以 workpad 为准**。
- **状态唯一权威落点** = 该 change 的 workpad（形状见台账模板 `.superpowers/sdd/progress.md`）。
- 本文件**只做索引**：不在此承载门禁结论、不在此判定状态、不在此记录产物内容。

## Active Changes

| Change | Phase | Status | 门禁基准哈希 | 退回模式 | Started | Completed |
|--------|-------|--------|-------------|---------|---------|-----------|
| `sdd-agent-delivery-chain` | 5 | 已归档（archived） | G2=`ccf828cca6e2` / G3 verified | G2 微调回流 attempt1 | 2026-10-22 | 2026-10-22 |
| `declaration-integrity` | 5 | 已归档（archived） | `4c99ca288bff`（G5） | —（全程无 return） | 2026-09-23T10:10+08:00 | 2026-09-23T10:20+08:00 |
| `criterion-authorship` | 5 | 已归档（archived） | `d41cd359827e`（G5） | —（全程无 return；两次 drift 级联重过 G0/G2） | 2026-09-23T10:22+08:00 | 2026-09-23T10:34+08:00 |
| `scope-closure` | 5 | 已归档（archived） | `75b1a1263a95`（G5） | —（全程无 return；G0/G2 各重过一次） | 2026-09-23T10:53+08:00 | 2026-09-23T10:58+08:00 |
| `criterion-reachability` | 5 | 已归档（archived） | `e542285a0ce8`（G5） | —（全程无 return；未发生门禁重过） | 2026-09-23T11:05+08:00 | 2026-09-23T14:25+0800 |
| -      | -     | -      | -           | -       | -       | -         |

- **新增列说明（与 workpad 的门禁记录列同构）**：
  - `门禁基准哈希` —— 该 change 最近一次 `gate fatal` 门禁的 `baseline-hash`（12 位小写十六进制；无记录记 `—`）；
  - `退回模式` —— 该 change 最近一次 `return` 的返工模式（`微调回流` / `推倒重来`；无则记 `—`）。
  - 两列与 workpad 门禁记录表的同名列**同构**，使"跨 change 一眼看出谁卡在哪"无需打开每份 workpad。
- **Phase legend:** 0=Alignment / 1=Design / 2=QC / 3=Implementation / 4=Review / 5=Archive

## Archived Changes

| Change | Phase | Status | 门禁基准哈希 | 退回模式 | Archived | Specs Synced |
|--------|-------|--------|-------------|---------|----------|--------------|
| `symphony-design-adoption` | 5 | `archived` | `434ba0cb1b72` | `微调回流`（G2 attempt 2 / G4 attempt 1） | 2026-09-15T00:24+08:00 | 已同步（5 个 capability → `openspec/specs/`） |
| `grilling-quality-hardening` | —（**轻量路径**） | `archived` | `—` | `—` | 2026-09-15T10:20+08:00 | 不适用（无规约集产物） |
| `reproducible-verification` | —（**轻量路径**） | `archived` | `—` | `—` | 2026-09-19T01:10+08:00 | 不适用（无规约集产物） |
| `bidirectional-criterion-samples` | —（**轻量路径**） | `archived` | `—` | `—` | 2026-09-19T02:20+08:00 | **已同步**（更新 1：`gate-quality` 新增 R7） |
| `review-scope-and-debt-markers` | —（**轻量路径**） | `archived` | `—` | `—` | 2026-09-19T03:10+08:00 | 不适用（未改规约集） |
| `requirement-ambiguity-mapping` | 5 | `archived` | G3=`7183737b388d` / G5=`unrecomputable` | —（全程无 return） | 2026-11-22T22:34+0800 | 已同步（#19 `requirement-ambiguity-mapping`；收口见下行） |
| `requirement-ambiguity-mapping-sync-fix` | 5 | `archived` | G3=`09caeef26670` / G4=`212c15808cd1` / G5=`unrecomputable` | —（全程无 return） | 2026-11-22T22:54+0800 | 已同步（共享规约 status/VM/DoD + INDEX；**未**改写原归档） |
| `implementation-handoff-actions` | 5 | `archived` | G3=`60b42bab6e9c` / G4=`4c1af2aeb8bf`（以 redo 为准；原归档台账不可信） | —（全程无 return） | 2026-11-22T23:40+0800 | 已同步（#20 `implementation-handoff-actions`） |
| `implementation-handoff-actions-redo` | 5 | `archived` | G3=`60b42bab6e9c` / G4=`4c1af2aeb8bf` / G5=`unrecomputable` | —（全程无 return） | 2026-11-22T23:59+0800 | 已同步（D 收口；原 D 遗留见 INDEX） |
| `evidence-based-selection-order` | 5 | `archived` | G3=`aeded8cab6f4` / G4=`6b71b4d03aa5`（以 redo 为准；原归档台账不可信） | —（全程无 return） | 2026-11-23T08:40+0800 | 已同步（#21；收口见 redo；L-B-* 见 INDEX） |
| `evidence-based-selection-order-redo` | 5 | `archived` | G3=`e12f1c329837` / G4=`62962f2f2a34` / G5=`unrecomputable` | —（全程无 return） | 2026-11-23T08:55+0800 | 已同步（B 收口；原 B 遗留见 INDEX L-B-*） |
| `topology-fault-derivation` | 5 | `archived` | G2=`6d98b4caa711` / G3=`94c14204d300` / G4=`27a9381f536f` / G5=`unrecomputable` | `微调回流`（G2 attempt 1 return → attempt 2 pass；G4 attempt 1 return-to-phase-3 → attempt 2 pass） | 2026-11-23T23:38+0800 | 已同步（#22 `fault-derivation`；运行时 revision=`e5bb02328ae8`；语义层遗留见 INDEX L-C-*） |
| `order-export-dogfood` | 5 | `archived` | G2=`5350a1c35aab` / G3=`4f2b6913e92e` / G4=`715ee51e06e2` / G5=`unrecomputable` | `微调回流`（G2 return → attempt 3 pass；G4 return-to-phase-3 → attempt 4 pass/degraded） | 2026-11-24T08:41+0800 | 已同步（#23 `order-export`；19 测试 + 定向变异；L-E-* 见 INDEX） |
| `verify-summary-not-evaluated` | 5 | `archived` | G2=`399f2cf5278f` / G3=`f581ad2903c6` / G4=`d26a672c03b1` / G5=`unrecomputable` | `微调回流`（G2 attempt 1→4 pass；G4 attempt 1→4 pass） | 2026-11-24T12:45+0800 | 已同步（#17 更新 + #24 新增 `verify-json-summary`；分组三态 + 退出码 0/1/2；L-VS-* 见 INDEX「已知遗留（verify-summary-not-evaluated）」） |
| `tool-evidence-hygiene` | 5 | `archived` | G0=`8aef08758043` / G2=`c89e0a767744` / G3=`71ff20ecf600` / G4=`af9ae74bdb85` / G5=`4444ad3e74a1` | —（全程无 return） | 2026-11-26T10:40+0800 | 不适用（未改共享规约集；仅规则文档 + core 规则包 + 派生副本） |

- **2026-11-22～2026-11-24 补登（仓库级 grooming）**：上六行（A / A-sync-fix / D / D-redo / B / B-redo）此前漏登或晚登；Active 表期间亦未登记（同 symphony 观察项）。历史遗留 L-A-QC / L-A-EV、L-D-EV / L-D-WP / L-D-SHAPE / L-D-SHA / L-D-NEST、L-B-EV / L-B-ISO、L-C-PROP / L-C-TARGET / L-C-S3 / L-C-N1 / L-C-N2 / L-C-A2 / L-C-A3、以及 L-E-ISO / L-E-COV / L-E-VM / L-E-R6 / L-E-PROP 登记在 [`openspec/specs/INDEX.md`](../openspec/specs/INDEX.md)「已知遗留」——归档只读，禁止就地改。
- **本行取值来源**（与 workpad 同构，本表仅为派生视图）：
  - `Phase` = 5（归档 & 同步）；`Status` = `archived`（`change_lifecycle` 末态，对应归档目录内 `.openspec.yaml` 的 `status: archived`）；
  - `门禁基准哈希` = 该 change **最近一次 `gate fatal` 门禁** 的 `baseline-hash` = **G4** `e6ee8957c42a`（25 文件：实现产物集 20 + 规约集 5；`pass` / `微调回流` / `attempt` 1）。**注**：本阶段门禁 **G5** 的基准哈希由**主 Agent**（门禁记录行的唯一写者）在归档与同步完成后写入 change 的 workpad，**不在本行**；
  - `退回模式` = `微调回流`，含两次退回：**G2** attempt 2（`ffebb932594a`，2 项 fatal 修复后复跑 `pass`）与 **G4** attempt 1（`e6ee8957c42a`，2 项 🔴 闭环后聚合复核 `pass`）；
  - `Archived` = 归档动作落盘时刻（`openspec/changes/symphony-design-adoption/` → `openspec/changes/archive/symphony-design-adoption/`，16 文件整体移动）；
  - `Specs Synced` = 共享规约目录 `openspec/specs/` 由本次同步**首次创建**，5 个 capability 按「新增能力 → 追加」写入，冲突 = 无。
- **新增列说明（与上表同构，供跨 change 一眼看出"谁卡在哪 / 用什么模式返工"）**：`Phase` / `Status` / `门禁基准哈希` / `退回模式` 四列与 **Active Changes** 表同名列同构；本行**不再**另设 `Started` / `Completed`（该 change 的起止时刻以其 workpad 的进度表为准，本表只登记**归档时点**）。
- **登记方式说明**：本 change 此前**未在 Active Changes 表登记过**（该表开列即为占位行 `-`），故本次为**首次登记**（直接落入 Archived），不存在"从 Active 移出"的动作；该缺口（Active 表在本 change 期间始终为占位状态）已作为观察项在 Phase 5 归档报告中上报。

- 2026-10-22 archived `sdd-spec-acceleration` (Spec 加速 + e2e 宽度)
