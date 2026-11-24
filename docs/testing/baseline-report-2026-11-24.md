# 基线报告（2026-11-24）

**仓库**：`openspec-workflow`
**分支 / HEAD**：`master` / `3257f5a1948ca81a3e36b83bdbe1525f8a84276c`
**工作区**：开始时 clean；本次改动未提交（用户未要求 commit）
**环境**：macOS darwin 25.5.0 arm64；Python 3.13.13；Java 21.0.11；Maven 3.9.16；
**无** Docker、**无** pytest、**无** tiktoken；GitHub Actions runner 未在本机执行。

本报告区分四类事实：**本次真实运行**、**仓库归档的历史结果**、**未评估**、**本次补上的能力**。

---

## 1. 本次真实运行（Wave 0 基线）

| # | 命令 | 退出码 | 结果摘要 |
|---|------|--------|----------|
| 1 | `python3 scripts/verify.py all` | **2** | `PASS=18 FAIL=0 SKIP=21`；「OpenSpec 产物齐全」= pass；「业务门禁通过」= NOT EVALUATED（0 项适用；21 SKIP，因无活动 change） |
| 2 | `python3 scripts/verify.py selftest` | **0** | 全部坏样本被抓（含 summary 空组、coverage N/A、fault-derivation 等） |
| 3 | `python3 -m unittest discover -s tests -p 'test_*.py'` | **0** | `Ran 97 tests … OK`（基线 32 + 新增 65） |
| 4 | `cd examples/order_export && python3 -m unittest discover -s tests …` | **0** | `Ran 20 tests … OK`（含 100k 行 P95 < 30s） |
| 5 | `intent_eval.py check-leakage` | **0** | 13 个盲测输入，命中 0 |
| 6 | `intent_eval.py validate --suite blind` | **0** | 13/13 PASS；漏检 0；无依据新增 0；可自答 0 |
| 7 | `intent_eval.py validate --suite legacy` | **0** | 18/18 PASS |
| 8 | `intent_eval.py stats --suite all` | **0** | 31/31 PASS |
| 9 | `intent_eval.py retest known-miss` | **0** | before=FAIL after=PASS |
| 10 | `python3 scripts/dogfood-order-export-mutation.py` | **0** | 定向变异被抓住（指定用例变红） |
| 11 | `python3 scripts/mutation-verify-summary.py` | **0** | 空组→pass 变异被 selftest 抓住 |
| 12 | `bash scripts/java-kafka-local.sh` | **0** | 6 个测试类共 13 项，Failures/Errors/Skipped 均 0（重复投递/乱序/双实例/重平衡/重启/回滚） |
| 13 | `python3 scripts/ext_selftest.py` | **0** | risk-profile / task-graph / rules-packs 自证全 PASS |
| 14 | `python3 scripts/doctor.py` | **0** | Python/git/文件/revision/挂载全 PASS；`tiktoken`、`docker` 未评估（可选） |
| 15 | `python3 scripts/ci_check.py --config .openspec-ci.json` | **2** | 12 项 PASS；`verify-all`、`intent-holdout-model`、`collab-harness` = NOT EVALUATED（预期，见下） |
| 16 | `python3 scripts/rules_pack.py verify` | **0** | 锚点/文件/技能/专家/门禁/核心不变量/无重复节/体积下降全 PASS |
| 17 | `python3 scripts/risk_profile.py selftest` | **0** | 10 个正反例（light/standard/high、硬信号、未知证据、占位证据、影响面超限） |
| 18 | `python3 scripts/task_graph.py selftest` | **0** | 8 个正反例（环、ready、写集冲突、伪并行、隔离/串行混跑、只读写集、状态链） |
| 19 | `task_graph.py validate --stage done`（`docs/testing/evidence/task-graph-demo/`） | **0** | 单任务完成态 + 双轴评审 + handoff + 证据全通过 |
| 20 | `task_graph.py handoff --file …/handoff.md` | **0** | 七节齐全、未决/阻塞已声明、含 exit=0 |
| 21 | `holdout_eval.py check` | **0** | 7 案例 / 7 类别；B01–B13 与答案键字节未变 |
| 22 | `holdout_eval.py status` | **2** | NOT EVALUATED（无模型运行记录） |
| 23 | `collab_eval.py check` | **2** | NOT EVALUATED（未做单/多 Agent 对照实验） |
| 24 | `risk_profile.py check --stage done`（demo） | **0** | G0–G4 完成态 PASS |
| 25 | `risk_profile.py check --stage archived`（demo） | **0 / 1** | 缺 G5 ⇒ FAIL；补 G5 ⇒ PASS |
| 26 | 业务仓 `workflow-verify`（临时 root） | **2** | 在工作流仓自身跑 verify；不要求业务仓带工作流脚本 |
| 27 | 通用配置 blind（`INTENT_RUNS_DIR=…/generic-v7` + 通用 scorecard） | **0** | 13/13 PASS；漏检/无依据/可自答均 0 |

**`verify-all` 为 2 的解释**：`openspec/changes/` 下只有 `archive/`，没有活动 change ⇒ 业务组
无适用检查，按仓库既有纪律报 NOT EVALUATED，**不是**失败，也**不得**当 pass。
`ci_check` 因此整体为 2；这是"未评估"而不是"通过"。

---

## 2. 仓库归档的历史结果（未全部重跑）

这些是仓库既有证据，本次只复跑了与本次改动直接相关的部分，其余按历史记录引用、**不冒充本次运行**：

| 历史材料 | 本次处理 |
|----------|----------|
| `eval/intent/report.md`、`scorecard.md`、`scorecard-generic-v7.md` | 重跑 blind/legacy/stats/leakage/known-miss，结果与 13/13、18/18 一致 |
| `docs/testing/acceptance-report-generic-intent.md` | 未逐节重跑；只复跑其 runner 判据 |
| `docs/testing/acceptance-report-post-fix.md` | 未逐节重跑 |
| `openspec/changes/archive/**` 的 review / acceptance 报告 | 未重跑；作为历史引用 |
| `docs/testing/evidence/**` Java/CodeGraph/变异证据 | Java 测试本次重跑；CodeGraph 相关未重跑 |

---

## 3. 因环境 / 资源未评估（NOT EVALUATED）

| 项 | 原因 | 影响 |
|----|------|------|
| 新增 holdout H01–H07 的模型运行与评分 | 未执行模型盲测（数据集已就绪） | 只能报"数据集完整性 PASS / 模型效果 NOT EVALUATED" |
| 单 Agent vs 多 Agent 对照实验 | 已跑 1 次探索性（3 组小工具任务） | 隐藏测试均通过；multi 更慢、token 约 2.5 倍，无质量收益；未重复 ⇒ exploratory；cost 无定价 ⇒ NE |
| GitHub Actions 实跑 | 本机无 GitHub runner | 只验证本地等价命令与 YAML 结构 |
| Docker / 网络分区 / 多机故障 | 无 Docker；仓库自身也声明不在必选范围 | Java 组只覆盖进程内/嵌入式 Kafka 场景 |
| 独立第三方评审 | 无外部评审资源 | 所有结论 `isolation=degraded` |
| 真实 tokenizer | 未安装 tiktoken | 规则包 token 为近似值 `approx:cjk+ascii/4` |
| 运行时副本同步后的效果 | 未获用户显式授权 | 扩展能力当前"运行时不生效（死文档状态）"，详见 `docs/ext/README.md` |

---

## 4. 本次补上的能力（改动前缺失）

| 能力 | 改动前 | 本次落点 |
|------|--------|----------|
| 轻量/标准/高风险流程 | 只有单一流程；无风险档位 | `openspec/ext/risk-profiles.json`、`templates/risk-profile.md`、`scripts/risk_profile.py`、3 个持久示例、10 个 selftest 案例 |
| 阶段化规则加载 + 负担量化 | 三份文档全量加载；无测量 | `openspec/ext/rule-packs.json`、`scripts/rules_pack.py`、`docs/testing/rule-pack-burden.json` |
| 关键行为机械约束 | 多数靠"记得做" | `docs/ext/mechanical-constraints.md` 12 项对照 + task_graph/risk_profile 判据 |
| 多 Agent 任务拆分 | 只有契约 ticket 字段，无 DAG/写集/并行约束 | `openspec/ext/task-graph.schema.json`、`scripts/task_graph.py`、`scripts/worktree_iso.sh`、模板 |
| 安装/诊断 | 只有安装脚本；无诊断 | `scripts/doctor.py`（只读 + 预览） |
| CI/PR 入口 | 无 CI 文件；状态只有 0/1/2 | `scripts/ci_check.py`、`.github/workflows/openspec-verify.yml`、`.openspec-ci.json` |
| 新 holdout + 指标 | 只有 B01–B13 | `eval/intent/holdout/`（7 例）、`holdout-answer-key.json`、`regression-baseline.json`、`holdout_eval.py` |
| 单/多 Agent 对照 | 无 | `eval/collaboration/`（harness + NOT EVALUATED 记录） |

---

## 5. 每波结束后的更新

- Wave 1 后：`risk_profile.py selftest` 10/10；`rules_pack.py verify` PASS；
  负担数据 full 52,409 → Phase 包 18,480–32,488（近似 token，−38.0%～−64.7%）。
- Wave 2 后：`task_graph.py selftest` 8/8；`task-graph-demo` 完成态 PASS；handoff PASS。
- Wave 3 后：`doctor.py` PASS；`ci_check.py` 13 PASS / 2 NOT EVALUATED / 0 FAIL。
- Wave 4 后：holdout 数据集完整性 PASS（7 案例 / 7 类别）；模型运行与对照实验 NOT EVALUATED。

- 第二轮（缺陷审计）后：修复 G5 归档前置、archived 分支、doctor 未授权判定、CI optional FAIL、
  CI strict 误加 selftest、业务仓 `workflow-verify`、worktree 前缀、隔离/串行混跑、单任务整体审查、
  风险证据正则、workpad 门禁表定位、holdout manifest、指标分母等；测试 97 项，CI 13 PASS/2 NE/0 FAIL。
- 第三轮（验收失败修复）：`Result` 状态改为单调升级（FAIL > NOT EVALUATED > SKIP > PASS）；
  stale 副本 + 宿主未安装 ⇒ `NOT EVALUATED`，不再被 `SKIP` 覆盖。
- 第四轮（入口接线）：`flow_gate` 接入 `/sdd`；`targetctl` 目标仓 init/upgrade；
  `new_change` 脚手架；临时目标仓 E2E 跑通轻量与两任务隔离汇合；测试 97 项；
  盲测与单/多 Agent 效果对比仍为 NOT EVALUATED。见
  [`acceptance-report-flow-integration.md`](acceptance-report-flow-integration.md)。

最终验收结论见 [`acceptance-report-capability-uplift.md`](acceptance-report-capability-uplift.md)。
