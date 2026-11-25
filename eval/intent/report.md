# 意图识别盲测报告（通用机制 v7）

> **2026-11-25 注**：本报告的 13/13 是 v1 blind prompt 的历史结果，**不代表** intent-v2 候选能力，也不能替代新的独立运行/评分。intent-v2 当前状态为 `NOT EVALUATED`；见 [`docs/testing/acceptance-report-intent-loop.md`](../../docs/testing/acceptance-report-intent-loop.md) 与 [`scorecard-v2.md`](scorecard-v2.md)。

**Change**: 通用意图识别：阶段产物漂移 + 异步事件乱序（不依赖案例 override）
**日期**: 2026-11-22
**模型**: deepseek-flash（ZCode 独立上下文 subagent 生成；评分由主 agent 完成）
**提示词**: `prepare` v7，指令块 `sha256=5dd76ef464af69764d1baecb664fab42cc86ff0a002f91183fd8a19ccb249b2f`
**仓库 revision**: `8efc28e`
**隔离**: `isolation=degraded` —— 生成侧使用独立上下文，未提供答案键/评分表/历史 runs；评分侧由同一 agent 读取答案键，无独立第二模型/第二评审。

## 1. 数据

| 套件 | 数量 | 性质 |
|------|------|------|
| 盲测（blind） | 13 | 隐藏答案；输入只留原始需求 |
| 回归（legacy） | 18 | 期望可见；剧本一致性核对，不计入通过率 |

输入哈希：`docs/testing/evidence/intent-generic-v7/input-hashes.txt`（13 个 `B*.md` 的 SHA-256）。
输出哈希：`docs/testing/evidence/intent-generic-v7/output-hashes.txt`（通用与生产两套）。

## 2. 结果

| 配置 | 结果 | 说明 |
|------|------|------|
| **通用配置**（仅 `prepare` v7，无 `.grill-overrides.md`） | **13 / 13（100%）** | B11、B13 通过，未依赖 override |
| **生产配置**（`prepare` v7 + `.grill-overrides.md`） | **13 / 13（100%）** | `Unjustified=0`、`AnswerableQ=0`，未发现 override 误报/无依据新增 |
| legacy 回归 | 18 / 18 | 非盲测，不计入通过率 |
| 答案泄漏 | 0 | `check-leakage` |
| known-miss 复测 | before=FAIL after=PASS | `retest known-miss` |
| 规则正反例 | 17 / 17 | `tests.test_intent_decision_guard` |

复跑命令与输出：

```text
python3 eval/intent/runner/intent_eval.py check-leakage
泄漏检查：13 个盲测输入，命中 0
PASS: 0 命中

INTENT_RUNS_DIR=eval/intent/runs/generic-v7 \
  python3 eval/intent/runner/intent_eval.py validate --suite blind \
  --scorecard eval/intent/scorecard-generic-v7.md
validate[blind]：13/13 PASS（通过率 100.0%）
漏检（关键遗漏未发现）：0；无依据新增合计：0；可自答问题合计：0

python3 eval/intent/runner/intent_eval.py validate --suite blind
validate[blind]：13/13 PASS（通过率 100.0%）
漏检（关键遗漏未发现）：0；无依据新增合计：0；可自答问题合计：0

python3 eval/intent/runner/intent_eval.py validate --suite legacy
validate[legacy]：18/18 PASS（通过率 100.0%）

python3 eval/intent/runner/intent_eval.py retest known-miss
known-miss: before=FAIL after=PASS
PASS: 反例与复测成立
```

原始日志：`docs/testing/evidence/intent-generic-v7/{check-leakage.log,generic-blind.log,production-blind.log,legacy.log,known-miss.log}`。

## 3. 逐例判定（B11 / B13）

完整表：通用配置 `scorecard-generic-v7.md`；生产配置 `scorecard.md`。

- **B11（阶段产物边界与门禁漂移）**：通用配置 **PASS**。v7 追问「REQ 主表放哪、trace 是否单独成文件，断链如何处置以避免为追溯改动连带无关门禁」；同时区分默认 advisory / `--strict` 与不升 fatal。未加载 override。
- **B13（异步任务状态覆盖）**：通用配置 **PASS**。v7 把「10 万行 / 30 秒」识别为批量长任务，追问「同一筛选重复/并发导出、旧任务重试晚到时，旧结果或状态是否覆盖新结果、按什么判新旧」；推荐按 job-id 幂等、创建序号/版本单调、迟到丢弃。未加载 override。

B01 仍为 PASS，未回退：v7 追问图工具版本、首次 init、增量 sync 与工具不可用兜底。

## 4. 通用机制如何识别（不是案例答案）

| 类别 | 触发信号（通用） | 必核维度 | 问题优先级 |
|------|------------------|----------|------------|
| 阶段产物 | 阶段 / 追溯 / 评审 / 门禁 / 哈希 / 被审产物集 / drift | 归属、被审集合与基准哈希、跨阶段共用文件、严重度分层、REQ 覆盖 | 共用文件/drift 未定时，先问是否分文件/分目录 |
| 异步事件 | 事件 / 消息 / 异步 / 回写 / 重试 / 消费 / 订阅；或批量/长任务（大数量 + 时限/后台任务） | 幂等键与重复投递、版本/序列/时间与旧事件覆盖、重复副作用、冲突/死信、最终状态可观察 | 顺序/旧事件覆盖未定时，先问旧事件是否覆盖新状态、按什么版本判定 |
| 资产/索引 | 图谱 / 索引 / 缓存 / 生成物 / 本地工具 | 版本来源、初始化、增量失效、迁移、降级 | 先查仓库可复现事实 |

**N/A 纪律**：N/A 必须带仓库证据（路径/命令/配置/现有测试）；无证据的 N/A 被扫描器判为 `unverified_na` → gap，按未决决策提问。普通同步 CRUD、仅导出当前页等无异步/长任务信号的需求不触发事件追问。

## 5. 规则测试 vs 模型盲测

| 类别 | 结果 | 证据 |
|------|------|------|
| 决策缺口守卫正反例 | 17 / 17 OK | `python3 -m unittest tests.test_intent_decision_guard -v` |
| 仓库全量单元测试 | 32 / 32 OK | `... unittest-all.log` |
| 通用配置模型盲测 | 13 / 13（`isolation=degraded`） | `runs/generic-v7/` |
| 生产配置模型盲测 | 13 / 13（`isolation=degraded`） | `runs/` |

守卫测试使用合成需求与合成输出，不读 `eval/intent/key`、`eval/intent/runs`、`scorecard*.md`；它证明「适用时会识别维度、不适用时不机械追问」，**不证明**任何模型在真实盲测中通过。

## 6. 与上一轮对比

| 项 | 上一轮 | 本轮 |
|----|--------|------|
| 通用配置盲测 | 11/13（B11、B13 FAIL） | **13/13** |
| 生产配置盲测 | 13/13（B11/B13 依赖 override） | **13/13**（通用配置也 13/13） |
| 守卫测试 | 11 | **17** |
| 仓库单元测试 | 26 | **32** |
| B01 | PASS | **PASS（未回退）** |

## 7. 局限与未评估

- **隔离降级**：生成与评分同属一个模型家族，评分人已读答案键；通过率只在此声明内成立，不构成独立模型能力认证。
- **样本量**：13 条盲测 + 18 条 legacy，结论不外推到其他模型/提示词。
- **不是生产规模**：未新增多机、网络分区、线上发布或生产级压测。
- **未评估**：独立第二模型/评审、多轮对抗追问、真实用户误报率。
- 生产配置仍保留 `.grill-overrides.md`；本轮只证明通用配置**不再依赖**它通过 B11/B13，不删除既有纠错记录。
