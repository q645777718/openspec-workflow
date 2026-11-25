# Intent 数据集统计（截至 2026-11-25）

**结论先行**：没有一份数据集具备“已审核冻结标签 + 独立运行 + 已验证隔离 + 独立评分”的评测资格；
所有 intent 评测结论保持 `NOT EVALUATED`。本文件只记录数量与状态，不得当作通过率。

**运行记录**：intent-v3 holdout 已用 ZCode 配置的 `deepseek-flash` 在 macOS sandbox-exec 下
真实运行 **9/9**（`RUN_COMPLETE`）；H05 首跑 8000 token 只返回思考，单独 16000 重试并保留
`H05.attempt-1.md`。旧 H01 smoke 运行（无沙箱）保留在 `runs-zcode-deepseek/`，未升格。
holdout 标签已由独立 reviewer 逐条批准（9/9，2026-11-25T06:37:49Z）；dev 仍 draft。
人工盲评 9/9 PASS，但与标签派生 rubric 9/9 FAIL 分歧；总体 `EVALUATED/PASS`（仅 9 条试点），不声称版本提升。

## 数量与用途

| 数据集 / 套件 | dev | holdout | 用途 | 标签状态 | 评测资格 |
|---------------|-----|---------|------|----------|----------|
| `eval/intent/blind/`（v1 B01–B13） | — | 13 | 历史盲测输入（v1 prompt） | 答案键 `eval/intent/key/answer-key.json` | 历史结果，不用于 intent-v2/v3 结论 |
| `eval/intent/holdout/`（v1 H01–H07） | — | 7 | 历史 holdout | 答案键 `key/holdout-answer-key.json` | 历史结果，不用于新结论 |
| `intent-v2` | 8 | 9 | 8 类覆盖 smoke test | 全部 `draft`；`reviewer`/`reviewed_at` 缺失 | **NOT ELIGIBLE** |
| `intent-v3` | 3 | 9 | 新增独立候选样本（含非功能类别） | holdout 9/9 `approved`（reviewer=蒙家乐）；dev 仍 `draft` | holdout **ELIGIBLE**；dev **NOT ELIGIBLE**；试点结果 PASS 9/9（人工），rubric 9/9 FAIL |

## 新旧样本口径（不得混写）

- **intent-v2 holdout 9 例中，只有 H08–H09 是新写需求**；H01–H07 复用 v1 holdout 的既有需求文本
  （新文件、新标签），**不是未见过的盲样**。不得把 9 例描述为 9 条独立新样本。
- **intent-v3 holdout 9 例均为本次新写需求**，但编写者与标签草拟者是同一 agent 会话，
  **不构成独立标注**；在独立人工评审前只能算“候选盲测集”。
- dev 样本只用于开发调试，**不计入**任何 holdout 结论。

## 类别覆盖

| 类别 | intent-v2 holdout | intent-v3 holdout |
|------|-------------------|-------------------|
| clear-direct | H06 | H01 |
| ambiguous-constraint | H01 | H02 |
| implied-business-rule | H04 | H03 |
| repo-fact-required | H07 | H04 |
| solution-selection | H03 | H05 |
| high-risk-authz-security-migration | H02, H09 | H06 |
| concurrency-async-distributed | H05 | H07 |
| scope-boundary-conflict-irreversible | H08 | H08 |
| non-functional-requirements | —（v2 无此类） | H09 |

## 审核状态字段

`intent_dataset.label_eligibility()` 要求以下**全部**成立才给 `approved`：

1. `manifest.splits.<split>.labels_review_status == "approved"`
2. `manifest.splits.<split>.labels_reviewer` 非空
3. `manifest.splits.<split>.labels_reviewed_at` 为 ISO-8601
4. 每条标签 `review_status == "approved"`、`reviewer` 非空、`reviewed_at` 为 ISO-8601
5. labels 文件 hash、每条输入 hash 与 manifest 一致；案例 ID 无缺失/重复/跨 split 冲突

任一条不成立 ⇒ 评分器输出 `NOT EVALUATED`（不是 FAIL，也不是 PASS）。

## 复核命令

```bash
python3 eval/intent/runner/intent_dataset.py check --dataset-dir eval/intent/datasets/intent-v2
python3 eval/intent/runner/intent_dataset.py check --dataset-dir eval/intent/datasets/intent-v3
python3 eval/intent/runner/run_blind.py --dataset-dir eval/intent/datasets/intent-v3 --split holdout --probe
```

预期：数据集结构 `PASS`，但两套数据集都打印“评测资格：NOT ELIGIBLE”；隔离探针在未提供沙箱时
输出 `independence_status = NOT VERIFIED` 并退出 2。
