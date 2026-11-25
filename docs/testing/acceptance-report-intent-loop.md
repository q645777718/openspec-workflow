# 验收报告：需求意图识别与评测闭环

**工作项**: `intent-recognition-eval-loop`（直接规则集/评测器改动；未新建 openspec change 包）
**日期**: 2026-11-25
**基线**: `master` @ `1b4540b`（工作区改动未提交）
**规则集 revision**: `ef98f3e67392`（已同步运行时副本；`verify.py revision` / `copies` / `pinned-skills` PASS）

> **流程说明**：本次按用户要求直接实施，未走 G0–G5 的 change 包流程。若后续要把这批改动纳入正式 SDD 审计，应把本报告与改动作为输入新建 change，并重过 Phase 2 质检与归档门禁。

> **结论先行**：意图预检、追踪链、分布式场景推导与 intent-v2 评测器已实现并通过自动化测试；**没有**真实模型运行、独立评分与改前改后可比较结果，因此**不声称意图识别能力已经提升**。intent-v2 holdout 当前保持 `NOT EVALUATED`。

---

## 1. 已实现并经自动化测试验证

| 能力 | 实现落点 | 自动化证据 |
|------|----------|------------|
| Phase 0 意图理解卡（业务结果 / 角色与流程 / 约束与非目标 / 事实·推断·假设 / 未决决策 / 风险 / 验收与测试维度 / 风险档位+证据） | `templates/clarify.md §0″`、`scripts/new_change.py`、`runtime-skills/{sdd,workflow-conductor}/SKILL.md §1.5`、`WORKFLOW.md` Phase 0 ①′ | `tests/test_intent_preflight.py` 6 项 |
| 轻量 vs 标准/高风险深度自适应 | `templates/clarify.md`、`WORKFLOW.md` Phase 0 ①′、`AGENTS.md`「意图预检与追踪」 | `test_light_intent_card_is_accepted`、`test_high_risk_without_evidence_is_flagged` |
| Agent 推断不得写成用户确认；未知项不得静默关闭 | `scripts/verify.py` `check_intake`（advisory）、`AGENTS.md` | `test_agent_inference_cannot_be_marked_confirmed`、`test_unresolved_decision_must_have_id` |
| 非目标 / 无依据扩展防护 | `scripts/verify.py` `check_intake`、`templates/clarify.md` | `test_non_goal_without_reason_is_flagged` |
| 意图 → 需求映射与架构/任务/测试追踪 | `templates/requirement-trace.md §0`、`scripts/verify.py` `check_trace` | `test_intent_mapping_gap_is_detected`、`test_req_must_trace_back_to_intent`、`test_architecture_link_required_when_selection_exists` |
| 分布式/并发场景推导（重复/乱序/重试幂等/分区/再均衡/多进程/恢复） | `templates/test-strategy.md §4‴`、`scripts/verify.py` `check_fault_derivation` | `test_distributed_signal_requires_section`、`test_distributed_section_rejects_unobservable_assertions`、`test_distributed_section_accepts_observable_rows` |
| 可配置硬失败、分项指标、按类别/风险汇总 | `eval/intent/runner/intent_score.py` | `test_hard_fail_cannot_be_offset_by_human_pass`、`test_metrics_aggregate_by_category_and_risk` |
| 缺模型/缺输出/缺独立性/缺独立评分 ⇒ NOT EVALUATED | `eval/intent/runner/run_blind.py`、`intent_score.py` | `test_no_model_is_not_evaluated`、`test_missing_outputs_are_not_evaluated`、`test_missing_independence_is_not_evaluated` |
| 被测模型输入不读答案键；labels 只由评分器读取 | `intent_dataset.load_inputs` / `load_labels` 分离；`run_blind.py` 只用 `load_inputs` | `test_runner_never_reads_labels`、`test_dry_run_does_not_need_model_and_does_not_print_labels` |
| 未校准 judge 只能辅助，不得独立通过 | `intent_score.calibration_status` / `run_judge` | `test_uncalibrated_judge_is_assistive_only`、`test_calibrated_judge_can_evaluate_but_hard_fail_still_fails` |
| 数据集 schema / 类别覆盖 / dev-holdout 分离 / 冻结输入 hash | `eval/intent/schema/intent-case.schema.json`、`eval/intent/datasets/intent-v2/manifest.json`、`intent_dataset.py` | `tests/test_intent_eval_v2.py` 5 项 DatasetTest |
| 轻量 + 高风险需求在临时目标项目跑通 | `scripts/intent_loop_demo.py` | `tests/test_intent_loop_demo.py`；证据 `docs/testing/evidence/intent-loop/` |

**测试结果**：

```text
python3 -m unittest discover -s tests -p 'test_*.py'
Ran 140 tests in ~4.1s
OK
```

**校验器结果**：

```text
python3 scripts/verify.py all
PASS=18 FAIL=0 SKIP=21
「OpenSpec 产物齐全」: pass
「业务门禁通过」: NOT EVALUATED（无活动 change）
```

> `NOT EVALUATED` 是既有语义：无活动 change 时业务段未评估；CI 不得把它当 pass。不是本次回归。

**Demo 证据**：

- `docs/testing/evidence/intent-loop/README.md`
- `intent-light-{clarify,intake,trace,flow-gate-start}.log`
- `intent-high-{clarify,intake,trace,fault-derivation,flow-gate-start}.log`
- `intent-high-flow-gate-start.log`：`风险档位 = high（计算 high）`、`硬信号命中：concurrency-distributed`、`规则包已加载 ['core','phase-0']`

---

## 2. 已接入真实 `/sdd` 流程，但仍需语义评审

| 接入点 | 变化 | 仍需语义评审之处 |
|--------|------|------------------|
| `runtime-skills/sdd/SKILL.md` §1.5 | 新需求/恢复 change 先产出意图卡，再 grilling | 卡内「用户真正要的业务结果」是否准确；风险是否被低估 |
| `runtime-skills/workflow-conductor/SKILL.md` §1.5 | 同上（主入口别名） | 同上 |
| `WORKFLOW.md` Phase 0 ①′ / ⑤‴ / 自检 / 出口 | 意图卡、分布式场景推导、intake/trace/fault-derivation 记录 | 场景推导是否覆盖真实故障模式；断言是否真正可观察 |
| `AGENTS.md`「意图预检与追踪」 | 谁/何时/落点/来源分离/追问策略/评测诚实 | 追问是否只问会改变结果的问题；假设是否有依据 |
| `templates/qc-report.md` / `review-report.md` | 新增追踪链表 | 缺失/冲突的语义判断与处置是否充分 |
| `templates/requirement-trace.md` / `templates/test-strategy.md` | 意图映射 / §4‴ | 链路上的语义冲突不是机判能覆盖的 |

**机械核是 advisory**：`verify.py intake` / `trace` / `fault-derivation` 只核对形状与可解析关联；`--strict` 才升 FAIL。语义正确性仍由 Phase 2 / Phase 4 裁判给依据。

---

## 3. 需要真实模型运行或人工评分，当前 `NOT EVALUATED`

| 项 | 当前状态 | 原因 |
|----|----------|------|
| intent-v2 holdout（9 例 / 8 类） | `NOT EVALUATED` | 无模型命令/端点、无实际运行 |
| intent-v2 评分 | `NOT EVALUATED` | 无独立评分卡 / 已校准 judge；只有确定性指标时只作诊断 |
| 独立性证据 | 缺失 | 未提供 `run_by ≠ scored_by`、`model_receives_labels=false`、`scorer_reads_labels=true` |
| judge 校准 | 未校准 | 未与人工标注对照；不得作为独立验收结论 |
| 既有 v1 holdout（H01–H07） | `NOT EVALUATED` | 维持原状态；数据集就绪 ≠ 模型通过 |
| 生产配置 13/13、通用配置 13/13 | 历史结果，非本次验收 | 旧报告不能替代新的独立运行；本次不据此声称提升 |

**复现入口**：

```bash
python3 eval/intent/runner/intent_dataset.py check --dataset-dir eval/intent/datasets/intent-v2
INTENT_MODEL_CMD='<model>' INTENT_MODEL_NAME='<name>' \
  python3 eval/intent/runner/run_blind.py --dataset-dir eval/intent/datasets/intent-v2 --split holdout
python3 eval/intent/runner/intent_score.py score \
  --dataset-dir eval/intent/datasets/intent-v2 --split holdout \
  --runs-dir eval/intent/runs/intent-v2/holdout \
  --independence <independence.json> --human-scorecard eval/intent/scorecard-v2.md \
  --out-json <report.json> --out-md <report.md>
```

**当前** `python3 eval/intent/runner/run_blind.py --dataset-dir ... --split holdout` 在未设置模型时输出 `NOT EVALUATED` 并退出 2；这是预期行为。

---

## 4. 数据集覆盖不足，不能据此推导强结论

- intent-v2 为 **8 dev + 9 holdout**，是 **smoke test / 小样本**，不具统计代表性。
- 8 个类别均有覆盖（clear-direct / ambiguous / implied-rule / repo-fact / solution-selection / high-risk / distributed / scope-boundary），但每类仅 1–2 例。
- holdout 输入已冻结（manifest `input_sha256`），但 **labels 仍为 draft**，等待人工评审；`scorecard-v2.md` 为空表。
- **H01–H07 复用 v1 holdout 的需求文本**（新文件、新标签），不是全新盲样；H08–H09 为新例。旧 v1 文件字节未改，但不能把 H01–H07 描述为「未见过的数据」。
- 没有生产流量基线、没有改前/改后同模型对照、没有跨模型比较；**不得**据此声称能力提升。
- 确定性 rubric 只是低频锚点匹配，语义有效性有限；它不能替代人工/已校准 judge。
- 现有 v1 blind/legacy 结果属于历史 prompt 版本，不能直接作为本次候选版本的对照。

---

## 5. 修改文件清单

**规则/执行/词汇表（revision_set，已同步副本）**

- `AGENTS.md` — 新增「意图预检与追踪」；Phase 0 路由加意图预检
- `WORKFLOW.md` — Phase 0 ①′ / ⑤‴、产出、自检、出口；Phase 2 追踪链核对；Phase 4 Spec 轴追踪链
- `docs/glossary.md` — 意图预检 / 意图理解卡 / 意图→需求映射 / 分布式场景推导；NOT EVALUATED 评测纪律

**运行时前台（派生副本，revision `ef98f3e67392`）**

- `runtime-skills/sdd/SKILL.md`、`runtime-skills/workflow-conductor/SKILL.md`

**模板**

- `templates/clarify.md` — §0″ 意图理解卡 + 提问记录
- `templates/requirement-trace.md` — §0 意图→需求映射
- `templates/test-strategy.md` — §4‴ 分布式/并发场景推导
- `templates/requirements-decomposition.md` — §8 增加意图维度
- `templates/qc-report.md` / `templates/review-report.md` — 追踪链核对

**校验器 / 脚手架**

- `scripts/verify.py` — `check_intake` 意图卡；`check_trace` 意图映射与架构链接；`check_fault_derivation` §4‴
- `scripts/new_change.py` — 脚手架加入意图卡、REQ、意图映射
- `scripts/intent_loop_demo.py` — 新 demo

**评测**

- `eval/intent/schema/intent-case.schema.json` — 新 schema
- `eval/intent/datasets/intent-v2/**` — manifest、8 dev、9 holdout、labels、README
- `eval/intent/prompts/intent-preflight-v2.md` — 提示词 v2
- `eval/intent/runner/intent_dataset.py` — 数据集/隔离检查
- `eval/intent/runner/run_blind.py` — v2 运行、端点、逐案例状态、metadata
- `eval/intent/runner/intent_score.py` — 独立评分、硬失败、分项指标、类别/风险汇总、judge 校准、compare
- `eval/intent/scorecard-v2.md` — `NOT EVALUATED` 空表
- `eval/intent/report.md` / `eval/intent/scorecard.md` — 标注 v1 历史结果不代表 intent-v2
- `eval/intent/README.md` — v2 用法与诚实纪律
- `.openspec-ci.json` — `intent-v2-dataset` / `intent-v2-no-model` / `intent-loop-demo`

**报告与证据**

- `docs/testing/acceptance-report-intent-loop.md` — 本报告
- `docs/testing/evidence/intent-loop/**` — demo 日志与 README

**测试**

- `tests/test_intent_preflight.py` — 13 项
- `tests/test_intent_eval_v2.py` — 22 项
- `tests/test_intent_loop_demo.py` — 1 项

---

## 6. 运行命令与结果（摘要）

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
# Ran 137 tests ... OK

python3 scripts/verify.py all
# PASS=18 FAIL=0 SKIP=21；OpenSpec 产物齐全 pass；业务门禁 NOT EVALUATED（无活动 change）

python3 scripts/verify.py revision   # PASS，revision=ef98f3e67392
python3 scripts/verify.py copies     # PASS，两份副本逐字节一致
python3 scripts/verify.py pinned-skills  # PASS

python3 eval/intent/runner/intent_dataset.py check --dataset-dir eval/intent/datasets/intent-v2
# PASS（8 dev / 9 holdout；既有 B01–B13 字节未变）

python3 scripts/intent_loop_demo.py
# PASS：9 项检查退出码 0；证据 docs/testing/evidence/intent-loop/

python3 scripts/ci_check.py --config .openspec-ci.json
# RESULT=NOT EVALUATED exit=2
# 原因：无活动 change ⇒ verify-all 业务段 NOT EVALUATED；intent-holdout-model / intent-v2-no-model 按允许策略保留 NOT EVALUATED
```

---

## 7. 剩余限制

1. **没有真实模型运行**：intent-v2 的语义结论为空；`scorecard-v2.md` 保持 `NOT EVALUATED`。
2. **没有独立评分与独立性证据**：`intent_score.py` 在缺 `independence.json` 时强制 `NOT EVALUATED`；这是设计，不是缺陷。
3. **没有人工校准的 judge**：未校准 judge 只标 `assistive_uncalibrated`。
4. **标签未人工评审**：holdout labels 为 `draft`；人工评审前不能作为验收基准。
5. **小样本**：9 个 holdout 案例不能支撑统计结论；只能作为 smoke test。
6. **确定性 rubric 的语义上限**：锚点匹配会漏掉同义表达，也可能被关键词命中；它只用于诊断与硬失败预筛，不能替代人工语义评分。
7. **`verify.py all` 在无活动 change 时业务段 `NOT EVALUATED`**：既有语义；本次未改变。CI 不得把退出 2 当 pass。
8. **运行时副本已同步到用户作用域**（`~/.zcode`、`~/.cursor`、`~/.agents`）：这是规则集变更的派生副本同步；若用户不希望本地安装被更新，可回滚这些副本，仓库内规则集不受影响。

---

## 8. 结论

- **可以声称**：意图预检、追踪链、分布式场景推导与 intent-v2 评测器已实现；140 项自动化测试通过；轻量/高风险两条 demo 在临时目标项目跑通；机械校验器与运行时副本同步通过。
- **不可以声称**：意图识别能力已经提升。缺少独立模型运行、有效评分、独立性证据与改前/改后可比结果；intent-v2 仍为 `NOT EVALUATED`。
- 下一步（需真实模型与人工评分）：提供 `INTENT_MODEL_CMD`/端点、独立 `independence.json`、人工 `scorecard-v2.md`（或已校准 judge），先跑 holdout 再跑 dev，最后用 `intent_score.py compare` 对照基线/候选。
