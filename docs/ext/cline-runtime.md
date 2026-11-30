# Cline Runtime 集成（控制面 + 执行面）

本文件是 **Cline 作为可替换 Agent Runtime** 的接入说明与真实验收现状。
规则层权威仍是 [`AGENTS.md`](../../AGENTS.md)（决策）与 [`WORKFLOW.md`](../../WORKFLOW.md)（操作）；
本接入**复用**这些门禁与状态机，不另造工作流、不 fork Cline 进仓库。

> 结论先行：**功能链路已真实跑通**（真实 `@cline/sdk@0.2.2` + 真实模型 + 真实 Git
> 工作区 + 真实测试），并且 **Docker 隔离模式在本机已实测 `enforced=true`**（worker 与
> 测试均在容器内，无宿主挂载、测试断网）。`sandbox-exec` 模式仍为 `NOT EVALUATED`
> （宿主联软 DLP 拦截沙箱内读文件）。**完整六阶段人类审批/独立评审未执行**，因此本提交
> **不是**整套 D01–D12 验收通过，状态为 `WAITING_INDEPENDENT_REVIEW`，不得推送。

## 1. 分层与权威

| 层 | 位置 | 职责 |
|----|------|------|
| 控制面（Python） | `scripts/flow_gate.py`、`scripts/task_graph.py`、`scripts/verify.py`、`scripts/workflow_run.py`、`scripts/workflow_ctl.py`、`scripts/wf/` | 意图/门禁/状态机/DAG/上下文/预算/审计/恢复；**唯一写业务状态** |
| 执行面（Node） | `runtime/cline/`（`worker.mjs`、`protocol.mjs`、`sdk-adapter.mjs`） | 单次、单任务、无内建文件/终端工具的 SDK worker |
| 协议 | `runtime/cline/protocol.mjs`（版本 1） | stdin 单条 JSON 请求 → stdout 单条 JSON 响应；日志走 stderr |
| 状态源 | 目标 change 的 `workpad.md` + 门禁记录行 | 运行日志/队列/租约/checkpoint **只是执行元数据**，不是第二状态源 |

`worker` 只暴露三个虚拟工具（`list_snapshot` / `read_snapshot` / `write_candidate`），
**从不**接触 Git、门禁、workpad、其他工作区或任意路径浏览。返回的只是**候选**；
`status=CANDIDATE` 与 `businessGate=NOT_EVALUATED` 强制分离。

## 2. 真实 SDK API（已核验，非示例假设）

针对本机安装的 `@cline/sdk@0.2.2`（`@cline/core@0.2.2`）实跑核验，真实接口是：

```js
const agent = new Agent({ providerId, modelId, apiKey, baseUrl, systemPrompt, tools, maxIterations });
agent.subscribe(event => { /* run-started, usage-updated, tool-started, ... */ });
const result = await agent.run(prompt);
// result: { status, iterations, outputText, usage:{inputTokens,outputTokens,cacheReadTokens,...}, messages }
agent.abort(reason); agent.snapshot(); agent.restore(messages);
const tool = createTool({ name, description, inputSchema, execute });
```

随交接包提供的候选切片假设 `new Agent({ onEvent })` 与 `result.text`，**在真实包上不存在**；
本实现改用 `subscribe()` 与 `result.outputText`。`runtime/cline/package-lock.json` 锁定
全部传递依赖；`npm --prefix runtime/cline run probe` 输出 SDK 版本与能力探测。

## 3. 安装

```bash
# Node >= 22, Python >= 3.10
cd runtime/cline
npm ci --ignore-scripts            # 使用 package-lock.json，锁定 @cline/sdk 0.2.2
npm test                           # 18 个协议/策略测试（不需要网络）
npm run probe                      # SDK 版本 + 能力
cd ../..
python3 scripts/workflow_ctl.py doctor --from-zcode deepseek   # 环境/依赖/沙箱/凭据（不打印密钥）
```

目标业务仓安装（复用原流程）：

```bash
python3 scripts/targetctl.py init    --target /abs/business-repo
python3 scripts/targetctl.py doctor  --target /abs/business-repo
python3 scripts/targetctl.py upgrade --target /abs/business-repo --on-conflict backup
# 然后在 /abs/business-repo/.openspec-workflow/runtime/cline 内 npm ci
```

`runtime/cline/node_modules` **不会**被复制进目标仓；安装清单只含源码、锁文件与测试。

## 4. 运行

### 4.1 单任务候选（不落盘到业务树）

在已有 **G0/G2 已验证通过**且 `task-graph.json` 合法的活动 change 上：

```bash
python3 scripts/workflow_run.py \
  --target /abs/business-repo \
  --change-dir /abs/business-repo/openspec/changes/<name> \
  --task T01 --read src/a.py --write src/a.py \
  --from-zcode deepseek \
  --out /abs/outside/candidate-T01.json \
  --run-dir /abs/outside/run-T01 \
  --sandbox auto --tokens 250000 --tool-calls 8 --timeout 600
```

退出码：`0` 候选生成（**不是**门禁 PASS）；`1` 拒绝（策略/身份/预算/结果非法）；
`2` 未评估/阻塞/环境失败。候选写入**独占创建**，绝不覆盖旧证据。

### 4.2 六阶段控制器

```bash
python3 scripts/workflow_ctl.py status --target T --change-dir C [--json]
python3 scripts/workflow_ctl.py run    --target T --change-dir C --phase 3 \
        --from-zcode deepseek --run-dir /abs/outside/run --sandbox auto --json
python3 scripts/workflow_ctl.py resume --target T --change-dir C --run-dir /abs/outside/run
python3 scripts/workflow_ctl.py verify --run-dir /abs/outside/run --json
python3 scripts/workflow_ctl.py gate   --target T --change-dir C --action task-done --task T01
```

- `run --phase 3`：按 DAG 模式派发 → 真实 `flow_gate start/phase/dispatch` → worker →
  候选 → **隔离 worktree** 原子应用 → 受控测试 → 证据/成本/checkpoint → 任务停在
  `review`。**绝不自判 `done`，绝不写 `verified=true`。**
- `run --phase 0|1|2|4|5`：只驱动真实门禁并报告缺口；人类审批与独立评审不会被伪造。
- `verify`：复算审计哈希链、证据索引哈希、成本账本一致性。

### 4.3 真实模型端到端（业务样例）

```bash
python3 scripts/cline_e2e_real.py --from-zcode deepseek \
        --evidence-dir /abs/outside/evidence --json

# 强隔离（Docker）：worker 与测试都在容器内，无宿主挂载
python3 scripts/cline_e2e_real.py --from-zcode deepseek \
        --sandbox docker --test-image python:3.12-slim \
        --evidence-dir /abs/outside/evidence-docker --json
```

它构造一个“订单导出加币种列”的临时业务仓（初始测试失败），驱动上述控制器，验证：
真实模型产出候选、原子应用到独立 worktree、声明测试转绿、基树未被改动、审计/证据可复算、
任务停在 `review`。**这是真实模型测试，不是 mock。**

## 5. 权限与隔离

- **应用层强制**：写路径必须在 `--write` 与 task-graph `write_set` 内；拒绝绝对路径、
  `..`、隐藏路径、符号链接、保护目录（`openspec/`、`scripts/`、`runtime/`、`WORKFLOW.md`、
  `workpad.md`、`task-graph.json` 等）；只接受有界 UTF-8；写任务必须产生真实改变。
- **`--sandbox docker`（本机已实测 PASS）**：`wf/docker.py` 用控制器自身（受信任）生成
  tar 流直接 pipe 给 `docker build`，把运行时复制进镜像——绕开宿主 DLP 对 bind mount
  的“密文/8192 字节”破坏。worker 容器：
  `--read-only`、`--cap-drop ALL`、`--security-opt no-new-privileges`、`--user 1000:1000`、
  pids/memory/cpu 限制、**无任何宿主挂载**、API key 仅经 `-e OPENSPEC_MODEL_API_KEY`
  从客户端环境透传（不出现在 argv）；worker 需要模型网络，故网络为 bridge。
  测试容器：同样无宿主挂载、`--network=none`（默认）、镜像内 `/work` 为一次性环境。
  证据：`docs/testing/evidence/cline-runtime/summary.json` 的
  `worker_isolation={enforced:true,mechanism:docker,host_mounts:false,rootfs:read-only}`、
  `test_isolation_enforced=true`。
- **`--sandbox auto/on`（macOS `sandbox-exec`）**：生成 SBPL 配置（默认拒绝、写集限定、
  网络按需、拒绝读取凭据目录），并先把运行时**暂存**为沙箱可读副本、做**可读性探测**。
  **本机限制（如实登记）**：宿主联软（LeagSoft）终端安全/DLP 的系统扩展
  `com.leagsoft.epp1.gui.filemonitor` 会向沙箱内进程返回 `EACCES`，因此该模式在本机
  **NOT EVALUATED**。`--sandbox on` 会 `BLOCKED`，不会静默降级。
- **凭据**：只从既有凭据库（`--from-zcode`）或环境变量读取，经子进程环境变量
  `OPENSPEC_MODEL_API_KEY` 传给 worker；不写入请求、候选、审计、日志或提交。
  审计日志按 key 名与 `sk-`/`Bearer` 模式脱敏。

### 5.1 Docker 模式的边界与代价

- 需要 Docker 守护进程运行；`--sandbox docker` 在不可用时直接 `BLOCKED`，不降级为无隔离。
- 首次构建 worker 镜像会打包 `node_modules`（约 305MB → 镜像约 639MB），按锁文件哈希缓存；
  之后复用。
- 测试镜像**按 worktree 构建**（小仓秒级）。依赖需联网安装的语言（如 Maven）需要
  `--test-network` 或预先准备带依赖的基础镜像；本轮只有 Python 业务样例实测。
- 容器隔离的是“宿主文件/凭据/其它工作区”，不限制 worker 访问模型网络（这是功能必需）；
  若要求“只允许 provider 域名”，需在容器外加代理/防火墙，当前未实现。
- 不把 Docker 当作“不可信代码的绝对安全沙箱”；它仍是本机 Docker Desktop 的 Linux VM，
  但相比 `sandbox-exec` 黑名单，容器默认没有任何宿主挂载，边界更清晰。

## 6. 调度、成本、观测、恢复

- **DAG 三模式**：`serial`、`read_only_parallel`、`isolated_parallel`。
  `wf/dag.py` 规划波次、检测环、按写集冲突排布；`isolated_parallel` 要求每任务独立
  worktree。并行时 **worker 阶段并发**（独立进程），**应用/测试/提交串行**（单一写者），
  租约防重入。
- **成本**：角色→模型路由（`--role-map`），任务/阶段/变更级预算，预留→提交/释放，
  账本哈希可复算。供应商不提供硬限额时，只在调用边界拒绝/取消，不声称绝对硬上限。
- **观测**：`audit.jsonl` 哈希链（篡改可检测、脱敏）；`evidence.json` 记录候选/测试
  产物的 SHA-256；`cost-ledger.json` 逐笔 usage。三者由 `workflow_ctl verify` 复算。
- **恢复/幂等**：`checkpoints/*.json` 带自校验；`idempotency` 以输入哈希 + 候选哈希判定
  可复用；失败分类（transient/auth/budget/invalid/permanent）+ 有限重试；上游门禁漂移
  一律拒绝并丢弃候选。

## 7. 真实证据（本机，2026-11-30）

| 项 | 证据 |
|----|------|
| 真实 SDK + 工具调用 + usage | `tests/test_cline_real_sdk.py`（`OPENSPEC_REAL_MODEL=1`）3/3 通过；worker 返回 `modelInfo.sdk=0.2.2`、`usageEvents>=1` |
| 真实模型端到端（业务样例，Docker 隔离） | `scripts/cline_e2e_real.py --sandbox docker` → `docs/testing/evidence/cline-runtime/summary.json`（`status=PASS`，`task_status=review`，`worker_isolation={enforced:true,mechanism:docker,host_mounts:false}`，`test_isolation_enforced=true`，`audit_verified=true`，`evidence_verified=true`） |
| 候选（真实模型输出） | `docs/testing/evidence/cline-runtime/candidates/T01-1.json`（`src/order_export.py`，usage 见文件） |
| 测试日志 | `docs/testing/evidence/cline-runtime/tests/T01-1.log` |
| 审计链 / 证据索引 / 成本账本 | `docs/testing/evidence/cline-runtime/{audit.jsonl,evidence.json,cost-ledger.json}`，均已复算通过 |
| Docker 隔离 | `OPENSPEC_DOCKER_TESTS=1 python3 -m unittest tests.test_docker_isolation -v` → 5/5（含容器内测试 PASS、无宿主文件可见、只读根拒绝写）；worker 镜像 `openspec-cline-worker:<key>` |
| CodeGraph 真实查询 | `--codegraph` E2E → `codegraph-summary.json`（`status=OK`，`hits=3`，`init_rc=0`，version 1.6.4 vs pin 1.6.2） |
| 串行 vs 隔离并行 A/B | `scripts/cline_ab_real.py --sandbox docker` → `ab-summary.json`（两臂均 2/2 review；串行 57.9s/297k， 并行 23.4s/263k；单样本混杂因素已列） |
| Java 业务 E2E | `scripts/cline_java_e2e_real.py --sandbox docker --test-sandbox off` → `java-summary.json`（`task_status=review`，worker Docker 隔离，Maven 测试在宿主，测试隔离如实 false） |
| 故障注入/恢复 | `python3 -m unittest tests.test_fault_injection -v` → 6/6（apply 回滚、重复 apply、候选后崩溃 resume、漂移拒绝、陈旧租约、瞬态重试） |
| 确定性回归 | `python3 -m unittest discover -s tests` → 280 通过（5 个 opt-in skip：2 Docker 集成 + 3 真实模型）；`(cd runtime/cline && npm test)` → 18 通过 |

## 8. 冻结验收对照（A01–A12）

判定：PASS / FAIL / NOT_EVALUATED（NE）。**总体不得判 PASS**，因为存在 NE 项。

| ID | 结论 | 依据 / 缺口 |
|----|------|-------------|
| A01 审计与复用 | PASS | 复用 `flow_gate`/`task_graph`/`risk_profile`/`verify`；无第二状态源；本文件与 README 记录影响面 |
| A02 SDK/协议/锁文件 | PASS | `npm ci` 锁 0.2.2；真实工具调用/usage；非法协议/身份/预算拒绝有测试 |
| A03 六阶段控制器 | NE | 控制器驱动真实 `start/phase/dispatch` 与 Phase 3 闭环；人类 G0/G2 审批与 G3–G5 独立门禁未在本轮执行 |
| A04 DAG/并行 | PASS | 真实双任务 A/B：串行 57.9s/297k tokens、隔离并行 23.4s/263k tokens，两臂均到 `review`（单样本，见 `ab-summary.json`）；三模式规划/冲突/租约/独立 worktree 有测试 |
| A05 上下文/CodeGraph | PASS | `--codegraph` 真实查询：`codegraph init` rc=0，query 命中 3，证据在候选 `context.codegraph` 与 `codegraph-summary.json`；版本 1.6.4 与 pin 1.6.2 不一致（advisory） |
| A06 权限/强隔离 | PASS(Docker) / NE(sandbox-exec) | Docker 模式实测 `enforced=true`、无宿主挂载、测试断网、只读根；`sandbox-exec` 被宿主 DLP 阻断，如实 NE；应用层策略 PASS |
| A07 恢复/幂等 | PASS(进程内注入) | 注入测试 6/6：apply 第二文件失败回滚、重复 apply 拒绝、候选后崩溃→resume 不重调模型、输入漂移拒绝、陈旧租约接管、瞬态有限重试；未做 OS 级 kill -9 |
| A08 成本/模型 | PASS | 角色路由、预留/提交/释放、真实预算拒绝、usage 记账、账本复算 |
| A09 审计/评审 | NE | 脱敏哈希链与证据索引可复算；**独立评审会话未执行** |
| A10 兼容/安装 | PASS | 原入口保留；`targetctl init/upgrade/doctor`；安装含 runtime 源码+锁文件（排除 node_modules） |
| A11 真实业务 E2E | PARTIAL | Python 订单导出 + **Java order-service** 真实 E2E 通过（`java-summary.json`）；IoT 无真实环境，NE；真实多任务并行已跑 |
| A12 独立验收/发布 | NE | 需全新独立会话复跑冻结 commit；本轮不得 push |

## 9. 已知空白（不得静默省略）

1. **OS 强隔离**：Docker 模式已在本机实测 PASS（需 Docker 守护进程；worker 镜像约 639MB、
   按锁文件缓存；测试镜像按 worktree 构建）。`sandbox-exec` 模式仍因宿主联软 DLP 拦截为 NE；
   换无此拦截的宿主后可按 `--sandbox on` 复验。worker 网络为 bridge（模型调用必需），
   尚未做“仅允许 provider 域名”的出口限制。
2. **完整六阶段闭环**：G0/G2 人类审批、Phase 4 三轴独立评审、G3/G4/G5 结论需由人类/
   独立会话完成；控制器只准备候选与证据。
3. **IoT 真实业务**：无真实环境/设备，NE。Java order-service 样例已真实跑通（Maven 测试在宿主，
   测试隔离如实记为 false；未把 Maven 依赖烘焙进隔离测试镜像）。
4. **真实多任务并行**：已跑（A/B，单样本）；`merge`/全局回归仍未在真实业务仓执行。
   故障恢复为**进程内异常注入**；OS 级 `kill -9` 与控制面硬崩溃未测。
5. **预算**：未配置用户级硬预算；真实调用按小样本执行（见 usage），供应商侧无硬限额。
6. **CodeGraph 版本**：本机 CLI 1.6.4 ≠ `scripts/codegraph.pin` 的 1.6.2（advisory）；未重装钉死版本。
7. **运行时协议副本**：本接入未改动规则层（`AGENTS.md`/`WORKFLOW.md`/词汇表），故不触发
   “运行时副本派生同步”；若后续把这些命令并入规则层，须按规则层 change 处理并显式声明副本状态。

## 10. 独立验收交接

在新会话中仅提供：冻结 commit、本文件 + [`01-architecture` 摘要]、原始需求、运行环境；
**不要**提供开发会话记忆或自评。验收者应自行 `npm ci`、跑新增与全量测试、用真实模型跑
正/反向样本、复算 `workflow_ctl verify`，并逐项给出 commit/SDK/模型/命令/退出码/证据/
PASS/FAIL/NE。缺真实模型或无独立会话 ⇒ NE。**独立验收通过前禁止 push。**
