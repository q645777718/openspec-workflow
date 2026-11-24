# 验收报告：工作流能力提升（风险档位 / 规则包 / 多 Agent / CI / 评测）

**基线**：`master@3257f5a`（开始时 clean）
**日期**：2026-11-24
**结论（先给 TLDR）**：

> **Wave 1–3 的代码能力：本地通过**（可复跑入口 + 单测/自证 + 演示证据）。
> **Wave 4 的代码与 harness：通过**；**新增 holdout 的模型运行与单/多 Agent 对照：NOT EVALUATED**。
> **运行时集成：未完成**（未获用户对用户作用域副本的显式授权，扩展入口未接进 `/sdd` 运行时）。
> 因此**不得**表述为"完整能力通过"；准确表述是"代码层交付、模型评测与运行时集成未评估"。

---

## 1. 最终验收标准逐条对照

| # | 标准 | 状态 | 证据 |
|---|------|------|------|
| 1 | 轻/标/高三档有可执行判定与正反例；轻量不削弱安全与正确性门禁 | **本地通过** | `risk_profile.py selftest` 10/10；done/archived 端到端 demo；3 个持久示例；硬信号拦截；轻量必需测试证据与正/负样本；G0–G4 完成态、G5 仅归档态 |
| 2 | 阶段化规则加载可运行，核心/阶段包过完整性检查，有负担数据 | **本地通过** | `rules_pack.py verify`：锚点/文件/技能/专家/门禁/核心不变量/无重复节/体积下降全 PASS；`docs/testing/rule-pack-burden.json` |
| 3 | 子任务含结构化输入/输出/验收/依赖/写集/状态；DAG 与写集冲突可运行 | **本地通过** | `task-graph.schema.json`；`task_graph.py selftest` 8/8；`test_workflow_ext` 53 项 + 入口集成 19 项含 DAG/写集/状态链 |
| 4 | 三种协作模式、隔离工作区、集成复审有可执行步骤；宿主不足正确降级 | **本地通过** | `worktree_iso.sh` 端到端 create→check→clean；越界修改被抓；伪并行 FAIL；`integration_review` 形状 |
| 5 | 任务级规格/质量审查与最终整体审查有证据格式与自动化边界 | **本地通过** | `templates/task-review.md`、`templates/handoff.md`、完成态 demo PASS；`docs/ext/mechanical-constraints.md` 写明边界 |
| 6 | 安装/诊断与 CI/PR 有本地可复跑入口；未支持宿主/依赖如实列出 | **部分通过** | `doctor.py` PASS；`ci_check.py` 13 PASS / 0 FAIL / 2 NOT EVALUATED；业务仓用 `workflow-verify` 不依赖业务仓带工作流脚本；GitHub runner 未实跑；运行时副本已窄同步（revision/pinned/安装副本 flow_gate 通过） |
| 7 | 评测报告区分自动规则/模型运行/独立评审/探索性实验 | **通过（以未评估呈现）** | holdout 数据集完整性 PASS；模型运行 NOT EVALUATED；`isolation=degraded`；对照实验 NOT EVALUATED |
| 8 | `verify.py all`、`selftest`、全部现有与新增测试均运行；失败/跳过/未评估分别报告 | **通过** | 见 §3；`verify all` 18 PASS/0 FAIL/21 SKIP（退出 2）；selftest 0；单测 104/20；新测试 72 |
| 9 | 不把生产规模/多机分区/真实发布作为强制条件 | **通过** | 未引入 Docker/集群；Java 仅嵌入式 Kafka；未发布 |
| 10 | 资源不足无法完成 Wave 4 时，代码可验收但结论须注明未评估 | **通过** | 本条即按此执行：Wave 4 模型评测与对照均 NOT EVALUATED |

**总体**：第 6 项为部分通过（本地入口通过、GitHub 实跑与运行时同步未完成）；Wave 4 模型评测为
NOT EVALUATED。按第 10 条，代码可验收，但**最终结论不得写成完整能力通过**。

---

## 2. 各 Wave 改动文件、目的与依赖

### Wave 1：轻重流程 / 规则负担 / 执行约束

| 文件 | 目的 |
|------|------|
| `openspec/ext/risk-profiles.json` | 三档、16 个信号、必需产物/门禁、轻量护栏（机器可读） |
| `templates/risk-profile.md` | 变更内风险档位表（信号/证据/判定/必留项） |
| `scripts/risk_profile.py` | 档位复算、硬信号拦截、产物/门禁/测试证据核对；`selftest` 10 例 |
| `docs/ext/risk-profiles.md` + `docs/ext/examples/*.md` | 规则、正反例、机判/人判边界 |
| `openspec/ext/rule-packs.json` | core + Phase 0–5 锚点/文件/技能/门禁 |
| `scripts/rules_pack.py` | 组装、解析、重复节检测、核心不变量、体积量化 |
| `docs/ext/rule-packs.md` + `docs/testing/rule-pack-burden.json` | 负担数据与口径 |
| `docs/ext/mechanical-constraints.md` | 12 项"记得做"→机判对照 + 边界 |

### Wave 2：多 Agent 任务拆分与协作闭环

| 文件 | 目的 |
|------|------|
| `openspec/ext/task-graph.schema.json` | 任务字段、状态、评审、handoff 的字段声明 |
| `scripts/task_graph.py` | DAG/环、ready 规则、状态日志、写集冲突、三模式、双轴评审、整体审查、handoff |
| `scripts/worktree_iso.sh` | 隔离 worktree 创建/写集检查/清理（默认不删、不推送） |
| `templates/task-graph.json`、`task-review.md`、`handoff.md` | 实例与证据格式 |
| `docs/ext/multi-agent-tasks.md` | 协议、模式、集成流程、对照指标 |
| `docs/testing/evidence/task-graph-demo/` | 完成态 demo（图 + workpad 片段 + 证据 + handoff） |

### Wave 3：安装、升级与 CI

| 文件 | 目的 |
|------|------|
| `scripts/doctor.py` | 只读诊断 + 安装/卸载预览；支持 cursor/zcode，其他 unsupported |
| `scripts/ci_check.py` | PASS/FAIL/SKIP/NOT EVALUATED 统一入口；不把 2 当 pass |
| `.openspec-ci.json` | 本仓库 CI 配置 |
| `.github/workflows/openspec-verify.yml` | GitHub Actions（ubuntu）；本地等价命令 |
| `templates/ci-config.json` | 业务仓配置模板 |
| `docs/ext/install-and-ci.md` | 宿主、退出码、限制 |

### Wave 4：评测

| 文件 | 目的 |
|------|------|
| `eval/intent/holdout/H01–H07.md` | 新 holdout（歧义/风险/选型/跨能力/分布式测试/过度提问/可自答） |
| `eval/intent/key/holdout-answer-key.json` | 答案键与类别（不进入输入） |
| `eval/intent/key/regression-baseline.json` | B01–B13 与既有答案键字节基线 |
| `eval/intent/runner/holdout_eval.py` | 完整性/泄漏/回归/状态/指标（无运行 ⇒ NOT EVALUATED） |
| `eval/intent/scorecard-holdout.md` | 评分表骨架（全部 NOT EVALUATED） |
| `eval/collaboration/results.json` + `runner/collab_eval.py` | 单/多 Agent 对照字段与汇总；当前 NOT EVALUATED |

**依赖**：全部新增脚本只用 Python 标准库；**未引入** LangGraph / Temporal / 新编排运行时；
`tiktoken` 为可选（缺失时使用明确标注的近似法）；`doctor.py` 复用既有 `verify.py` 的哈希/副本函数，
不新增第二套哈希机制。

---

## 3. 实际运行命令、退出码与结果

完整逐条结果见 [`baseline-report-2026-11-24.md`](baseline-report-2026-11-24.md) §1。关键摘要：

| 命令 | 退出码 | 结果 |
|------|--------|------|
| `python3 scripts/verify.py all` | 2 | 18 PASS / 0 FAIL / 21 SKIP；业务组 NOT EVALUATED（无活动 change） |
| `python3 scripts/verify.py selftest` | 0 | 全坏样本被抓 |
| `python3 -m unittest discover -s tests -p 'test_*.py'` | 0 | 104 tests OK（原 32 + 新 72） |
| 订单导出示例 unittest | 0 | 20 tests OK |
| eval leakage / blind（生产）/ blind（通用）/ legacy / stats / known-miss | 0 | 0 命中；13/13；13/13；18/18；31/31；FAIL→PASS |
| 两个变异脚本 | 0 | 均被抓 |
| `bash scripts/java-kafka-local.sh` | 0 | 6 类 / 13 项，全 0 失败 |
| `python3 scripts/ext_selftest.py` | 0 | risk/task/rules 自证 PASS |
| `python3 scripts/doctor.py` | 0 | 必选项全 PASS；tiktoken/docker 未评估 |
| `python3 scripts/ci_check.py --config .openspec-ci.json` | 2 | 13 PASS / 0 FAIL / 2 NOT EVALUATED |
| `task_graph.py validate --stage done`（demo） | 0 | 完成态 + 双轴评审 + handoff + 证据 PASS |
| `risk_profile.py check --stage done/archived`（demo） | 0 / 0 | G0–G4 完成态 PASS；缺 G5 时 archived FAIL，补 G5 后 PASS |
| `worktree_iso.sh create/check/clean`（smoke） | 0 | 创建→无改动检查→清理→删本地分支成功 |
| `worktree_iso.sh check`（故意越界 README） | 1 | `OUT-OF-WRITE-SET: README.md` |
| `holdout_eval.py check` | 0 | 7 案例 / 7 类别；B01–B13 字节未变 |
| `holdout_eval.py status` | 2 | NOT EVALUATED（无模型运行） |
| `collab_eval.py check` | 0 | EXPLORATORY（3 组，1 次） |

---

## 4. PASS / FAIL / SKIP / NOT EVALUATED 清单

### 4.1 核心校验器

- **PASS（18）**：revision、copies、skills、experts、delivery-chain、skill-count、pinned-skills、specs、
  commands、dispatch、test-quality、acceptance-coverage、standards 等（详见 `verify.py all` 输出）。
- **FAIL（0）**。
- **SKIP（21）**：全部与"无活动 change"相关（workpad/reports/scope/architecture/…/intake/trace）。
- **NOT EVALUATED**：业务组（因 21 项 SKIP，0 项适用检查）。

### 4.2 CI（`ci_check.py`）

| 状态 | 检查 |
|------|------|
| PASS（13） | verify-selftest、workflow-unit-tests、ext-selftests、rule-pack-burden、eval-leakage、eval-blind、eval-blind-generic、eval-legacy、eval-known-miss、eval-holdout-dataset、project-tests、java-kafka、collab-harness |
| FAIL（0） | — |
| NOT EVALUATED（2） | verify-all（无活动 change）、intent-holdout-model（无模型运行） |

### 4.3 新增能力自证

- `risk_profile.py selftest`：10/10 PASS。
- `task_graph.py selftest`：8/8 PASS。
- `rules_pack.py verify`：全 PASS。
- `test_workflow_ext`：53 项 + `test_flow_integration` 19 项（含 flow_gate 入口、targetctl 冲突/卸载、基线过期、盲测 NE、/sdd 接线）。

---

## 5. 规则负担变化

| 包 | 行数 | 字符 | tokens（approx） | 相对全量 |
|----|------|------|------------------|----------|
| 全量基线 | 2100 | 99,371 | 52,409 | — |
| core + Phase 0 | 1277 | 55,005 | 27,324 | −47.9% |
| core + Phase 1 | 1650 | 65,773 | 32,488 | −38.0% |
| core + Phase 2 | 921 | 42,664 | 21,996 | −58.0% |
| core + Phase 3 | 1497 | 62,907 | 31,796 | −39.3% |
| core + Phase 4 | 1062 | 44,895 | 22,758 | −56.6% |
| core + Phase 5 | 730 | 35,297 | 18,480 | −64.7% |

**口径**：本机无 `tiktoken`，使用 `approx:cjk+ascii/4`；这是**近似值**，不能用于计费，
只能说明相对负担。体积下降**没有**删除任何门禁：每阶段包仍含本阶段执行节与门禁，
core 含四条铁律/门禁分级/preflight/状态机术语。机器证据：`docs/testing/rule-pack-burden.json`。

---

## 6. 多 Agent 对照数据

**状态：EXPLORATORY（1 次）**。已用 3 组小工具任务跑 single vs multi：隐藏测试均 100%，冲突/返工 0；
multi 更慢、token 约 2.5 倍，无质量收益。cost 无定价 ⇒ NOT EVALUATED；未重复 ⇒ 不能做强结论。已交付：

- 记录结构：`eval/collaboration/results.json`（`status=exploratory` + 3 组实测）；
- 校验/汇总：`eval/collaboration/runner/collab_eval.py`（3 组、single+multi、输入 hash、重复 <2 ⇒ 探索性）；
- 自证：`collab_eval.py selftest` 用合成数据验证汇总，但**合成数据不是实验结果**。

**不得**据此报告"多 Agent 有稳定收益"；若要强结论，需重复 ≥2 次并加入人工独立评审。

---

## 7. 未完成项、资源限制与影响

| 未完成项 | 原因 | 影响 |
|----------|------|------|
| 运行时副本同步（扩展能力在 `/sdd` 生效） | 已窄同步（未跑全量 install，避免删除 1173 项） | sdd/conductor/脚本/规则/模板已更新；`verify.py copies/revision`、`pinned-skills`、安装副本 flow_gate 实测 PASS；备份 `/tmp/openspec-runtime-backup-20261124-224736.tgz` |
| 扩展入口接入 `WORKFLOW.md` 命令表 | 改该文档会使派生 revision 变化，副本未授权同步会导致 `verify revision` FAIL | 入口改由 README/CI 可达；触发条件已登记 |
| 新 holdout 的模型运行与评分 | 未执行模型盲测 | 只能报数据集完整性；不得写通过率 |
| 单/多 Agent 对照实验 | 仅 1 次小任务探索性，未重复 | 小任务结论：保持串行；不能外推到大型任务 |
| GitHub Actions 实跑 | 本机无 runner | 仅本地等价命令与 YAML 结构验证 |
| 真实 tokenizer | 未安装 tiktoken | token 列为近似值 |
| Docker / 多机分区 | 环境无 Docker；也非本任务强制项 | Java 组只覆盖嵌入式 Kafka 场景 |
| 独立第三方评审 | 无外部评审资源 | 所有结论 `isolation=degraded` |

---

## 8. 残余风险 / 已知空白（显式登记）

1. **扩展术语未入 `docs/glossary.md`**：为避免触发规则集 revision 变更，本次未改三份核心文档。
   扩展术语（风险档位/规则包/任务图）只在 `docs/ext/` 定义，未进入核心词汇表。
   **触发条件**：下一次规则变更类 change ⇒ 必须把扩展术语并入词汇表并按规则集重算 revision。
2. **扩展判据未接进执行文档命令表**：同上。**触发条件**同上。
3. **写集冲突判定是保守的**：前缀/glob 字面匹配可能误报；不证明运行期真的不冲突。
4. **风险信号证据真实性不做机判**：脚本只核对"证据非空 + 判定一致"；业务影响仍靠人判。
5. **评审质量不做机判**：只核对 diff 引用、reviewer≠owner、findings 形状与 open P0/P1。
6. **规则包 token 为近似值**：不能用于成本估算。
7. **新 holdout 模型评测未评估；单/多对照仅 1 次探索性**：不得写成已通过或强结论。

---

## 9. 本机复跑方式

```bash
# 核心（与改动前一致，应保持 18/0/21 与退出 2）
python3 scripts/verify.py all
python3 scripts/verify.py selftest

# 全部 Python 测试
python3 -m unittest discover -s tests -p 'test_*.py'
cd examples/order_export && python3 -m unittest discover -s tests -p 'test_*.py'

# 意图评测（现有 B01–B13 + legacy + 新 holdout 数据集）
python3 eval/intent/runner/intent_eval.py check-leakage
python3 eval/intent/runner/intent_eval.py validate --suite blind
python3 eval/intent/runner/intent_eval.py validate --suite legacy
python3 eval/intent/runner/intent_eval.py retest known-miss
python3 eval/intent/runner/holdout_eval.py check
python3 eval/intent/runner/holdout_eval.py status       # 退出 2 = NOT EVALUATED

# 变异
python3 scripts/dogfood-order-export-mutation.py
python3 scripts/mutation-verify-summary.py

# Java / Kafka（可用时）
bash scripts/java-kafka-local.sh

# 扩展能力
python3 scripts/risk_profile.py selftest
python3 scripts/task_graph.py selftest
python3 scripts/rules_pack.py verify
python3 scripts/rules_pack.py measure --json --out docs/testing/rule-pack-burden.json
python3 scripts/ext_selftest.py
python3 scripts/doctor.py
python3 scripts/ci_check.py --config .openspec-ci.json

# 任务图 / 交接 / 隔离工作区
python3 scripts/task_graph.py validate --file docs/testing/evidence/task-graph-demo/task-graph.json \
  --workpad docs/testing/evidence/task-graph-demo/workpad.md --stage done
python3 scripts/task_graph.py handoff --file docs/testing/evidence/task-graph-demo/handoff.md
scripts/worktree_iso.sh create --task T01 --path ../wt-T01 --dry-run

# 对照实验记录（当前 EXPLORATORY，1 次；需要强结论时重复 ≥2 次）
python3 eval/collaboration/runner/collab_eval.py check
```

---

## 10. 第二轮修复（针对“不通”项的缺陷审计）

本轮按真实执行路径复跑，发现并修复以下会挡路的问题；均已加单测或端到端 demo：

| 问题（修复前） | 修复 | 证据 |
|----------------|------|------|
| `risk_profile --stage done` 把 G5 归档门禁当完成前置 ⇒ 任何未归档 change 都 FAIL | done 只要求 G0–G4；新增 `--stage archived` 才要求 G5 | `risk-profile-demo`：缺 G5 时 archived FAIL、补 G5 后 PASS；`test_archived_requires_g5` |
| `--stage archived` 落入 plan 分支，实际不核对产物/门禁 | 分支改为 `done/archived` 都执行 completion | 同上 |
| `doctor` 把“未授权副本落后”判成 FAIL，与 AGENTS.md 降级条款冲突 | 改为 `NOT EVALUATED` + 明确“运行时不生效”，不再判缺陷 | `doctor.py` 输出 |
| CI 忽略 `required=false` 检查的 FAIL | 任何 FAIL 都让 CI 失败；optional 只容忍 NE/SKIP | `test_non_required_failure_still_fails` |
| CI 给 `selftest` 也加 `--strict` ⇒ 量具自证被 strict 改变退出语义而 FAIL | strict 只作用于 all/普通检查，selftest 例外 | `test_strict_not_passed_to_selftest` |
| 业务仓 CI 无法跑工作流 `verify.py`（业务仓没有该脚本） | 新增 `kind=workflow-verify`，在**工作流仓自身**跑；业务命令仍用 `--root` | `test_workflow_verify_uses_workflow_root`；`templates/ci-config.json` |
| `project.language` 只存不用 | 空 `test_commands` 时按 python/java/node 推导默认命令；不认识 ⇒ NE | `test_project_commands_language_default` |
| worktree 写集用前缀匹配 ⇒ `src/a` 误匹配 `src/ab`；且 `git status` 解析会丢重命名 | 改为“精确路径或目录前缀”，改动来源改用 diff/cached/untracked 并集 | `worktree_iso.sh check`；smoke：越界 README 被抓 |
| 隔离并行模式允许串行写任务同时跑（伪并行） | 隔离并行 + 串行写任务同时 running/review ⇒ FAIL | `task_graph.py selftest`（8/8） |
| 单任务的完成态不要求整体审查 | 所有任务 done 时一律要求 `integration_review`（含单任务） | `test_single_done_task_requires_integration_review` |
| 风险证据正则把任意 `PASS:` 当已执行测试 | 只认 `exit=0` / `Tests run…Failures: 0` / `OK` | `risk_profile.py` |
| workpad 门禁表不在第一张表时读错 | 按 `gate-id` 表头定位，不依赖标题级别/表序 | `test_gate_table_detected_after_progress_table` |
| holdout 有 run 但无 manifest 也能 PASS | 有 run 必须核对 manifest 的 model/prompt_sha256/revision | `holdout_eval.py status` |
| 指标缺分母时静默输出 null | 逐项列入 `not_evaluated_metrics`，整体 `PARTIALLY EVALUATED` 且退出 2 | `test_synthetic_scorecard_marks_missing_denominators_ne` |
| `Result.skip()` 覆盖已判定的 `NOT EVALUATED` ⇒ stale 副本 + 宿主未安装被降级为 `SKIP` | 状态优先级改为单调升级 `FAIL > NOT EVALUATED > SKIP > PASS`；skip/ne 只升不降 | `ResultStateTests` 4 项；`DoctorTests`：stale+无宿主 ⇒ NE，无 stale+无宿主 ⇒ SKIP |

**仍未修复/属设计选择**：无活动 change 时 `verify.py all` 退出 2 ⇒ CI 整体 `NOT EVALUATED`。这是仓库既有
“空组不得计为通过”的语义，**没有**被改成 PASS；CI 摘要保留 `verify-all` 的 NE 行。

## 11. 结论

- **已交付并可复跑**：风险档位、阶段化规则包与负担测量、任务图/DAG/写集/三模式/隔离/双评审/handoff、
  安装诊断、CI 入口、holdout 数据集与指标 harness、单/多 Agent 对照 harness。
- **未交付**：扩展入口接入核心命令表；Wave 4 新 holdout 模型运行。运行时副本已窄同步；单/多 Agent 已有探索性对照。
- **总体判定**：**代码层交付通过；模型评测与运行时集成未评估**。
  不把 SKIP/NOT EVALUATED 计为 PASS，不把计划写成已实现。
