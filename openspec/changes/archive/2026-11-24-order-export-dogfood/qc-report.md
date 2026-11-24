# QC Report: order-export-dogfood

**Change**: `order-export-dogfood`
**结论**：`pass`
**返工模式**：`—`
**attempt**：`2`
**审查者角色**: `project-manager-senior`（只审不修）
**isolation**: `new-context`
**被审产物集**: `specs/order-export/spec.md` + `execution-contract.md` + `design.md` + `acceptance-samples.md` + `equivalence-inventory.md` + `acceptance-attack-list.md` + `human-brief.md` + `constituent-depth.md` + `selection-matrix.md` + `architecture.md` + `test-strategy.md` + `requirement-trace.md` + `architecture-fitness.md` + `clarify.md` + `requirements-decomposition.md` + `coverage-matrix.md`（对照 `proposal.md` / `adr/0001-order-export.md` / `docs/examples/order-export/` / `workpad.md`）

> **硬隔离**：本轮为 attempt 2 回归复核，仍在独立 context 中产出，未携带实现者中间推理；实现细节仅作「被审产物 ↔ 证据」对照读取。
> **填空纪律（N7）**：下方「语义对抗」三节均给出 finding，无 N/A 空节。

## 结论

**结论**：`pass`
**返工模式**：`—`
**依据**（**本结论只对本报告「被审产物集 + 复核命令」覆盖范围内成立**）：
- 首轮 6 项非阻断项 + Phase 4 首轮 4 项阻断项**逐条复核已闭合或降级为文档/证据卫生残留**（见「复核记录」逐条表）。
- fatal 机械核对 10 项全过；`python3 scripts/verify.py all --change order-export-dogfood` = **PASS=39 / FAIL=0**。
- 规约 R1–R8 与 8 条 REQ 一一对应；VM 6 列、8 个验证项；R↔V 双向差集为空。
- 双向样本 8 组 VM 全 G-/B- 成对；边界类 10 类 7 适用 + 3 N/A（量级阶梯 N/A 附触发条件）。
- 参考实现 **19 个 unittest 全绿**；定向变异精确变红（`test_stale_status_does_not_overwrite_new`）。
- 四判据真实运行在本 change 上（`evidence/gates/*.txt` 四条命令输出 PASS）。
- 无真实 DB/HTTP/UI/Excel/定时/跨租户接入（实现仅 `hashlib`/`threading`/`time` 标准库）。

## Mechanical checks（fatal 七项 + 既有）

| 检查 | 结论 | 证据 |
|------|------|------|
| Validation Matrix | pass | 6 列 8 行 OE-R1-1…OE-R8-1；`verify.py specs` PASS |
| Definition of Done | pass | 6 条全 `[x]` 且可判；第 6 条已改为「共享规约同步已纳入 Phase 5（归档时执行）」 |
| R↔V 覆盖 | pass | R1→OE-R1-1 … R8→OE-R8-1，R5 兼列 OE-R5-1+OE-R6-1；8/8 无差集 |
| 规约无路径/代码片段 | pass | `spec.md` 无路径、无代码块；`verify.py specs` PASS |
| 双向样本 G/B | pass | `acceptance-samples.md` + `test-strategy.md` §4‴ 8 组全成对 |
| 边界类 R↔E | pass | `equivalence-inventory.md` 十类齐：#1–7 适用、#8–10 N/A 附理由 |
| 可证伪证据 | pass | `evidence/mutation/mutation-out.txt`：变异后 `FAIL (failures=1)`、`MUTATION CAUGHT`（退出码 1） |
| AS 同轮非空 | pass | 9 个 AS-id；`execution-contract.md` T01–T04 均挂 AS refs |
| design §0 无 stale 入 G2 | pass | `design.md` §0 S1–S5 同轮；候选 A/B/C 与 proposal/ADR 一致 |
| 术语入表 | advisory（记录） | 「导出 / PII 列 / 筛选口径」与 CONTEXT 及样例一致；无新增机制术语 |

**逐命令实跑摘要（本轮）**：

```text
python3 scripts/verify.py all --change order-export-dogfood   → PASS=39 FAIL=0 SKIP=0
python3 scripts/verify.py specs|reports|workpad|completion|test-evidence|coverage|fault-derivation --change … → 各 PASS=1 FAIL=0
reports: 核对 2 份报告（qc-report.md + review-report.md）
workpad: 核对 5 行门禁记录（G2 attempt2=d1d617324a56 / G3 attempt2=c7669550703c，均 pass·verified=true；G0+旧轮 G2/G3 为历史行）
completion: PASS（in-progress 必需集齐全）
coverage: 15 行；高风险派生 8 REQ
fault-derivation: 触发 2/7 PASS
```

**Verifier 自证（`selftest`）事实登记（**非 E 被审产物集，见 Blocking 段末「Repo 工具发现」**）**：

```text
python3 scripts/verify.py selftest → 退出码 1
✅ 好样本全过 / 多数坏样本被抓（约 93 项）
❌ selftest 漏检：高风险需求无负样本 → coverage FAIL（coverage 未失败）
❌ selftest 漏检：G3 下 P0 全 planned → test-evidence strict FAIL（test-evidence 未失败）
❌ selftest 漏检：passing 占位证据 → coverage FAIL（coverage 未失败）
```

> `selftest` 不在 `ALL_CHECKS`（`run_all` 只跑 `ALL_CHECKS`；`selftest` 是独立子命令），故不进 `all` 的 39 项。三条漏检均为 verifier 对**合成 `cc-sample` 夹具**的**阴性检出盲区**，与 `order-export-dogfood` 的规约/样本/测试无关（E 的 coverage/test-evidence 为真实执行证据，非占位、非全 planned、负样本齐备）。

## 语义对抗（默认 advisory；导致不可测或范围漂移 → Blocking）

### 1. 一致性

> API/契约字段 vs 数据模型 vs 错误路径；术语 vs CONTEXT；与 ADR 冲突。

- **finding 1.1（已闭合 · PII 口径消歧）**：`architecture.md` §4 已改为「无 PII 权限 | Policy 部分允许 | **默认列集继续（200）；显式请求 PII 列则 403** | 200 列头无 phone/address；或 403」，与 `spec.md` R4「显式请求 → 403」、`B-OE-PII` 403、实现 `project_fields` 403、`architecture-fitness.md` QAS-PII 一致；默认导出 200 无 PII 列路径由 `T-FIELD-01`/`test_csv_bom_and_fixed_columns` 覆盖。首轮 1.1 关闭。
- **finding 1.2（大体闭合 · 计数统一 19，残留 2 处陈留）**：`spec.md` AC1/DoD、`coverage-matrix.md`、`evidence/test-results.md`、`README.md`、`docs/examples/order-export/README.md`、`execution-contract.md`、`tasks.md`、`constituent-depth.md` L6、`requirements-decomposition.md` §9、`acceptance-samples.md`、`acceptance-attack-list.md`、`evidence/quality-metrics.md` 均已为 **19**。**残留**：`workpad.md` Refactor 收口 T02 仍写「17 测试」（与同台账进度行「19 个 unittest」自相矛盾）；`evidence/verify-all.txt`（23:53 快照）第 92 行引 `quality-metrics` 为「15 个 unittest」（早于 23:58 的 19 修复，属过期快照）。二者为文档/证据卫生残留（见 Non-blocking-1/2），不影响验收判定。
- **finding 1.3（复核通过 · R1 场景与测试同义）**：`spec.md` R1 场景已改为「数据含 tenant B，而 filter tenant=A ⇒ 结果 0 行」，与 `test_filter_and_tenant_isolation`（混合 T-A/T-B 数据，filter=T-A）同义；R1 并明确「认证/鉴权边界不在参考实现范围」，消除「实现是否做鉴权」的歧义。首轮隐含的 R1 语义风险关闭。
- **finding 1.4（仍存在 · 非必改）**：VM `OE-R6-1` 仍名「超时与状态单调」，同时被 R5（超时）与 R6（状态单调）引用；机械 R↔V 闭合无碍，可读性欠佳。首轮列为「非必改」，维持 advisory。

### 2. 遗漏

> 并发与幂等、清洁上下文、耦合链路、量级阶梯、失败回滚、生命周期恢复、权限/脱敏；对照适用边界类。

- **finding 2.1（已闭合 · R8 审计端到端）**：`export_csv` 新增 `audit_sink`/`actor`；成功路径写 `audit_entry(..., "success")`，异常路径写 `audit_entry(..., f"aborted:{reason}")`。新增 `test_export_writes_success_audit` / `test_export_writes_rejection_audit`（403）/ `test_export_writes_400_audit` 三类，`coverage-matrix.md` 增列 `T-AUDIT-03`（成功写审计）/`T-AUDIT-04`（拒绝写 aborted 审计）。首轮 2.1「R8 主句未端到端验证」关闭。（残留：VM `OE-R8-1` 通过判据仍只写「审计无 PII 正文」，未同步纳入「成功/拒绝均写审计」——但该行为已由 T-AUDIT-03/04 覆盖，见 Non-blocking-3。）
- **finding 2.2（已闭合 · 并发与超时中途检查）**：`TenantSemaphore` 全方法加 `threading.Lock`；`export_csv` 在每 1000 行 `idx % 1000 == 0` 中途检查 deadline 并可在流中提前 408，末尾再兜底检查。并发互斥与「超时即拒」在样例层成立。
- **finding 2.3（维持合法 N/A · 断开 aborted）**：`clarify.md` §2′ #3 / `architecture.md` §4 声明「中游断开 ⇒ 审计 aborted」，纯函数样例不可观察该 HTTP 层事件；`architecture.md` §4 仍保留该行作为目标态说明。属合法范围外（非生产代码已声明边界），不阻断。
- **finding 2.4（新增覆盖已存在，coverage 未逐行列尽 · 非阻断）**：`test_formula_injection_plus_minus_at`（T-ENC-03，穷举 `+ - @`）与 400 审计测试（`test_export_writes_400_audit`）已在测试与 `evidence/test-results.md` 中，但 `coverage-matrix.md` 仅列 `T-ENC-02`（`=` 前缀）与 `T-AUDIT-03/04`，未把这些分支单列为覆盖行。建议补列（Non-blocking-4），不影响通过性。

### 3. 过度设计

> MVP / Explicit Non-Goals 外的抽象；无 QAS 驱动的额外层。

- **finding 3.1（维持 · 继承样例的目标态设计，非本 change 新增范围）**：`architecture.md` §1/§7/§8 描述 BFF / 只读副本 / Audit DB / SLI/SLO / runbook / API 生命周期，系 `docs/examples/order-export/architecture.md` 逐字继承的**目标态**；参考实现为纯函数且 proposal §6 明确「不接真实订单库或 HTTP」。`design.md`「W0 N/A / 结构影响面 N/A」与 `execution-contract.md`「无跨 seam」已把交付面正确限定在纯函数模块。故不判 scope creep；建议 `architecture.md` 文首标注「目标态设计，交付面见 examples/order_export」以进一步降低误读。
- **finding 3.2（维持 · spike 模拟值已声明）**：`selection-matrix.md` §6 的 `18.4s` 与 `architecture.md` §10 的 `real 0m18.4s` 均标注「样例记录（模拟）」，`assumptions.md` A1 保持 open；未被当作可复跑证据采信，处置正确。

### 对抗 → AS 落点（N10 / T6）

| 对抗项 | 影响 | 建议 | 落到 AS-id 或「新建 AS」 |
|--------|------|------|-------------------------|
| 1.1 PII 口径 | 已消歧（默认 200 / 显式 403） | 维持；可选新增默认导出正样本 | 现 `AS-PII-01` / `B-OE-PII` 已足；可选 `G-OE-PII-DEFAULT` |
| 2.1 R8 审计端到端 | 已由成功/403/400 三测覆盖 | 把 VM `OE-R8-1` 通过判据补「成功/拒绝均写审计」 | 现 `T-AUDIT-03` / `T-AUDIT-04`；VM 判据补写 |
| 2.4 覆盖行未列尽 | coverage 未列 T-ENC-03 / 400 审计 | 补 `coverage-matrix` 行 | 现 `T-ENC-03` / `T-AUDIT-400`（补列即可） |
| 1.4 OE-R6-1 混装 | 可读性 | 可拆 `OE-R5-2`（超时）/`OE-R6-1`（状态） | 非必改 |

## Structured issues（可选 JSON 围栏，N9）

```json
[
  {"issue": "workpad.md Refactor 收口 T02 仍写『17 测试』，与同台账进度行『19 个 unittest』及实际 19 自相矛盾", "impact": "单一状态载体内部出现两个数字（文档卫生，不影响门禁结论）", "suggestion": "改为『19 测试 + 变异』", "as_ref": "N/A（台账条目，非门禁记录行）"},
  {"issue": "evidence/verify-all.txt（23:53 快照）第 92 行引用 quality-metrics 为『15 个 unittest』，早于 23:58 的 19 修复", "impact": "G3 evidence 集内存在过期快照（内容与当前 19 不一致）", "suggestion": "以最终内容重生成 evidence/verify-all.txt 与 tests-out.txt，使证据快照与 19 对齐", "as_ref": "N/A（证据快照卫生）"},
  {"issue": "docs/examples/order-export/README.md 文本『真实执行证据见归档 change』/『归档后活动扫描为 0』，暗示已归档；实际 change 仍 in-progress（链接已指向活动路径）", "impact": "措辞可能误导为已归档", "suggestion": "改为『见活动 change（归档后再更新为归档路径）』", "as_ref": "N/A（文档措辞）"},
  {"issue": "coverage-matrix.md 未单列 T-ENC-03（+-@ 三分支）与 400 审计测试行；VM OE-R8-1 通过判据仍只写『审计无 PII 正文』", "impact": "覆盖与判据表述略滞后于新增测试", "suggestion": "补 coverage 行，并把 OE-R8-1 判据补『成功/拒绝均写审计』", "as_ref": "T-ENC-03 / T-AUDIT-400 / OE-R8-1"},
  {"issue": "verify.py selftest 3 条漏检（coverage 阴性检出、test-evidence strict P0-planned、passing 占位证据）", "impact": "量具对合成 cc-sample 夹具的阴性判据存在盲区；不属 E 被审产物集", "suggestion": "单独立 change 补强 verifier 阴性判据（coverage/test-evidence strict），并复绿 selftest", "as_ref": "N/A（仓库工具，out-of-scope）"}
]
```

## Blocking (fatal)

**E 被审产物集内：无。**

- 十项 G2 fatal 机械核对全部 pass；无「报告不成立」情形（头部字段齐 / 结论域内 / 被审产物集非空）。
- 未发现使验收**不可判定**或**范围漂移**的 E 产物问题：R1–R8 均有可执行判据并通过；8 组 G/B 样本成对；四判据真实 PASS；变异精确变红；审计端到端已接线并测试。

**Repo 工具发现（out-of-scope，明确不阻断 E 的 G2）**：`python3 scripts/verify.py selftest` 退出码 1，存在 3 条「漏检」——

1. `高风险需求无负样本 → coverage` 未被抓；
2. `G3 下 P0 全 planned → test-evidence strict` 未被抓；
3. `passing 占位证据 → coverage` 未被抓。

三者均针对**合成 `cc-sample` 夹具**，验证的是 verifier 对**坏样本**的阴性检出能力，**与 `order-export-dogfood` 的规约/设计/样本/测试无关**（E 的覆盖矩阵为真实命令+输出、19 测试真实执行、负样本齐备）。`selftest` 不在 `ALL_CHECKS`，不属 `all` 的 39 项。据此**不将其计为 E 的阻断项**；但**本报告的 `pass` 不宣称 verifier 已获完整自证**，该盲区建议以独立 change 修复并复绿 `selftest`（见 Non-blocking-5）。若流程拥有者要求「selftest 必须全绿方可放行 G2」，则该要求应作为规则层变更显式定义，而非由本报告自行加码。

## Non-blocking (advisory)

> **2026-11-24 收口注**：下列 NB-1/NB-2 已过期——workpad T02 已改为 19；`evidence/verify-all.txt` 已由活动态 5 行门禁重跑重生成，不再是 15 的旧快照。保留原文仅作审计追溯。

1. **workpad T02 计数**：把 `workpad.md` Refactor 收口 `T02 | done | 度量：17 测试 + 变异` 改为「19 测试 + 变异」，与同台账进度行及实际一致。
2. **过期证据快照**：以最终内容重生成 `evidence/verify-all.txt`、`evidence/tests-out.txt`，使第 92 行（现为「15 个 unittest」）与当前 19 对齐；避免 G3 evidence 集内出现与现状不符的快照。
3. **VM 判据补写**：`spec.md` VM `OE-R8-1` 通过判据由「审计无 PII 正文」补为「审计无 PII 正文 + 成功/拒绝均写审计（status=success / aborted:<reason>）」，与新增 T-AUDIT-03/04 对齐。
4. **覆盖行补列**：`coverage-matrix.md` 增列 `T-ENC-03`（`+ - @` 三分支）与 400 审计测试行，使覆盖矩阵与 19 个测试逐条对应（当前矩阵 15 行，测试 19 个）。
5. **repo 工具（out-of-scope）**：`selftest` 3 条漏检（见上）；建议单独立 change 补强 verifier 阴性判据并复绿，不并入本 change。
6. **文档措辞**：`docs/examples/order-export/README.md` 的「见归档 change / 归档后活动扫描为 0」建议改为「见活动 change（归档后再更新）」；`architecture.md` 文首加「目标态设计」标注。
7. **非必改**：VM `OE-R6-1` 可拆分（超时 / 状态单调）以提升可读性。

## limitations

- **本结论只对本报告「被审产物集 + 复核命令」覆盖范围内成立**；不覆盖实现正确性的全量证明、安全专项/渗透测试、性能实测（`18.4s` 为样例模拟值）。
- `selftest` 未全绿（3 条漏检）：本报告据此**不宣称量具已完整自证**；E 的 pass 建立在**独立复跑的真实证据**（19 测试 OK、变异抓住、artifact 人工核对、`all` PASS=39/FAIL=0）之上，而不仅依赖 verifier 的结论。
- 参考实现为**纯标准库示例**，非生产代码；「非生产代码」本身按任务要求不判阻断，相关边界（无 DB/HTTP/UI/Excel/定时/跨租户）经实现源码核对一致。
- 未解决未知：`assumptions.md` A1（100k ≤30s 索引覆盖）、A2（单租户并发 ≤5）仍 open；`selection-matrix.md` §6 明示 A1 保持 open 直至正式压测进仓库。
- `evidence/verify-all.txt` 与本报告「复核记录」的计数以当前实际复跑（19）为准；该快照文件本身待按 Non-blocking-2 重生成。

## 复核记录（回归验证 · attempt 2）

**首轮项逐条关闭状态**：

| 首轮项 | 类型 | 本轮结论 | 证据 |
|--------|------|----------|------|
| 1.1 / NB-1 PII 403 vs 整列省略 | 一致性 | **已闭合** | `architecture.md` §4 改为「默认列集 200 / 显式请求 PII 403」；`spec.md` R1 明示鉴权不在实现范围 |
| 1.2 / NB-2 计数 12→15→19 | 一致性 | **已闭合（残留 2 处）** | 12/15→19 已同步至 spec/DoD/coverage/test-results/README/契约/tasks/constituent-depth/decomposition 等；残留 `workpad` T02「17」与 `verify-all.txt` 快照「15」 |
| 2.1 / NB-3 R8 审计端到端 | 遗漏 | **已闭合** | `export_csv` 增 `audit_sink/actor`，成功写 `success`、异常写 `aborted:<reason>`；新增成功/403/400 三测；coverage 增 T-AUDIT-03/04 |
| NB-4 README 幽灵归档链接 | 交付核对 | **已闭合** | 根 `README.md` 与样例 README 链接均指向活动路径 `openspec/changes/order-export-dogfood/`；仅余「归档」措辞（NB-6） |
| NB-5 OE-R6-1 混装 | 可读性 | **维持（非必改）** | 未拆分，机械闭合无碍 |
| NB-6 human-brief 任务概览 | 一致性 | **已闭合** | human-brief 依赖图已对齐 T01→T02→T03→T04 |
| NB-7 DoD Phase 5 时点 | 时点声明 | **已闭合** | 改为「共享规约同步已纳入 Phase 5（归档时执行）」 |
| Phase4 · R3 `+ - @` | 覆盖 | **已闭合** | `test_formula_injection_plus_minus_at`（T-ENC-03）在 test-results |
| Phase4 · R1 场景 | 一致性 | **已闭合** | spec R1 场景改「数据含 tenant B、filter tenant=A ⇒ 0 行」，与测试同义 |
| Phase4 · TenantSemaphore 锁 | 并发 | **已闭合** | 全方法 `threading.Lock` |
| Phase4 · deadline 中途检查 | 时点 | **已闭合** | `idx % 1000 == 0` 中途 408 + 末尾兜底 |

**本轮命令与结果**：

- `PYTHONPATH=examples/order_export python3 -m unittest discover -s examples/order_export/tests -v` → **Ran 19 tests … OK**（19 pass）。
- `python3 scripts/dogfood-order-export-mutation.py` → `test_stale_status_does_not_overwrite_new` **FAIL**（`'pending' != 'paid'`），`MUTATION CAUGHT`（退出码 1）。
- `python3 scripts/verify.py all --change order-export-dogfood` → **PASS=39 / FAIL=0 / SKIP=0**。
- `python3 scripts/verify.py {specs,reports,workpad,completion,test-evidence,coverage,fault-derivation} --change order-export-dogfood` → 各 **PASS=1 / FAIL=0**（reports 命中 2 份；workpad 5 行含 G2/G3 attempt2）。
- `python3 scripts/verify.py selftest` → **退出码 1**，3 条漏检（见 Blocking 段末；out-of-scope）。
- workpad 门禁：G2 attempt2=`d1d617324a56`、G3 attempt2=`c7669550703c`，均 `pass`·`verified=true`（本轮抽查一致）。

**回归判定**：首轮非阻断项与 Phase 4 阻断项**实质闭合**；四判据、双向样本、R↔V、边界 10 类、可证伪证据随实现/文档更新保持为绿；无既有用例被新改动变红。残留均为文档/证据卫生（workpad 计数、过期快照、覆盖行/VM 判据措辞），不改变 G2 结论。

## Routing

- `pass` → 主 Agent 写 G2 baseline-hash + `verified=true`（裁判不写台账；attempt=2）。
- 归档前建议处理 Non-blocking 1 / 2 / 3 / 4（workpad 计数、证据快照重生成、VM 判据补写、覆盖行补列）与 6（措辞），属「单一权威落点 / 证据一致」卫生项，不改变 G2 结论。
- Non-blocking 5（`selftest` 3 漏检）为仓库工具问题，建议单独立 change 修复并复绿，**不并入本 change**。
