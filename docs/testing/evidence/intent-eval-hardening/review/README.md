# 独立审核 / 盲评交接包（intent-v3 holdout）

> 本目录是**交接材料**，不是评测结论。真实标签仍是 `draft`；没有任何人完成独立审核或评分。
> Agent 不会、也不能自行把 draft 改成 approved。

## 1. 标签审核包（交给独立标签审核人）

`label-packet/`：

- `inputs/`：9 条需求原文
- `candidate-labels.json`：候选标签（draft）
- `label-definitions.md`：字段定义与审核动作
- `review-sheet.md`：逐条审核表
- `review-template.json`：待填写模板

**不给审核人**：模型输出、运行者、评分包、本 README 之外的运行记录。

审核人操作：

1. 复制 `review-template.json` 为 `review.json`；
2. 填 `reviewer`（真实独立身份）、`reviewed_at`（ISO-8601）；
3. 每条填 `decision`：`approve` / `edit`（附 `corrected_label`）/ `reject`；
4. 交回 `review.json`。

评测负责人执行（reviewer 必须 ≠ runner）：

```bash
# 先 dry-run：只校验，不写盘
python3 eval/intent/runner/intent_review.py import-labels \
  --dataset-dir eval/intent/datasets/intent-v3 --split holdout \
  --review <review.json> --runner-id '<runner-id>'

# 校验通过且确认身份后，才允许写盘
python3 eval/intent/runner/intent_review.py import-labels \
  --dataset-dir eval/intent/datasets/intent-v3 --split holdout \
  --review <review.json> --runner-id '<runner-id>' --apply
```

只要有 reject、缺案例、hash 不匹配、缺 reviewer/时间、reviewer=runner，导入直接 `BLOCKED`。

## 2. 匿名评分包（交给独立评分人）

`scoring-packet/`：

- `items/S-xxxx.md`：需求文本 + 匿名模型输出（随机 ID，顺序已打乱）
- `rubric.md`：分项 rubric 与提交格式
- `scores-template.json`：待填写模板
- `packet-manifest.json`：packet_id、rubric 版本、覆盖情况（不含案例 ID/模型/运行者）

**不给评分人**：`scoring-packet-owner.json`（含 anon→case 映射、模型、run_by、seed）、标签、运行记录。

评分人操作：填 `scores-template.json` 的 `scorer`、`scored_at`、每条 `verdict`/`basis`，交回。

评测负责人执行（标签必须先 approved；否则导入 `BLOCKED`）：

```bash
python3 eval/intent/runner/intent_review.py import-scores \
  --dataset-dir eval/intent/datasets/intent-v3 --split holdout \
  --packet docs/testing/evidence/intent-eval-hardening/review/scoring-packet \
  --scores <scores.json> \
  --mapping docs/testing/evidence/intent-eval-hardening/review/scoring-packet-owner.json \
  --runner-id '<runner-id>' --out <import-dir> \
  --runs-dir <runs>   # 可选：与标签派生 rubric 比较，列出分歧项
```

导入成功才生成 `human-scorecard.md`（可交给 `intent_score.py --human-scorecard`）。
scorer == runner ⇒ `INDEPENDENT_SCORING_NOT_VERIFIED`。

## 3. 人工审批门禁与宿主回退

先运行 `intent_gate.py host`：ZCode 用宿主弹窗；cursor/claude-code/codex 未验证则回退到
`gate-request` + chat/CLI；CI 保持 `BLOCKED`。当前实测 host=`zcode`、mode=`host-popup`。

身份认证默认 `none`：现有 4 条决定是 `identity_verified=false`。强身份用
`--identity-verifier hmac|command|oidc|github` + `--identity-token` + `--require-verified-identity`；
缺验证器/验证失败时 final 会被拒绝。

## 4. 人工审批门禁

门禁请求与决定：

- `../gate/`：run approve（06:36:13Z）、labels approve（06:37:49Z）。
- `../gate-final/`：scoring approve（06:42:43Z）、final approve（06:43:05Z）。
- reviewer 均为 `蒙家乐（当前用户）`；runner 为 `zcode-agent (sandbox session 2026-11-25)`。

规则：`reviewer` 不得等于 runner；`run` 仅在 `RUN_COMPLETE` 时可批准；`labels` 必须附逐条
`review.json`；`scoring` 需要 `SCORING_COMPLETE`；`final` 需要 `overall=EVALUATED`。
决定只追加到 `decisions.json`，Agent 不代替人类决定。

## 5. 当前状态

- 标签：holdout **`LABELS_APPROVED`（9/9）**，reviewer=蒙家乐，2026-11-25T06:37:49Z；dev 仍 draft
- 运行：`RUN_COMPLETE`（9/9，OS 沙箱 VERIFIED）
- 评分：**`SCORING_COMPLETE`**（人工盲评 9/9，scorer=蒙家乐；run_by=agent）
- 独立性：**VERIFIED**（`run_by != scored_by`，盲评模式；但无第二位评审人）
- 总体：**`EVALUATED / PASS`（仅 9 条 holdout 试点）**，final 门禁已于 2026-11-25T06:43:05Z 批准
- 强分歧：人工 9/9 PASS vs 标签派生 rubric 9/9 FAIL；H04 未直接回答却判 PASS
- 不得声称版本提升；只能报告本次 9 条试点结果
