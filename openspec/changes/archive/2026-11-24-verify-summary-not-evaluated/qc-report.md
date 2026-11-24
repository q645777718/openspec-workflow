# QC Report: verify-summary-not-evaluated

**Change**: `verify-summary-not-evaluated`
**结论**：`pass`
**返工模式**：`—`
**attempt**：`4`
**审查者角色**: `project-manager-senior`（只审不修）
**isolation**: `new-context`（独立 subagent；attempt 1 在独立 context 返回后，主 Agent 仅按报告修文件）
**被审产物集**: `specs/verify-honesty/spec.md` + `specs/verify-json-summary/spec.md` + `execution-contract.md` + `design.md` + `acceptance-samples.md` + `equivalence-inventory.md` + `acceptance-attack-list.md` + `human-brief.md` + `constituent-depth.md` + `selection-matrix.md` + `architecture.md` + `test-strategy.md` + `requirement-trace.md` + `architecture-fitness.md` + `clarify.md` + `requirements-decomposition.md` + `coverage-matrix.md`（对照 `proposal.md` / `adr/0001-group-tri-state.md` / `workpad.md`）

> **填空纪律**：下方「语义对抗」三节均给出 finding，无 N/A 空节。

## 结论

**结论**：`pass`
**返工模式**：`—`
**依据**（**本结论只对本报告「被审产物集 + 复核命令」覆盖范围内成立**）：
- 首轮 QC 的 5 项阻断已逐条关闭（见「复核记录」）。
- fatal 机械核对 11 项全过。
- 规约 R1–R8 / R1–R2 与验证项一一对应；VM 6 列、R↔V 双向差集为空。
- 双向样本 12 组 VM 全 G-/B- 成对，样本 ID 与 VM ID 一致。
- 故障推导 §4′ 七信号齐（S3 触发），§4″ 有 1 行「抓住」。
- 提案 Non-Goals 已写明唯一例外（空闲态业务检查收敛为 SKIP）。

## Mechanical checks（fatal + 既有）

| 检查 | 结论 | 证据 |
|------|------|------|
| Validation Matrix 格式 | pass | 两份规约各 6 列；`verify.py specs` PASS |
| Definition of Done 格式 | pass | 含「运行时副本已同步，且其派生标记的 revision 已更新」；`verify.py specs` PASS |
| R↔V 覆盖差集 | pass | VH-R1-1…VH-R8-1 / VJ-R1-1…VJ-R2-2；双向差集为空 |
| 规约无路径/代码片段 | pass | 两份 spec 无文件路径、无代码块 |
| 双向样本齐备 | pass | `acceptance-samples.md` + `test-strategy.md` §4‴ 12 组 |
| 边界类覆盖 | pass | `equivalence-inventory.md` 十类齐（7 适用 + 3 N/A 附理由） |
| 可证伪证据 | pass | `evidence/gates/mutation.txt`：MUTATION CAUGHT |
| AS 同轮非空 | pass | 8 个 AS-id；契约 T01–T04 均挂 AS refs |
| design §0 无 stale 入 G2 | pass | §0 S1–S5 同轮；候选 A/B/C 与 proposal 一致 |
| 构成深度 | pass | 合法整表 N/A（理由 + 触发条件） |
| 术语入表（advisory） | 记录 | 分组三态 / NOT EVALUATED 已入词汇表且含 `_Avoid_` |

**逐命令实跑摘要（本轮）**：

```text
python3 scripts/verify.py specs|reports|selection|clarify|assumptions|trace → 均 PASS
python3 scripts/verify.py coverage|ambiguity-scan|implement-trace|selection-order|fault-derivation → 均 PASS
python3 scripts/verify.py commands → 42/42
python3 scripts/verify.py revision / copies → 均 PASS，rc=0（单检查只聚合其所在段）
```

## 语义对抗（默认 advisory；导致不可测或范围漂移 → Blocking）

### 1. 一致性

> 规约 vs 实现 vs 提案 vs 契约；术语 vs 词汇表。

- **finding 1.1（已闭合）**：首轮称 Non-Goals 与「空闲态 PASS→SKIP」冲突。现 proposal §6 与 REQ-GUARD 均写入唯一例外，与 spec R8 一致。
- **finding 1.2（已闭合）**：首轮样本 ID 用未定义的 `VS-*`。现统一为 `VH-*` / `VJ-*`，并与 spec 验证项一一对应。
- **finding 1.3（记录）**：`Verify-json-summary` 既有规约的退出码句与本 change 冲突；本 change 的 delta 已改写为 0/1/2，Phase 5 同步共享规约后以新句为准。

### 2. 遗漏

> 空组、全 SKIP、FAIL 优先、JSON 分叉、空闲态接线漂移。

- **finding 2.1（已闭合）**：首轮证据指针悬空。现 `evidence/gates/*` 与 `evidence/verify-all.txt` 均按引用落盘（Phase 3 收口）。
- **finding 2.2（记录）**：空闲态 7 个业务检查收敛为 SKIP 后，接线漂移只能在下一次活动 change 暴露；已登记为 workpad 已知风险。
- **finding 2.3（记录）**：单检查子命令只聚合其所在段；检查 PASS ⇒ rc 0，检查跳过 ⇒ rc 2（已写入 WORKFLOW）。

### 3. 范围

> 是否偷做 CI / 新子命令 / 新状态 / G0–G5 改动。

- **finding 3.1（通过）**：未新增子命令（42/42）；未引入 WARN；未改 G0–G5 分级；未改 CI 工作流文件（X9 显式范围外）。
- **finding 3.2（记录）**：`standards` 检查在空闲态收敛为 SKIP，是「业务组无对象」的直接结果，不是删除该检查。

## 复核记录

- **attempt 1（return / 微调回流）**：5 项阻断 —— 样本 ID 与覆盖、证据指针悬空、台账失效、证据声明超前、Non-Goals 缺例外。
- **attempt 2（pass）**：5 项逐条关闭；另修 2 项非阻断（单检查退出码说明、human-brief 措辞）。
- **attempt 3（pass）**：Phase 4 复核指出「混合检查不应移出业务段」后，改为活动态归业务段 / 空闲态以 `-wiring` 归 OpenSpec 段；design/契约/spec R8 同步措辞，G2 复算后重判 pass。
- **attempt 4（pass）**：单检查子命令改为只聚合实际产生检查行的那一段（其 PASS ⇒ 0）；spec R1/VM 同步，G2 再次复算后重判 pass。
