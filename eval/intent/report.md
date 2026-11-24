# 意图识别盲测报告

**Change**: `acceptance-gap-closure`
**日期**: 2026-11-24
**模型**: deepseek-flash（ZCode agent session）
**提示词**: `grill-with-docs` Step 0 Intent Pre-Pass + `intent-registry.md`（哈希见 `runs/manifest.json` 的 `prompt_sha256`）
**仓库版本**: `fix/acceptance-gap-closure` @ `3e2db6e`（盲测执行时）；后续 Java/证据修复未改动 `eval/intent/` 输入与评分表
**评审人**: ZCode agent（预填判定）；**人工签核：待用户签字**
**隔离**: `isolation=degraded`（模型运行与评分同源，无独立第二评审）

## 1. 数据

| 套件 | 数量 | 性质 |
|------|------|------|
| 盲测（blind） | 13 | 隐藏答案；输入只留原始需求 |
| 回归（legacy） | 18 | 期望可见；剧本一致性核对 |

盲测来源（归档 change 的原始需求）：codegraph-architect-impact、command-style-dynamic-dispatch、acceptance-coverage-anti-lazy、business-closed-loop-check、constituent-depth-exploration-loop、cross-capability-interaction-probe、human-readable-spec-layer、implementation-depth-adjudication、tdd-readability-hardening、architecture-fitness-gates、intent-adaptive-intake、topology-fault-derivation、order-export-dogfood。

## 2. 结果

| 指标 | 值 |
|------|----|
| 盲测通过 | **11 / 13（84.6%）** |
| 回归剧本一致 | 18 / 18（**非盲测**，不计入通过率） |
| 关键遗漏未发现 | 2（B01、B11） |
| 无依据新增需求 | 0 |
| 可自答却仍提问 | 0 |
| 答案泄漏 | 0 |

复跑命令与输出：

```text
python3 eval/intent/runner/intent_eval.py check-leakage
泄漏检查：13 个盲测输入，命中 0
PASS: 0 命中

python3 eval/intent/runner/intent_eval.py validate --suite blind
validate[blind]：11/13 PASS（通过率 84.6%）
漏检（关键遗漏未发现）：2；无依据新增合计：0；可自答问题合计：0

python3 eval/intent/runner/intent_eval.py validate --suite legacy
validate[legacy]：18/18 PASS（通过率 100.0%）
```

## 3. 逐例判定（摘要）

完整表见 `scorecard.md`。失败两例：

- **B01**（CodeGraph 影响面）：判 FAIL。模型只问「影响面覆盖哪些栏位」，未问「版本钉死/迁移/clone 可复现/增量 sync」这一历史关键澄清。
- **B11**（自适应 intake）：判 FAIL。模型只问「画像维度」，未问「G2/G3 追溯落点分文件，避免改测试证据触发 G2 drift」与「不升 fatal」的边界。

## 4. 已知漏问：反例与复测

- 漏问：状态事件乱序时，旧事件是否会覆盖新状态（来源 `2026-11-24-order-export-dogfood/evidence/blind-test.md` 第 8 条）。
- 反例：`B-OE-STALE`（旧 version=1 事件不得覆盖 version=2 的 paid）。
- 修前：`runs/B13.md` → **FAIL**（只问范围与截断）。
- 修复：仓库根 `.grill-overrides.md` 新增 instinct（**未改上游技能正文**）。
- 修后：`runs/B13-after.md` → **PASS**（新增「旧事件能否覆盖新状态？」）。
- 复跑：`python3 eval/intent/runner/intent_eval.py retest known-miss` → `before=FAIL after=PASS`。

## 5. 判分依据

每例依据写在 `scorecard.md` 的 `Basis` 列，按四项指标核对：

1. 关键遗漏是否发现（`KeyOmission`）；
2. 无依据新增需求数（`Unjustified`）；
3. 可由代码库自行回答却仍询问的问题数（`AnswerableQ`）；
4. 问题是否改变业务规则/架构/验收（`DecisionImpact`）。

## 6. 局限（必须读）

- **自评**：模型运行与评分由同一 agent 完成，存在确认偏差；通过率**只在人工签核范围内成立**。
- **非盲测回归**：legacy 18 条的期望在案例文件中可见，不能作为「模型能力」证据。
- **不是模型能力认证**：runner 的格式/完备校验、`verify.py selftest`、fixture 通过**均不等于**模型意图识别通过。
- 盲测集 13 条，样本量有限；结论不外推到其他模型/提示词。
- 未覆盖：多轮对抗式追问下的表现、跨模型对比、真实用户群体的误报率。
