# QC Report: acceptance-gap-closure

**Change**: `acceptance-gap-closure`
**结论**: `pass`
**返工模式**：`—`
**attempt**: `6`
**审查者角色**: `project-manager-senior`（只审不修）
**isolation**: `new-context`（六轮均为独立 subagent 新上下文；同模型，未换模型）
**被审产物集**: `specs/**` + `execution-contract.md` + `design.md` + `acceptance-samples.md` + `equivalence-inventory.md` + `acceptance-attack-list.md` + `human-brief.md` + `constituent-depth.md` + `selection-matrix.md` + `architecture.md` + `test-strategy.md` + `requirement-trace.md` + `architecture-fitness.md`

## 结论

**结论**：`pass`
**返工模式**：`—`
**依据**：六轮 QC 共提出 20 项阻塞（含 3 项证据诚实性缺陷），最后一轮（round 6）确认 P95 机器证据与全部引用一致、无查询控制器残留、`specs` / `coverage --strict` / `test-evidence --strict` / `selftest` 均 PASS。机械核对 18 项全过；无未关闭 blocking。

## Mechanical checks（fatal 七项 + 既有）

| 检查 | 结论 |
|------|------|
| Validation Matrix | pass（4 份 spec，`verify.py specs` PASS） |
| Definition of Done | pass |
| R↔V 覆盖 | pass |
| 规约无路径/代码片段 | pass（round 1 指出 2 处路径，已移除） |
| 双向样本 G/B | pass（12 行；OE-R9-1 的 B- 改为 P95 阈值收紧；IBE-R1-1 有可复跑注入证据） |
| 边界类 R↔E | pass |
| 可证伪证据 | pass（4 条 Java 变异 + 1 条 Python 变异 + selftest 声明矛盾负样本） |
| AS 同轮非空 | pass |
| design §0 无 stale 入 G2 | pass |
| 术语入表 | advisory：复用词汇表术语（G2/G3、verified、planned） |
| ADR 可解析 | pass（0007–0009；INDEX 同步；H1 与文件名一致） |
| scope 闭包 | pass（`verify.py scope` PASS；双向差集空） |
| constituent-depth | pass（deep 行 VM 为合法 ID） |
| human-brief / business-landing / implement-trace / fault-derivation | pass |
| architecture-fitness `--strict` | pass |
| test-evidence `--strict` | pass（含声明矛盾判定） |
| selftest | pass（exit 0） |

## 语义对抗

### 1. 一致性

- round 1：规格内出现文件路径、任务编号在 design/human-brief 与契约不一致、ADR 编号冲突 —— 已修。
- round 2：design 仍写 HTTP 入口、ADR H1 仍自称 0001/0002/0003、G2 追溯指向不存在的 `fault-tests.txt`/`green.txt` —— 已修。
- round 4：性能红跑覆盖绿证据（`samples` 20→3）—— 已改为红跑 `--out ""`，绿 JSON 重录为 20 样本。
- round 5：两份活文档仍写 `P95=0.187231s` —— 已同步为 `0.208598s`，除本句引用外，旧值 `0.186` 命中 0。

### 2. 遗漏

- round 1：缺 G/B 双向样本、缺台账门禁行、角色分离未证据化 —— 已补 G/B 表、G0/G2 门禁行，并将 AS/攻击清单声明为 `isolation=degraded`、QC 独立。
- round 2：`OE-R9-1` 的 B- 用 413 容量冒充 P95 判据；`IBE-R1-1` 无注入命中证据 —— 已改为阈值收紧样本与 `leakage_injection.py` 可复跑证据。
- Phase 3 tail（`verify-all.txt` / `verify-selftest.txt` / `acceptance-report.md` / review 报告）在 G2 时按流程属后续阶段，未计为 G2 缺陷；验收报告须逐项记录其最终状态。

### 3. 过度设计

- round 1：`OrderQueryController` + `spring-boot-starter-web` 越过 Non-Goals —— 已删除；仅保留 `spring-boot-starter-json` 用于事件反序列化。
- `DeliveryLogRepository` 属必要证据装置（让「恰好一次」断言先等 `delivery=2`），不是过度设计。

### 对抗 → AS 落点

| 对抗项 | 影响 | 建议 | 落到 AS-id |
|--------|------|------|-----------|
| 声明超证据（性能红跑覆盖绿证据） | 门禁结论失真 | 红跑不写绿路径；文档只引用机器产出 | AS-OE-1 |
| 空断言（首事件即通过） | 「恰好一次」假绿 | 投递日志哨兵 | AS-JIE-3 / AS-JIE-4 |
| 413 冒充 P95 | 双向样本失效 | 新增 AS-CAP-1 | AS-CAP-1 |
| 规格含路径 | 规约污染 | 移除路径 | —（形状） |

## 非阻塞问题

1. **过程偏离（已披露）**：实现与 Phase 3 证据先于 G2 pass 完成；workpad 时间戳未篡改，已在 Confusions 登记并写入验收报告。后续 G3 仍以 G2 pass 为前置。
2. **运行器文档字符串/报告 revision**：盲测报告记录执行时 commit `3e2db6e`；后续 Java/证据修复未改动盲测资产，报告已注明。
3. **T10 依赖边**：契约与 tasks 已含 T01/T03/T04/T05/T06/T07/T08/T09 → T10。
4. **`max` 数值**：以 JSON 的 `0.209417s` 为准（三位小数 `0.209`），旧的 `0.188s` 已删除。
5. **implement-trace 曾 10 条 ADVISORY**：已在 T05–T10 补 path:line 与「漏掉/新增」行，`--strict` 转 PASS。

## Blocking (fatal)

无。

## Non-blocking (advisory)

- 见上「非阻塞问题」。

## limitations

- 本结论覆盖 G2 被审产物集与已声明证据的真实性；Phase 3 tail（verify-all / selftest 文件 / 验收报告 / Phase 4 报告）由后续阶段产出并单独核对。
- 六轮均为同模型不同上下文；未换模型（非硬门禁）。
- 未由 QC 重跑 Maven/变异/基准；以仓库内证据文件与文档一致性为准，最终运行由主 Agent 落盘。

## 复核记录（回归验证）

- **round 1**（attempt 1）：`return`（微调回流）——13 项：规格路径、G/B 缺失、构成 VM、任务编号、ADR、声明矛盾、台账空等。
- **round 2**（attempt 2）：`return` ——design HTTP 残留、ADR H1、G2 指针、B- 样本、台账门禁行。
- **round 3**（attempt 3）：`return` ——`impact.txt` 指针、AS-OE-1 用 413 冒充 P95。
- **round 4**（attempt 4）：`return` ——性能红跑覆盖绿证据（致命诚实性）。
- **round 5**（attempt 5）：`return` ——两份活文档 P95 数字未同步。
- **round 6**（attempt 6）：`pass` ——P95 全仓一致、无控制器残留、四项校验器 PASS。

## Routing

- `pass` → 主 Agent 写 G2 baseline-hash + `verified=true`（裁判不写台账）。
