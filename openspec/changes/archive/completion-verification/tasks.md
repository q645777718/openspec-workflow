# Tasks: completion-verification

**Change**: `completion-verification`  **Status**: designed
**对应契约**: `execution-contract.md`

> 本 change 的 ticket 全为非代码类（规则/文档/模板/脚本），`执行者` 一律为 `—`（主 Agent 执行）。顺序：`T01 → T02 → T03 → T04 → T05`。

## 0. 前置
- [ ] 范围 = 提案 §3 的 R1–R4，不多不少。
- [ ] 冻结：技能库正文、只读归档、`docs/adr/`、`CONTEXT.md`、领域模板、`config.yaml` 门禁表、其余 capability 正文。
- [ ] 不新增：阶段数（6）、专家数（13）、产物类、门禁条目、运行时依赖。

## 1. 完成判定 capability `[T01]`
- [ ] `completion-verification` 规约 R1–R4 + AC + DoD + Test Strategy + 双向样本 + Validation Matrix（R↔V 差集为空）。**[已产出]**
- [ ] 词汇表新增 4 条术语（`完成判定`/`独立验证位`/`完整性对账`/`limitations 段`，各含 `_Avoid_`）。

## 2. 规则层与执行层接线 `[T02]`
- [ ] `AGENTS.md` 门禁分级段：新增「完成判定 = 五门合取」小节 + `pass` 表述约束。
- [ ] `AGENTS.md` 台账写入权分工：`verified` 列写权 = 裁判判定 / 主 Agent 写入 / 执行者不可写。
- [ ] `WORKFLOW.md` 阶段进入协议：门禁记录行字段补 `verified`。
- [ ] `WORKFLOW.md` 各 `gate fatal`（G0/G2/G3/G4/G5）exit criteria 补「写入 `verified`（`pass` 时须为 `true`）」。
- [ ] `WORKFLOW.md` Phase 2 清单补「完成判定五门合取」一项（fatal）。
- [ ] `WORKFLOW.md` Phase 4 排他声明补「报告必含 `limitations` 段」。

## 3. 台账模板 `[T03]`
- [ ] `.superpowers/sdd/progress.md` 门禁记录表新增 `verified` 列（取值域 `{true,false}`）+ 填写说明。

## 4. 校验器 `[T04]`
- [ ] `scripts/verify.py` 的 `check_workpad` 校验 `verified`：存在 + 取值域；`结论=pass` 且 `verified != true` ⇒ FAIL。
- [ ] selftest 新增 2 条坏样本：① `pass` + `verified=false` → FAIL；② 删去 `verified` 列 → FAIL。
- [ ] 命令执行留证：`verify.py all` + `selftest` 的命令与输出。

## 5. 集成与验收 `[T05]`
- [ ] 本 change 自身规约示范新格式（自举核对）。
- [ ] 反例演练：`pass`+`verified=false` → FAIL；无申报删除 → 判 drift。
- [ ] R↔V 自查为空；双向样本成对。
- [ ] 运行时副本同步（需授权；未授权按降级）。
- [ ] 结论回流主 Agent。

## 6. Phase 门禁
- [ ] G0 / G2 / G3 / G4 / G5 逐个 pass 并写入 `verified` 与基准哈希。

## 7. 明确不在本 change 内
- [ ] 不改技能库正文 / 只读归档 / `docs/adr/` / `CONTEXT.md` / 领域模板 / `config.yaml` 门禁表。
- [ ] 不引入 LHH 代码、变异引擎、任何运行时依赖。
- [ ] 不把「证据强度 / oracle 独立性」做成 fatal。
- [ ] 不新增门禁条目与产物类。
