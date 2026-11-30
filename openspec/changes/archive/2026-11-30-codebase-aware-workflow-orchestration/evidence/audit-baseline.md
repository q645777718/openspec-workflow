# 基线冻结与审计证据（Task 1）

> 生成时间：2026-11-30 (UTC)　｜　模式：只读审计（未修改任何受审源码）
> 纪律：本文所有证据均给出可复跑命令与实际输出摘要；无输出的结论不写入。

## 1. 基线

| 项 | 值 |
|---|---|
| git HEAD | `cc1d9cececb9f18a82591270c0d7718838459c39` |
| 分支 | `master` |
| 工作区 | 干净（`git status --porcelain` 为空） |
| 活动 change | `approval-gate-bootstrap`、`expert-context-governance`、`unified-human-decision-orchestration` |
| 目标 change | 本 change（新建）：`codebase-aware-workflow-orchestration` |

复跑：

```bash
git rev-parse HEAD
git status --porcelain
ls openspec/changes
```

## 2. 现有校验器全量状态（基线）

```bash
python3 scripts/verify.py all
```

实际输出末尾：

```text
PASS=38 FAIL=1 SKIP=1
「OpenSpec 产物齐全」: pass
「业务门禁通过」: fail（失败：['workpad']）
```

`workpad` 失败明细（复跑 `python3 scripts/verify.py workpad`）：

```text
❌ workpad: FAIL
openspec/changes/unified-human-decision-orchestration/workpad.md：G3 复算哈希不一致
—— 台账 44d0c9c67696 ≠ 复算 11a66adecd25 ⇒ drift（被审产物集在门禁通过后被改动）
```

结论：基线并非全绿；存在一处已记录的基准哈希漂移。它**先于**本次改造存在，不是本次引入。

## 3. 关键绕过路径实证（只读探针，临时目录）

目的：验证“无需求共识能否直接进入 Phase 1”。构造一个只有脚手架、clarify/assumptions 均为空模板的 change。

```bash
D=$(mktemp -d /tmp/cb-audit3-XXXXXX)
mkdir -p "$D/openspec/changes"; (cd "$D" && git init -q .)
python3 scripts/new_change.py --target "$D" --name probe2 --tier high --title probe
python3 scripts/flow_gate.py start --change-dir "$D/openspec/changes/probe2" --phase 0
python3 scripts/flow_gate.py phase --change-dir "$D/openspec/changes/probe2" --phase 1
python3 scripts/decision_ctl.py init --change-dir "$D/openspec/changes/probe2" --host terminal
python3 scripts/flow_gate.py phase --change-dir "$D/openspec/changes/probe2" --phase 1
```

实际结果（摘要）：

```text
== START ==   PASS: start      exit=0
  · 人工决策门禁: unconfigured（无阻塞）
  · route -> .../.flow/route.json
== PHASE1 ==  PASS: phase-1    exit=0
  · 规则包已加载：['core', 'phase-1']
  · 人工决策门禁: unconfigured（无阻塞）
== DECISION INIT(default) ==  phase_requirements_mode="declared", applicable_types={}
== PHASE1-AFTER-DECISION-INIT == PASS: phase-1   exit=0
  · 人工决策门禁: enforced（无阻塞）
```

判读：

1. `flow_gate phase --phase 1` **不检查** G0 的 DoR 内容（clarify/assumptions 为空模板亦放行）。
2. `decision_ctl init` 默认 `declared` + 空 `applicable_types` ⇒ `phase_requirements`（`0: requirement_scope/acceptance_criteria_change/risk_acceptance`）**不生效**。
3. 因此“空 change → Phase 1”是真实可行路径 ⇒ 对应 RA01/RA11/RA14 的 FAIL 证据。

对照：`flow_gate start` 本身有风险档位机械核对（`new_change --tier light` 被计算档位 high 拒绝），
说明“风险门禁”是真接线；缺的是“需求就绪门禁”。

## 4. 审计用到的仓内结构

```bash
wc -l scripts/targetctl.py scripts/workflow_ctl.py scripts/workflow_run.py \
      scripts/wf/context.py scripts/wf/context_governance.py scripts/wf/session.py \
      scripts/wf/dag.py scripts/ensure-codegraph.sh scripts/decision_ctl.py
ls scripts/wf/decision scripts/wf/decision/adapters
```

关键事实（下文差距矩阵逐条引用）：

- `scripts/wf/decision/*` 共 8 个模块 + 7 个适配器，决策体系是既成事实，不是提示词。
- `scripts/wf/context.py` 的 CodeGraph 查询是**可选参数**（`codegraph_query` 为空则不调用）。
- `scripts/ensure-codegraph.sh` 只做“钉版本 CLI 是否存在/安装/版本校验”，**不**初始化目标仓索引。
- 全仓检索 `interview` / `requirement-interview` / `访谈状态`：**0 命中** ⇒ 需求访谈状态机不存在。

## 5. 环境限制（影响证据形态，必须披露）

本机存在透明加密层：部分文件对 `cat` / 内置 Read 工具返回密文，而 `python3` 进程读到的
是明文（同一文件同一时刻两种读取结果不一致）。本次审计统一使用 `python3 -c 'open(...)'`
读取源码，避免把密文误判为“源码不可读/缺失”。该限制应作为工具取证卫生的已知边界登记。

## 6. 未执行项

- 未运行真实多宿主 UI 交互（本机仅有 ZCode 会话可用；其余宿主未安装 ⇒ 后续验收标 `NOT_EVALUATED`）。
- 未运行存量 Java 项目完整 E2E（属后续 Phase 3/独立验收，不在审计阶段伪造）。
- 未修改任何源码；本文件仅为审计证据。

## 7. 补充实证：pending 的 Phase 0 决策不阻塞 Phase 1（同一绕过链）

```bash
# 临时 change：start → init → 提交一个 phase=0 的 pending 决策
python3 scripts/flow_gate.py phase --change-dir "$D/openspec/changes/p3" --phase 1
python3 scripts/flow_gate.py phase --change-dir "$D/openspec/changes/p3" --phase 0
```

实际结果：

```text
== PHASE1 with pending phase0 ==  PASS: phase-1   exit=0
  · 人工决策门禁: enforced（无阻塞）
== PHASE0 with pending phase0 ==  FAIL: phase-0   exit=1
  ✗ 人工决策门禁: 待：dec-4d0f3c569ebc7b7d requirement_scope
```

判读：

1. `DecisionGate.evaluate()` 用 `str(r.phase) == str(phase)` 过滤记录 ⇒ phase=0 的 pending
   **不会**出现在 phase=1 的判定里 ⇒ “用户未回答核心问题，工作流仍可继续”。
2. 同一 pending 会让 phase=0 自己判 FAIL（而非 blocked）⇒ 提交 phase-0 决策的 change 无法
   重新进入 Phase 0 完成访谈，形成“进入即失败”的死锁。
3. `flow_gate start` 同样调用该判定 ⇒ 对一个已经提交 phase-0 待决问题的 change，
   `start` 也会失败（无 route.json），Phase 0 入口不可达。

对应结论：RA14（防止绕过）FAIL；RA06/RA11 的“等待态”语义需要 blocked 而非 FAIL。

## 8. 本 change 的决策登记（已由真实宿主原生提问批准）

- Q1–Q5 与需求基线 v1 共 **6 条**决策已 `APPROVED`，trust=`host-native`、adapter=`zcode`，
  由真实 `AskUserQuestion` 产生（含 challenge 回显与 host_session）。
- 早期 terminal 通道的重复请求已 `CANCELLED`，不构成批准。
- 摘要证据：`evidence/decision-requests.json`（由决策库重新生成）。
- 源材料已齐备；G0 的剩余判断是流程状态，不是信息缺失。

## 9. 在真实 change 上复现：G0 blocked 仍然 Phase 1 PASS

在完成 Q1–Q5 答复与基线 v1 确认后，本 change 的台账当时将 G0 判为 `blocked`
（当时 CB01–CB15 原文缺失；该材料后续已由用户提供并落盘）。对同一 change 直接运行阶段门禁：

```bash
python3 scripts/flow_gate.py start --change-dir openspec/changes/codebase-aware-workflow-orchestration --phase 0
python3 scripts/flow_gate.py phase --change-dir openspec/changes/codebase-aware-workflow-orchestration --phase 0
python3 scripts/flow_gate.py phase --change-dir openspec/changes/codebase-aware-workflow-orchestration --phase 1
```

实际输出（完整见 `evidence/gate-probe.txt`）：

```text
== start ==      PASS: start      exit=0
== phase 0 ==    PASS: phase-0    exit=0
== phase 1 ==    PASS: phase-1    exit=0   ← 此时 workpad 的 G0 结论是 blocked
```

判读：**Phase 1 入口完全不读取 G0 的结论/基准哈希**。因此“G0 blocked”只存在于台账，
不构成对下游的阻断。这是 RA11/RA14 的核心缺陷，也是 P0 改造第一项。
