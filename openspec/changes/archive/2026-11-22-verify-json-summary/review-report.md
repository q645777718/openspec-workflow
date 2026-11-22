# Review Report: verify-json-summary

**Change**: `verify-json-summary`
**Fixed point**: 工作区当前内容（该目录无 git 元数据）
**审核范围**: `scripts/verify.py` 的 `Report.json_payload` / `emit_json` / `--json` 分支，以及约束它的 spec、契约、design 与验收样本
**结论**：`pass`
**返工模式**：`—`
**attempt**：1
**被审产物集**：`scripts/verify.py`、`openspec/changes/verify-json-summary/specs/verify-json-summary/spec.md`、`execution-contract.md`、`design.md`、`acceptance-samples.md`

> 另读作一致性核对（不单独构成判定依据）：`equivalence-inventory.md`、`evidence/probe.md`、`evidence/coverage-matrix.md`、`acceptance-attack-list.md`、`qc-report.md`、`test-strategy.md`、`workpad.md`、`docs/adr/0006-verify-json-summary.md`。

复审实测（只读）：

- `python3 scripts/verify.py all --json --change verify-json-summary` → keys 恰为 `{change_filter,pass,fail,skip,rows}`，`29/0/1`，rows=30，exit=0
- `python3 scripts/verify.py all --json` → `change_filter=None`，`29/0/1`，exit=0
- `python3 scripts/verify.py presence --json --change verify-json-summary` → `change_filter=verify-json-summary`，exit=0
- `python3 scripts/verify.py all --json --change does-not-exist` → `fail=1`、单行 `change-filter` FAIL、exit=1
- `python3 scripts/verify.py all --change verify-json-summary` → `PASS=29 FAIL=0 SKIP=1` + 两段结论，exit=0
- `python3 scripts/verify.py --help` → `--json` 帮助文本已标注“仅报告型子命令；selftest/record-skills 忽略”
- `all` 内含 `workpad` 检查（3 行门禁记录）PASS；该检查会复算 G0/G2/G3 基准哈希并比对，说明台账哈希与当前产物一致

## Standards

未发现阻断级规范问题；`Report` 新增方法与既有 `rows` / `counts` 风格一致，仅用标准库 `json`。

| # | 严重度 | 位置 | 核对结论 |
|---|--------|------|----------|
| S1 | 已修正 | `scripts/verify.py` 的 JSON 输出分支 | 抽出 `emit_json(report, change_filter)`，未知 change 与正常路径共用，重复输出块已消除 |
| S-help | 已修正 | `--json` argparse 帮助 | 明确“仅报告型子命令；selftest/record-skills 忽略” |
| S2 | 低（保留） | `counts()` 与 `json_payload()` | 状态字面量 `PASS/FAIL/SKIP` 直接透传；未来若新增状态，`pass+fail+skip` 可能不等于 rows。当前实测 29+0+1=30=rows，无缺陷，属潜在可维护性提示 |

### 本轴未覆盖

- 正确性缺陷（逻辑错误、边界条件错误）：本流水线无归属角色 ⇒ **已知空白**（触发条件 = 为其设立角色的 change 被提出时）。
- 性能退化判定：**性能基准支援角色（只出证据、不评判）**。
- 架构边界、数据所有权、失败模式与安全：**三轴的另一轴（Architecture & Risk）**。

## Spec

逐条核对 `spec.md`：

- R1.1 只向 stdout 写一个 JSON 对象、不写人类行：**符合**。`emit_json` 是唯一 JSON 出口；`all --json` 的 stdout 整体可 `json.load`，无人类行混入。
- R1.2 含 `pass` / `fail` / `skip` / `rows` / `change_filter`：**符合且不再有超集字段**。`Report.json_payload` 现仅返回这五个键；实测 keys 恰为五者，`root` 已移除。
- R1.3 `rows[]` 含 `check` / `status` / `lines`：**符合**（实测 row keys 恰为三者）。
- R1.4 带活动 change 时 `change_filter` 如实记录：**符合**（实测 `verify-json-summary`；无过滤为 `None`；未知 change 回显 `does-not-exist`）。
- R2.1 不带 `--json` 时人类输出不变：**符合**。默认仍走 `report.print()` + `print_summary()`；实测计数与两段结论正常。
- R2.2 退出码语义不变（FAIL ⇒ 1，否则 0）：**符合**。JSON 分支与 `print_summary()` 等价；实测 0/0 与 1/1。
- R2.3 未知 change 判失败且 JSON 输出失败行：**符合**。先 `add("change-filter", FAIL, ...)` 再 `emit_json`；实测失败行 + exit 1。
- R2.4 不新增第三方依赖：**符合**，仅标准库 `json`。

前次 advisory 处理核对：

- SP1（已修正）：JSON 不再输出绝对路径 `root`；键集与 design、proposal、ADR-0006 完全一致。
- SP2（已修正）：`acceptance-samples.md` 与 `equivalence-inventory.md` 均改为“计数与人类输出一致”的相对判据，不再硬编码 18/0/12。
- SP3（已修正）：help 文本已限定 `--json` 作用域。

### 本轴未覆盖

- 正确性缺陷（实现逻辑与规约之外的错误）：**已知空白**（本流水线无归属角色）。
- 架构层风险（失败模式、数据所有权、安全）：**三轴的另一轴（Architecture & Risk）**。
- 性能退化判定：**性能基准支援角色（只出证据、不评判）**。

## Architecture & Risk

- **ADR 一致性**：ADR-0006 采纳候选 B（`Report.json_payload` + `--json` 分支），字段集与实现、设计三者一致。
- **边界**：`emit_json` 统一输出分支；`--json` 仅在两个输出点生效；检查逻辑未改，`run_all` 仅遍历 `ALL_CHECKS` 并 `add`。符合 design 的 Seams 声明。
- **数据所有权**：`Report` 为唯一内存源，JSON 为只读派生视图，无反向写状态。
- **失败模式**：未知 change → JSON 失败行 + exit 1（实测）；检查 FAIL → JSON `fail` 计数 + rows；序列化/检查异常 → traceback 到 stderr、非零退出（design 已声明）。低风险：内部异常时机器消费方拿到空 stdout 而非 JSON 错误对象，非本轮要求。
- **安全**：绝对路径 `root` 已移出 JSON，路径披露与跨机不可复现风险消除。stdout 纯度成立；stderr 可能含无关 `DeprecationWarning`（非本 change 引入），消费方须只解析 stdout。
- **可运维性**：退出码 0/0、1/1 已实证；`--json` 作用域已在 help 声明。
- **基准哈希完整性**：`workpad` 检查复算 G0/G2/G3 并 PASS，与台账声明一致。

未发现边界破坏、数据所有权错误或安全阻断项。

### 隔离状态

- 独立 sub-agent：是（fresh context，只读）
- 只读工具：是

### 本轴未覆盖

- 正确性缺陷（逻辑/边界错误）：**已知空白**（本流水线无归属角色）。
- 性能退化判定：**性能基准支援角色（只出证据、不评判）**。
- 编码规范/坏味道与规约符合度：**三轴的另一轴（Standards / Spec）**。
- 安全专项测试/渗透测试：本轴只做架构级检查，**不替代**专项测试；该类判定无归属角色 ⇒ **已知空白**（触发条件 = 为其设立角色的 change 被提出时）。

## Operations Readiness

CLI-only，无部署、无数据迁移、无对外契约变更。

| 项 | 结论 | 理由 |
|----|------|------|
| Rollout | N/A | 本地单脚本，无发布流程 |
| Rollback | 移除 `--json` 分支 | design §9；可逆 |
| Observability | 退出码 + JSON 计数 | 已实测 |
| Capacity | N/A | 单次 CLI，无性能目标 |
| Failure modes | 已验 | 未知 change（exit 1）/ 检查 FAIL / 序列化异常 |
| Runbook | N/A | 无部署面 |

## limitations

- 无 git 元数据，无法对改动前后人类输出做字节级 diff；R2.1 由代码路径比对（默认分支与 `args.json` 互斥）+ 计数/结论实测支撑，非字节级证据。
- 未运行 `selftest`（非目标，且会创建临时夹具）；G0/G2/G3 基准哈希通过 `workpad` 检查间接验证，未逐门手动重算。
- 未审计外部 JSON 消费方，未做性能/安全对抗性测试。

## 结论声明

本结论只对上述被审产物集与覆盖范围成立；`pass` 不等于“代码没有问题”。正确性缺陷在本流水线无归属角色（已知空白），安全专项测试与性能退化判定不在本次覆盖范围内。
