# 验收报告：工作流入口接线与多任务闭环（2026-11-24）

**基线**：`master@1e0d3aa`（开始时工作区 clean）
**范围**：A 风险路线接入入口、B 规则分层接入阶段、C 机械门禁、D 独立盲测、E 安装/升级、
F 多 Agent 可运行流程、G 单/多 Agent 效果对比。
**结论（TLDR）**：A/B/C/E/F 已实现并经过测试；G 已跑 3 组**探索性**单/多对照（见 §G）；
D 因无独立模型调用条件 **NOT EVALUATED**；`/sdd` 已接线，并完成运行时**窄同步**（`verify.py revision` / `pinned-skills` / 安装副本 flow_gate 实测通过）。
**不声称**“多 Agent 有稳定收益”或“盲测通过”。

---

## 1. 现状 — 缺口 — 计划（实施前核对）

| 现状 | 缺口 | 本次 |
|------|------|------|
| 风险档位/规则包/任务图只有独立脚本 | `/sdd` 不调用；不进入真实阶段入口 | 新增 `flow_gate.py`，改 `/sdd` 与 conductor 强制调用 |
| 无目标业务仓初始化/升级清单 | 无法在目标仓安全使用 | 新增 `targetctl.py`（manifest/冲突检测） |
| 任务图不校验输出存在/门禁哈希 | 完成态可能空过 | task graph 输出存在性；`done` 复算 G0/G2/G3/G4 baseline |
| 无真实临时项目 E2E | 只有单元测试 | `e2e_flow_demo.py` 跑轻量 + 两任务隔离 + 汇合 |
| 新 holdout 无模型运行 | 无法声称盲测通过 | `run_blind.py` 外部模型入口；未设置 ⇒ NE |
| 单/多 Agent 无实测 | 不能证明收益 | 保留 harness；如实 NE |

---

## 2. 逐项验收

### A. 轻量 / 标准 / 高风险接入实际流程 —— **PASS（本地）**

- `/sdd` 与 conductor 的「阶段入口硬接线」要求每阶段调用
  `flow_gate.py start/phase`；`start` 写 `.flow/route.json`（tier、G0–G4、archive G5、必需产物）。
- 轻量演示：`flow_gate start` 输出 `风险档位 = light`，G0–G4 全部保留；`done` 要求 G0–G4；
  `archived` 才要求 G5。该演示没有契约落地文件集（G4）与归档目录（G5），因此
  `done/archived` 明确预期为 **NOT EVALUATED**，不计为 PASS。
- 标准多任务演示：`standard` 路线 + G0–G4 + 专项证据位。
- 未评估信号：`new_change.py` 生成的脚手架默认全部信号 `未知`，`flow_gate start` 直接 FAIL，
  不允许默认走 light。
- 证据：[`flow-e2e/run-20261124-230803.log`](evidence/flow-e2e/run-20261124-230803.log) 的 LIGHT/STANDARD 段；
  单测 `test_scaffold_defaults_to_unknown_and_start_rejects`、
  `test_scaffold_after_assessment_can_start`。

### B. 规则分层接入阶段 —— **PASS（本地）**

- `flow_gate start/phase` 加载 `core + phase-N`，写 `.flow/load-phase-N.json` 与
  `.flow/rules-phase-N.md`；输出 `loaded`、tokens、测量方法。
- 未知 phase ⇒ FAIL，且不生成 `load-phase-9.json`；缺 `.flow/route.json` ⇒ 拒绝跳过 start。
- 核心不变量由 `rules_pack.verify` 检查（四条铁律/门禁分级/preflight/blocked/drift 等仍在 core）。
- token 方法为 `approx:cjk+ascii/4`（本机无 tokenizer），报告不写成精确 token。
- 证据：E2E 日志中 Phase 0–5 的 `规则包已加载` 行；单测 `test_unknown_phase_fails_closed`、
  `test_phase_requires_start`。

### C. 机械门禁替代“记得做” —— **PASS（本地）**

- `dispatch`：DAG/依赖/写集/伪并行/worktree/owner 检查；依赖未完成 ⇒ FAIL。
- `task-done`：任务必须 done；输出文件存在；测试证据含 `exit=0`；Spec/Quality 双轴 pass；
  workpad 有进度记录。
- `merge`：全部 done + 整体审查 pass + 重跑受影响 `test_command`；测试失败 ⇒ FAIL；
  测试未执行 ⇒ NOT EVALUATED。
- `done/archived`：按风险档位取必需门禁（G0/G2/G3/G4；归档加 G5）并复算 `baseline-hash`；
  不一致 ⇒ FAIL；不可复算/缺记录 ⇒ **NOT EVALUATED**，不得 PASS；仅 config 声明 `na_rule`
  且 workpad 有可核对 `N/A: 理由` 时才接受 N/A。
- 证据：单测 `test_task_done_rejects_missing_output`、`test_merge_reruns_tests_and_fails_on_red`、
  `test_done_fails_when_baseline_is_stale`、`test_dispatch_blocks_on_unfinished_dependency`；
  E2E 日志中 T02 依赖未完成 dispatch FAIL、worktree 测试、merge PASS。

### D. 独立意图盲测 —— **NOT EVALUATED**

- 数据集完整性：`holdout_eval.py check` PASS（7 案例 / 7 类别；B01–B13 与答案键字节基线未变）。
  指纹：holdout 输入摘要 `b333782e3b845294`；holdout 答案键 `6d7079889e719999`；
  既有回归基线 `a3372c9977dda176`。本轮未修改样本，也未用样本调提示词。
- 独立模型运行：**未执行**。`run_blind.py --suite holdout` 在无 `INTENT_MODEL_CMD` 时输出
  `NOT EVALUATED` 并退出 2；不读取答案键，不写通过率。
- 复现命令：
  ```bash
  INTENT_MODEL_CMD='<读 stdin 的模型命令>' INTENT_MODEL_NAME='<模型>' \
    python3 eval/intent/runner/run_blind.py --suite holdout
  # 然后由独立评审填写 scorecard-holdout.md；未评分前不得声称通过
  ```
- 缺什么：独立模型/凭据、独立评审；已有数据集的哈希与运行配置由 runner 记录。
- 限制：不得用“数据集完整性 PASS”或旧报告替代模型运行。

### E. 目标仓安装 / 升级 —— **PASS（本地）**

- `targetctl init` 写入 `<target>/.openspec-workflow/` 与 `manifest.json`（version、source revision、
  160 个文件的 sha256）。
- `check`：干净 ⇒ PASS；本地修改/版本落后 ⇒ NOT EVALUATED；缺文件 ⇒ FAIL。
- `upgrade`：默认冲突 abort（不写文件）；`backup` 先写 `.bak.<时间戳>`；`skip` 保留冲突并返回 2。
- `uninstall`：只删清单内且未被本地修改的文件；本地修改保留并报告。
- 证据：`targetctl` 单测（init/check/modify/conflict/uninstall）；
  E2E 目标仓初始/最终 `targetctl check` 均 PASS。

### F. 多 Agent 协作从协议变成可运行流程 —— **PASS（机械部分）/ NOT EVALUATED（自动调度）**

- E2E 标准变更：两个任务、`isolated_parallel`、各自 worktree、写集不重叠；
  `dispatch T02` 在 T01 未完成时 FAIL；两个任务各自跑测试；汇合后 `merge` 重跑两套测试 PASS。
- 每个任务记录目标/输入版本/输出/验收/负责人/依赖/写集/测试/状态/阻塞/交接；双轴评审 + 整体审查。
- **未实现自动 Agent 调度**：宿主没有可靠 Agent 启动/回收接口；只提供可运行状态机、命令入口、
  worktree 与交接流程。不得声称“自动并行”。
- 证据：E2E 日志的 STANDARD MULTI-TASK 段（含 G4/G5 哈希一致）；`docs/ext/multi-agent-tasks.md` §3.5；
  单测 19 项（含 G4/G5 三态）。

### G. 单 Agent vs 多 Agent 真实效果 —— **EXPLORATORY（已跑 1 次）**

3 组小工具任务，同一 baseline/契约/隐藏验收；multi = 实现 + 测试 Agent 并行（写集不重叠）+ 汇合。

| 组 | single 时间/token | multi 时间/token | 隐藏漏测 | 冲突 | 返工 | 评审 findings（P0–P2/P3） |
|----|-------------------|------------------|----------|------|------|---------------------------|
| G1 safe_div | 28.3s / 2.45M | 58.3s / 4.94M | 0 / 0 | 0 | 0 | 0/1 vs 0/2 |
| G2 initials | 25.1s / 2.17M | 27.3s / 3.80M | 0 / 0 | 0 | 0 | 0/0 vs 0/3 |
| G3 parse_kv | 16.8s / 1.36M | 53.9s / 6.03M | 0 / 0 | 0 | 0 | 0/2 vs 0/2 |

- 结论：**这三类小任务上，多 Agent 没有质量收益，时间更长、token 约 2.5 倍** ⇒ 建议保持串行；
  只有更大、可真正并行且需要独立评审的任务才值得多 Agent。
- 限制：只跑 1 次 ⇒ `exploratory`；cost 无定价 ⇒ NOT EVALUATED；reviewer 是同模型独立 subagent，
  非人工独立评审；不能外推到大型/跨模块任务。
- 证据：`eval/collaboration/results.json`、`collab_eval.py compare`；源码/测试/隐藏测试/契约保存在
  [`docs/testing/evidence/agent-comparison/`](evidence/agent-comparison/README.md)。

---

## 3. 运行命令与结果

| 命令 | 退出码 | 结果 |
|------|--------|------|
| `python3 -m unittest tests.test_flow_integration -v` | 0 | 19 项 OK |
| `python3 -m unittest discover -s tests -p 'test_*.py'` | 0 | **104 项 OK**（原 32 + 新 72） |
| `python3 scripts/e2e_flow_demo.py` | 0 | 临时目标仓：轻量 done/archived **预期 NE**；标准两任务 + 完整 G4/G5 证据，done/archived PASS |
| `python3 scripts/targetctl.py init/check`（E2E 内） | 0 | 160 files；version 2.1.0；revision 0f40d84ceb43 |
| `flow_gate start/phase`（E2E 内） | 0 | 规则包 `core+phase-N` |
| `flow_gate done/archived`（E2E 内） | 0 或 2 | 标准变更 G4/G5 一致 ⇒ PASS；轻量缺 G4/G5 ⇒ NOT EVALUATED |
| `python3 eval/intent/runner/run_blind.py --suite holdout` | 2 | **NOT EVALUATED**（未设置 `INTENT_MODEL_CMD`） |
| `python3 eval/collaboration/runner/collab_eval.py check` | 0 | 3 组 exploratory 记录结构 PASS |
| `python3 eval/collaboration/runner/collab_eval.py compare` | 0 | 3 组 single/multi 对比（小任务 multi 更慢/更贵，无质量收益） |
| `python3 scripts/ext_selftest.py` | 0 | 扩展自证 PASS |
| `python3 scripts/verify.py selftest` | 0 | 全坏样本被抓 |
| `python3 scripts/verify.py all` | 2 | 18 PASS / 0 FAIL / 21 SKIP（无活动 change ⇒ 业务组 NE，预期） |
| `python3 scripts/ci_check.py --config .openspec-ci.json --json` | 2 | 13 PASS / 0 FAIL / 2 NE（verify-all / holdout） |

证据目录：`docs/testing/evidence/flow-e2e/`（E2E 完整日志、19 项入口测试、104 项全量测试、
verify all、CI JSON、runtime-sync.log）。`RESULT=PASS` 表示**所有预期成立**（含 light 的预期 NE），
不是所有命令退出 0。

---

## 4. PASS / FAIL / NOT EVALUATED 清单

**PASS**：风险 route、规则包加载、未知 phase 拒绝、任务 dispatch/task-done/merge、输出存在性、
baseline 复算、target init/check/upgrade 冲突/卸载、worktree 写集、E2E 轻量与两任务汇合、
`/sdd` 接线字符串与 19 项入口单测、运行时窄同步（revision/pinned/安装副本 flow_gate）。

**FAIL**：无（本轮没有保留失败项）。

**EXPLORATORY**：单 Agent vs 多 Agent 3 组小任务对照（1 次，未重复；结论只适用于该类小任务）。

**NOT EVALUATED**：
1. 新 holdout 模型运行与评分（无模型命令/独立评审）；
2. 单/多对照的 token 成本（无定价）与人工独立评审；
3. 自动 Agent 调度（宿主无可靠接口；只做状态机与命令入口）；
4. `verify.py all` 业务组（无活动 change，按仓库三态语义为 NE）。

---

## 5. 修改 / 新增文件

**入口与门禁**：`scripts/flow_gate.py`、`scripts/task_graph.py`（输出存在性/repo root）、
`scripts/worktree_iso.sh`（`--repo`）、`scripts/verify.py`（target 安装副本，不修改逻辑）。
**目标仓安装**：`scripts/targetctl.py`、`scripts/new_change.py`。
**E2E**：`scripts/e2e_flow_demo.py`、`docs/testing/evidence/flow-e2e/`。
**运行时接线**：`runtime-skills/sdd/SKILL.md`、`runtime-skills/workflow-conductor/SKILL.md`。
**评测**：`eval/intent/runner/run_blind.py`、`eval/collaboration/README.md`。
**测试**：`tests/test_flow_integration.py`（19 项）、`tests/test_workflow_ext.py`（新增 run_blind NE）。
**文档**：`docs/ext/flow-entry.md`、`docs/ext/install-and-ci.md`、`docs/ext/risk-profiles.md`、
`docs/ext/rule-packs.md`、`docs/ext/multi-agent-tasks.md`、`docs/ext/README.md`、`eval/intent/README.md`。

---

## 5.5 未完成项的可行性判定（记录）

| 项 | 是否可做 | 前置条件 / 为什么当前没做 | 结论 |
|----|----------|---------------------------|------|
| 单 Agent vs 多 Agent 真实对照 | **已做（exploratory，1 次）** | 已用 3 组小工具任务跑 single vs multi；同模型/同 baseline/同隐藏验收；token 已记录，cost 无定价仍 NE；评审为同模型独立 reviewer，非人工 | 隐藏测试均 100%，冲突/返工 0；multi 更慢、token 约 2.5 倍，无质量收益 ⇒ 小任务保持串行；见 §G |
| 自动 Agent 调度 | **会话内可手工驱动；移植到任意宿主不可靠** | 主 Agent 的 subagent 接口只存在于当前宿主会话，不能假设安装后的 `/sdd` 在所有宿主都有可靠的启动/回收 API；伪自动调度会掩盖失败 | 保持“人工/主 Agent 驱动 + 状态机 + 命令入口 + worktree/交接”，不实现不可移植的自动调度 |
| 运行时副本同步（`/sdd` 生效） | **已完成（窄同步）** | 全量 `install-agent-runtime.sh` 预览会删除 1173 项（含旧 change 副本），因此未运行全量覆盖；已备份后只同步 `/sdd`、conductor、脚本/规则/模板，保留用户目录其他内容 | `~/.zcode`/`~/.cursor` 的 sdd 已含 flow_gate 且**逐字节一致**；`verify.py copies/revision`、`pinned-skills`、安装副本 `flow_gate start` 实测 PASS；备份 `/tmp/openspec-runtime-backup-20261124-224736.tgz` |
| 新 holdout 盲测模型运行 | **当前不可信/不可做** | 无独立模型端点；本会话模型与答案键同仓，subagent 仍可读仓库，无法保证答案隔离；旧报告/数据集完整性不能替代模型运行 | 记录为 `NOT EVALUATED`；`run_blind.py` 已提供外部模型复现入口 |

**关于“盲测可记录”**：已记录在 §D 与本节；`eval/intent/runner/run_blind.py` 在未设置
`INTENT_MODEL_CMD` 时退出 2，不产生通过率。

## 6. 限制与后续

- **运行时副本已窄同步**：未跑全量 `install-agent-runtime.sh`（预览会删 1173 项，含旧 change 副本）；
  已备份后同步 `/sdd`、conductor、脚本/规则/模板；`verify.py copies/revision`、`pinned-skills` 与
  安装副本 `flow_gate start` 实测 PASS。备份：`/tmp/openspec-runtime-backup-20261124-224736.tgz`。
  后续规则变更仍需重新同步（全量或窄同步）。
- **D 仍需真实环境**：独立模型/凭据/人工评审可用后，按本报告命令运行；G 仅 1 次探索性结果，不构成强结论。
- **自动调度克制**：不实现不可靠的 Agent 启动接口；当前保证状态机、命令入口与交接可追踪。
- **E2E 不是生产验证**：只覆盖本地临时仓、两个任务、嵌入式测试；不覆盖多机、网络分区、真实发布。
