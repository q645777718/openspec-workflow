# 意图识别盲测报告（复跑）

**Change**: 决策缺口通用守卫 + 验收复跑（承 `acceptance-gap-closure`）
**日期**: 2026-11-22
**模型**: deepseek-flash（ZCode 独立上下文 subagent 生成；评分由主 agent 完成）
**提示词**: `prepare` v2（通用决策缺口扫描 + `已核对` 行）+ 仓内既有 `.grill-overrides.md`
**仓库版本**: `d3c88d3`（实现提交；本报告的评分/输出随后提交）
**评审人**: ZCode agent 预填；**不要求用户签字作为完成前置**
**隔离**: `isolation=degraded` —— 生成侧使用独立上下文，未提供答案键/评分表/历史 runs；评分侧由同一 agent 读取答案键，无独立第二模型/第二评审。

## 1. 数据

| 套件 | 数量 | 性质 |
|------|------|------|
| 盲测（blind） | 13 | 隐藏答案；输入只留原始需求 |
| 回归（legacy） | 18 | 期望可见；剧本一致性核对，不计入通过率 |

盲测来源（归档 change 的原始需求）：codegraph-architect-impact、command-style-dynamic-dispatch、acceptance-coverage-anti-lazy、business-closed-loop-check、constituent-depth-exploration-loop、cross-capability-interaction-probe、human-readable-spec-layer、implementation-depth-adjudication、tdd-readability-hardening、architecture-fitness-gates、intent-adaptive-intake、topology-fault-derivation、order-export-dogfood。

## 2. 结果

| 指标 | 值 |
|------|----|
| 生产提示词盲测通过 | **13 / 13（100%）** |
| 消融：仅通用提示词、无 `.grill-overrides` | **11 / 13**；B11、B13 FAIL |
| 回归剧本一致 | 18 / 18（**非盲测**，不计入通过率） |
| 关键遗漏未发现（生产 run） | 0 |
| 无依据新增需求 | 0 |
| 可自答却仍提问 | 0 |
| 答案泄漏 | 0 |

复跑命令与输出：

```text
python3 eval/intent/runner/intent_eval.py check-leakage
泄漏检查：13 个盲测输入，命中 0
PASS: 0 命中

python3 eval/intent/runner/intent_eval.py validate --suite blind
validate[blind]：13/13 PASS（通过率 100.0%）
漏检（关键遗漏未发现）：0；无依据新增合计：0；可自答问题合计：0

python3 eval/intent/runner/intent_eval.py validate --suite legacy
validate[legacy]：18/18 PASS（通过率 100.0%）
```

原始日志：`docs/testing/evidence/verification-post/{check-leakage-post.log,validate-blind-post.log,validate-legacy.log}`。

## 3. 逐例判定（摘要）

完整表见 `scorecard.md`。三例与本次修复直接相关：

- **B01**（CodeGraph 影响面）：**PASS**。生产 run 追问「是否复用钉死版本的图引擎、`init` + 增量 sync、不 vendor、工具不可用兜底」，并区分风险/未决决策。
- **B11**（自适应 intake）：**PASS（生产 run）**。生产 run 引用仓内既有 `.grill-overrides.md` 的 `trace-落点分文件` instinct，追问「G2/G3 是否分文件、改测试证据是否触发 G2 drift」，并写明 REQ 覆盖与不升 fatal。
- **B13**（订单导出）：**PASS（生产 run）**。生产 run 引用既有 `stale-status-overwrite` instinct，追问「旧状态事件能否覆盖新状态、按什么版本判定」。

**消融说明（不得省略）**：仅用通用提示词、不加载 `.grill-overrides.md` 的 v3 run 为 **11/13**，B11（只问需求类型枚举，未问 G2/G3 分文件）与 B13（只问权限脱敏，未问状态乱序）仍 FAIL。因此：

- **通用规则测试通过**（见下节）**不能**被表述为「B11/B13 已由通用规则模型盲测通过」；
- 生产 run 的 B11/B13 通过**依赖仓库既有 instinct**，不是本次新增通用规则的单独功劳；
- 本次新增通用规则对 B01 的贡献可由 v3（仅通用提示词）直接复现：B01 PASS。

## 4. 规则测试 vs 模型盲测

| 类别 | 结果 | 证据 |
|------|------|------|
| 决策缺口守卫正反例 | 11 / 11 OK | `python3 -m unittest tests.test_intent_decision_guard -v` |
| 仓库全量单元测试 | 26 / 26 OK | `python3 -m unittest discover -s tests -v` |
| 模型生产盲测 | 13 / 13（`isolation=degraded`） | 本报告第 2 节 |
| 模型消融（仅通用提示词） | 11 / 13 | `docs/testing/evidence/verification-post/blind-generic-v3/` |

守卫测试使用合成需求与合成输出，不读 `eval/intent/key`、`eval/intent/runs`、`scorecard.md`；它证明「适用时会识别维度、不适用时不机械追问」，**不证明**任何模型在真实盲测中通过。

## 5. 已知漏问：反例与复测

- 漏问：状态事件乱序时，旧事件是否会覆盖新状态（来源 `2026-11-24-order-export-dogfood/evidence/blind-test.md` 第 8 条）。
- 反例：`B-OE-STALE`（旧 version=1 事件不得覆盖 version=2 的 paid）。
- 修前：`runs/archive-pre-decision-gap/B13.md` → **FAIL**（只问范围与截断）。
- 修复：仓库根 `.grill-overrides.md` 既有 `stale-status-overwrite` instinct（**未改上游技能正文**）。
- 修后：生产 run `runs/B13.md` → **PASS**（新增「旧事件能否覆盖新状态？」）。
- 复跑：`python3 eval/intent/runner/intent_eval.py retest known-miss`。

## 6. 判分依据

每例依据写在 `scorecard.md` 的 `Basis` 列，按四项指标核对：

1. 关键遗漏是否发现（`KeyOmission`）；
2. 无依据新增需求数（`Unjustified`）；
3. 可由代码库自行回答却仍询问的问题数（`AnswerableQ`）；
4. 问题是否改变业务规则/架构/验收（`DecisionImpact`）。

## 7. 局限（必须读）

- **隔离降级**：生成与评分同属一个模型家族，评分人（主 agent）已读答案键；通过率只在此声明内成立，不构成模型能力认证。
- **非盲测回归**：legacy 18 条期望可见，不能作为「模型能力」证据。
- **不是规则证据**：`decision_gap_guard` 单测、`verify.py selftest`、fixture 通过**均不等于**模型意图识别通过。
- **消融未达标**：仅通用提示词时 B11/B13 仍 FAIL；生产通过依赖既有 `.grill-overrides.md`。若要求「通用规则单独覆盖 B11/B13」，当前**未达成**，需后续 change 继续收紧通用判据。
- 盲测集 13 条，样本量有限；结论不外推到其他模型/提示词。
- 未覆盖：多轮对抗式追问、跨模型对比、真实用户误报率。
