# 意图识别盲测（eval/intent）

## 这是什么

把 `grill-with-docs` 的意图识别从「静态案例清单」变成**可复跑的人工评测**：

- `blind/`：13 条历史需求的**盲测输入**（只保留原始需求，隐去后续澄清/决策/实现/缺陷）。
- `key/answer-key.json`：答案键（期望 bucket / Must-NOT / 下一步 / 历史关键澄清 / 隐藏 token）。
- `runs/`：模型原始输出 + `manifest.json`（模型、提示词哈希、仓库 revision）。
- `scorecard.md`：逐例四项判定 + 判分依据（人工填写）。
- `report.md`：汇总、漏检/误报、通过率与局限。
- `runner/intent_eval.py`：机械校验（泄漏、完备、统计、已知漏问复测）。

## 怎么复跑

```bash
python3 eval/intent/runner/intent_eval.py check-leakage
python3 eval/intent/runner/intent_eval.py validate --suite blind
python3 eval/intent/runner/intent_eval.py validate --suite legacy
python3 eval/intent/runner/intent_eval.py stats --suite all
python3 eval/intent/runner/intent_eval.py retest known-miss
```

## 决策缺口扫描（通用规则实现）

B01/B11/B13 的教训不能只写成案例答案。仓库提供一套**通用**的 Phase 0 预检：

- [`templates/intent-decision-gap.md`](../../templates/intent-decision-gap.md)：资产/索引类、阶段产物类、异步事件/批量长任务类的通用决策维度、事实来源、风险/fatal 区分、N/A 证据纪律。
- [`runner/decision_gap_guard.py`](runner/decision_gap_guard.py)：`scan` 判断需求是否触发缺口；`audit` 检查模型输出是否覆盖适用维度，并抓「无仓库证据的 N/A」。
- [`tests/test_intent_decision_guard.py`](../../tests/test_intent_decision_guard.py)：正例（应识别）与反例（不应机械追问）的自动化测试。

```bash
python3 eval/intent/runner/decision_gap_guard.py scan --requirement-file req.txt
python3 eval/intent/runner/decision_gap_guard.py audit \
  --requirement-file req.txt --output-file answer.md
```

`prepare` 已把上述通用维度注入盲测提示，并要求输出 `已核对：…` 行逐项覆盖或标 N/A；N/A 必须带仓库证据，否则按未决决策提问。**规则测试通过 ≠ 模型盲测通过**；两者在报告中必须分开统计。

独立模型运行（未设置模型命令时明确 NOT EVALUATED）：

```bash
INTENT_MODEL_CMD='<读 stdin 的模型命令>' INTENT_MODEL_NAME='<模型名>' \
  python3 eval/intent/runner/run_blind.py --suite holdout
```

该 runner 不读取答案键；未运行前不得写通过率。

两套配置分别验收：

```bash
# 通用配置：不加载 override
INTENT_RUNS_DIR=eval/intent/runs/generic-v7 \
  python3 eval/intent/runner/intent_eval.py validate --suite blind \
  --scorecard eval/intent/scorecard-generic-v7.md

# 生产配置：加载 .grill-overrides.md
python3 eval/intent/runner/intent_eval.py validate --suite blind
```

通用配置结果见 [`scorecard-generic-v7.md`](scorecard-generic-v7.md) 与 [`docs/testing/acceptance-report-generic-intent.md`](../../docs/testing/acceptance-report-generic-intent.md)；生产配置见 [`scorecard.md`](scorecard.md)。

## intent-v2：独立运行 + 独立评分 + 硬失败

`eval/intent/datasets/intent-v2/` 是新的 8 类覆盖数据集（8 dev + 9 holdout，**小样本/smoke test**）：

```bash
# 1) 数据集/标签隔离/冻结输入 hash
python3 eval/intent/runner/intent_dataset.py check \
  --dataset-dir eval/intent/datasets/intent-v2

# 2) 只运行模型（不读 labels；未设置模型命令/端点 ⇒ NOT EVALUATED，退出 2）
INTENT_MODEL_CMD='<读 stdin 的模型命令>' INTENT_MODEL_NAME='<模型名>' \
  python3 eval/intent/runner/run_blind.py \
    --dataset-dir eval/intent/datasets/intent-v2 --split holdout

# 3) 独立评分（scorer 是唯一读取 labels 的步骤）
python3 eval/intent/runner/intent_score.py score \
  --dataset-dir eval/intent/datasets/intent-v2 --split holdout \
  --runs-dir eval/intent/runs/intent-v2/holdout \
  --independence <independence.json> \
  [--human-scorecard eval/intent/scorecard-v2.md] \
  [--judge-cmd '<judge 命令>' --calibration <calibration.json>] \
  --out-json <report.json> --out-md <report.md>

# 4) 基线 vs 候选
python3 eval/intent/runner/intent_score.py compare \
  --baseline <baseline.json> --candidate <candidate.json> \
  --out-json <compare.json> --out-md <compare.md>
```

**独立性证据**（`independence.json`）至少包含：`run_by`、`scored_by`（不得相同）、`model_receives_labels=false`、`scorer_reads_labels=true`。缺它 ⇒ `NOT EVALUATED`。
**评分来源**：人工评分卡或**已校准** judge 才能给出语义结论；只有确定性 rubric 时，指标只作诊断，`verdict=NOT EVALUATED`。
**硬失败**：`hard_fail_on_miss` / `hard_fail: true` 的权限、安全、迁移、分布式、不可逆风险遗漏，不能被其他高分或人工 PASS 抵消。
**Judge**：未与人工标注对照校准前，只能标为 `assistive_uncalibrated`，不得作为独立验收结论。
**当前状态**：[`scorecard-v2.md`](scorecard-v2.md) 为 `NOT EVALUATED` —— 没有真实模型运行、独立评分与独立性证据；不得声称意图识别能力已提升。

## 纪律

1. runner **不判**「模型意图识别通过」；只校验资料完备与记录齐全。
2. 缺行、缺 run 记录、verdict 越域或无依据 ⇒ 非零退出且**不输出通过率**。
3. 判分依据里出现「格式校验通过 / fixture 通过 / 静态检查通过」⇒ 视为冒充，判失败。
4. `legacy` 套件（18 条）期望可见，**不计入盲测通过率**；它的角色是剧本一致性回归。
5. 报告必须注明模型、提示词、仓库 revision、评审人与 `isolation` 级别；通过率只在该隔离声明内成立。**不以用户签字作为完成前置**。
