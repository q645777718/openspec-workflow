# Design: completion-integrity-judge

**Seam** = 「被审产物集是否被未申报地缩减」这个判定点（位置：change 生命周期）。
**Interface**：`reconcile(change) → { ok | missing(成员) | declared(成员) }`。
**删除测试**：删掉该 seam ⇒ 只能靠聚合哈希报 generic drift，**无法**区分「正常修改」与「偷删验收物」，申报机制也无处核对 ⇒ 正是 D2。保留。
**两个 adapter**：① 人（裁判读申报段）；② 脚本（`completion` 子命令）。
**必需产物集（按 status）**：基线 = 变更清单 + 提案 + 设计说明 + 任务清单 + 台账 + ≥1 规约；`approved`/`in-progress`/`reviewed`/`archived` 追加质检报告 + 验收样本集；`reviewed`/`archived` 再追加审查报告。
**落地映射**：`specs/completion-verification/spec.md`（delta）/ `.superpowers/sdd/progress.md`（申报段）/ `WORKFLOW.md`（命令表 + 台账纪律）/ `AGENTS.md`（完成判定小节）/ `docs/glossary.md`（术语）/ `scripts/verify.py`（子命令 + 夹具 + 坏样本）。
