# 验收报告：通用意图识别（阶段漂移 + 异步事件乱序）

**日期**: 2026-11-22
**基线**: `master` @ `779808b`
**实现提交**: `8efc28e`
**范围**: 只修意图识别通用机制与测试；不新增生产规模、多机、网络分区、线上发布或其他强制门禁。未改 `verify.py`/`selftest` 的既有检查。

---

## 1. 结论

| 配置 | 结果 | 是否依赖 override |
|------|------|------------------|
| **通用配置**（仅通用提示词） | **13 / 13 PASS**，泄漏 0 | **否** |
| **生产配置**（通用提示词 + `.grill-overrides.md`） | **13 / 13 PASS**，`Unjustified=0`、`AnswerableQ=0` | 是（但 B11/B13 通用配置已通过，非必需） |
| legacy 回归 | 18 / 18（非盲测） | — |
| 规则正反例 | 17 / 17 | — |
| 仓库全量单元测试 | 32 / 32 | — |
| `verify.py all` | PASS=18 FAIL=0 SKIP=21，EXIT 2；业务门禁 NOT EVALUATED | 未放宽 |

B01 保持 PASS，未回退。

---

## 2. 修改文件及目的

| 文件 | 目的 |
|------|------|
| `templates/intent-decision-gap.md` | 新增异步事件/批量长任务维度；阶段类增加「共用文件 → 无关门禁 drift」纪律；N/A 必须带仓库证据；问题优先级 |
| `eval/intent/runner/decision_gap_guard.py` | 新增 `EVENT_DIMENSIONS` 与事件/批量长任务触发；新增「无证据 N/A」审计；阶段类 N/A 按自身 label/id 匹配，避免跨维度误判 |
| `eval/intent/runner/intent_eval.py` | `prepare` 注入事件维度、N/A 证据纪律、问题优先级；支持 `INTENT_RUNS_DIR` 以分别验收通用/生产配置 |
| `tests/test_intent_decision_guard.py` | 正反例扩到 17 条：阶段污染无证据、阶段职责清晰、异步事件乱序、同步 CRUD、普通导出、仓库可答 N/A |
| `eval/intent/README.md` | 记录两套配置验收方式与新维度 |
| `eval/intent/runs/generic-v7/` | 通用配置 13 条原始输出 + manifest |
| `eval/intent/runs/` | 生产配置 13 条原始输出 + manifest |
| `eval/intent/scorecard-generic-v7.md` | 通用配置逐例评分 |
| `eval/intent/scorecard.md` | 生产配置逐例评分，标注通用配置亦通过 |
| `docs/testing/evidence/intent-generic-v7/` | 两套盲测/泄漏/legacy/known-miss/全量测试原始日志与输入、输出哈希 |
| `eval/intent/report.md` | 本轮盲测汇总 |

未修改：`verify.py` 检查、`selftest` 样本、盲测 expected result、答案键、归档 change 证据。

---

## 3. 实际命令与结果

| # | 命令 | 退出码 | 结果 |
|---|------|--------|------|
| 1 | `python3 eval/intent/runner/intent_eval.py check-leakage` | 0 | 13 个输入，命中 0 |
| 2 | `INTENT_RUNS_DIR=eval/intent/runs/generic-v7 python3 eval/intent/runner/intent_eval.py validate --suite blind --scorecard eval/intent/scorecard-generic-v7.md` | 0 | **13/13 PASS**，漏检 0，无依据 0，可自答 0 |
| 3 | `python3 eval/intent/runner/intent_eval.py validate --suite blind` | 0 | **13/13 PASS**，同上 |
| 4 | `python3 eval/intent/runner/intent_eval.py validate --suite legacy` | 0 | 18/18 PASS |
| 5 | `python3 eval/intent/runner/intent_eval.py retest known-miss` | 0 | before=FAIL after=PASS |
| 6 | `python3 -m unittest tests.test_intent_decision_guard -v` | 0 | 17/17 OK |
| 7 | `python3 -m unittest discover -s tests -v` | 0 | 32/32 OK |
| 8 | `python3 scripts/verify.py all` | **2** | PASS=18 FAIL=0 SKIP=21；业务门禁 NOT EVALUATED |
| 9 | `python3 scripts/verify.py selftest` | 0 | 既有坏样本断言全部抓住 |

原始日志：`docs/testing/evidence/intent-generic-v7/`。
提示词哈希：`5dd76ef464af69764d1baecb664fab42cc86ff0a002f91183fd8a19ccb249b2f`。
输入哈希：`input-hashes.txt`；输出哈希：`output-hashes.txt`。

---

## 4. 通用机制落点

### 4.1 阶段产物 / 门禁漂移

- 触发：阶段、追溯、评审、门禁、哈希、被审产物集、drift。
- 必核：产物归属与消费阶段；是否进某门禁被审产物集/基准哈希；是否与其它阶段证据共用文件；严重度（risk / 未决 decision / fatal）；REQ 覆盖。
- **无证据 N/A 判 gap**：例如「跨阶段污染=N/A（大概分开了）」不带路径/命令/配置证据 → `unverified_na`，按未决决策提问。
- 问题优先级：共用文件/drift 未定时，先问是否分文件/分目录，而不是先问严重度或默认 strict。

### 4.2 异步事件 / 批量长任务

- 触发：事件、消息、异步、回写、重投、重试、消费、订阅、幂等、乱序、旧事件；或批量/长任务（大数量 + 时限/后台任务）。
- 不触发：普通同步 CRUD、仅「导出当前页」。
- 必核：幂等键与重复投递；版本/序列/时间与旧事件覆盖；重复处理副作用；冲突/重试/死信；最终状态可观察验收。
- 问题优先级：顺序/旧事件覆盖未定时，先问旧事件/迟到事件是否覆盖新状态、按什么版本判定。

### 4.3 不改案例 expected

B11/B13 的 expected result、答案键、评分标准均未修改；没有把案例原句或答案写进模板/提示词。守卫测试使用独立合成案例（内容发布、对账单、客户表单等），不读答案键/评分表/runs。

---

## 5. PASS / FAIL / SKIP / NOT EVALUATED

| 类别 | 结果 |
|------|------|
| PASS | 通用盲测 13；生产盲测 13；legacy 18；守卫 17；全仓 unittest 32；`verify.py all` 产物段 18 |
| FAIL | 0（本次执行范围） |
| SKIP | `verify.py all` 21 项（无活动 change）；**不计为 PASS** |
| NOT EVALUATED | 业务门禁（0 项适用）；独立第二模型/独立评审；多轮对抗追问；真实用户误报率；生产规模/多机/网络分区/线上发布（本轮范围外） |

---

## 6. 剩余风险

1. **isolation=degraded**：生成与评分同属一个模型家族，评分人已读答案键；13/13 不是独立模型能力认证。
2. **样本量**：13 条盲测 + 18 条 legacy，结论不外推。
3. **override 仍保留**：生产配置仍加载 `.grill-overrides.md`；本轮证明通用配置不再依赖它通过 B11/B13，但不删除既有纠错记录。
4. **未评估**：独立模型/评审、多轮对抗、真实误报率、生产规模/故障注入。
5. **规则测试不冒充模型盲测**：17/17 单测只证明守卫逻辑；13/13 是模型 run + 人工评分（degraded）。

---

## 7. 复核入口

```bash
python3 eval/intent/runner/intent_eval.py check-leakage
INTENT_RUNS_DIR=eval/intent/runs/generic-v7 \
  python3 eval/intent/runner/intent_eval.py validate --suite blind \
  --scorecard eval/intent/scorecard-generic-v7.md
python3 eval/intent/runner/intent_eval.py validate --suite blind
python3 eval/intent/runner/intent_eval.py validate --suite legacy
python3 eval/intent/runner/intent_eval.py retest known-miss
python3 -m unittest tests.test_intent_decision_guard -v
python3 -m unittest discover -s tests -v
python3 scripts/verify.py all
```
