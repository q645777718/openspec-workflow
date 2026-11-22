# Tasks: completion-integrity-judge
**Status**: designed  **对应契约**: `execution-contract.md`  顺序：T01→T02→T03→T04
## 1. 规约 `[T01]`
- [ ] delta `completion-verification`：R5 + AC7 + `V11-R5-1` + 样本对 + DoD 行（R↔V 差集为空）。
- [ ] 词汇表新增术语 `申报（删除 / 改名）`（含 `_Avoid_`）。
## 2. 台账模板 `[T02]`
- [ ] `.superpowers/sdd/progress.md` 新增固定段 `### 申报（删除 / 改名）`（格式 + 允许为空）。
## 3. 执行层/规则层接线 `[T03]`
- [ ] `WORKFLOW.md` 命令表加 `completion` 行；台账纪律提「删除/改名须申报」。
- [ ] `AGENTS.md` 完成判定小节补「对账由 `completion` 子命令判定」。
## 4. 校验器 `[T04]`
- [ ] `verify.py` 新增 `completion` 子命令（必需产物集 + 申报覆盖 + `verified` 复核）；`SUBCOMMANDS`/`run_all`/`main` 注册。
- [ ] 夹具 `seed_sample_change` 补 `.openspec.yaml`（status）+ `tasks.md`（使好样本满足基线）。
- [ ] 坏样本 2 条：移除必需产物未申报 ⇒ FAIL；申报段未覆盖该成员 ⇒ 仍 FAIL。
- [ ] 留证：`verify.py all` + `completion` + `selftest` 命令与输出。
## 5. 明确不在本 change 内
- [ ] 不建新产物类；不区分 rename/delete（原理上限 ③）；不改技能库/归档/ADR/CONTEXT/领域模板/门禁表。
