# 意图识别盲测（eval/intent）

## 这是什么

把 `grill-with-docs` 的意图识别从「静态案例清单」变成**可复跑的人工评测**：

- `blind/`：13 条历史需求的**盲测输入**（只保留原始需求，隐去后续澄清/决策/实现/缺陷）。
- `key/answer-key.json`：答案键（期望 bucket / Must-NOT / 下一步 / 历史关键澄清 / 隐藏 token）。
- `runs/`：模型原始输出 + `manifest.json`（模型、提示词哈希、仓库 revision）。
- `scorecard.md`：逐例四项判定 + 判分依据（人工填写）。
- `report.md`：汇总、漏检/误报、通过率与局限。
- `runner/intent_eval.py`：机械校验（泄漏、完备、统计、已知漏问复测）。

## 怎么复跑

```bash
python3 eval/intent/runner/intent_eval.py check-leakage
python3 eval/intent/runner/intent_eval.py validate --suite blind
python3 eval/intent/runner/intent_eval.py validate --suite legacy
python3 eval/intent/runner/intent_eval.py stats --suite all
python3 eval/intent/runner/intent_eval.py retest known-miss
```

## 决策缺口扫描（通用规则实现）

B01/B11/B13 的教训不能只写成案例答案。仓库提供一套**通用**的 Phase 0 预检：

- [`templates/intent-decision-gap.md`](../../templates/intent-decision-gap.md)：资产/索引类、阶段产物类、异步事件/批量长任务类的通用决策维度、事实来源、风险/fatal 区分、N/A 证据纪律。
- [`runner/decision_gap_guard.py`](runner/decision_gap_guard.py)：`scan` 判断需求是否触发缺口；`audit` 检查模型输出是否覆盖适用维度，并抓「无仓库证据的 N/A」。
- [`tests/test_intent_decision_guard.py`](../../tests/test_intent_decision_guard.py)：正例（应识别）与反例（不应机械追问）的自动化测试。

```bash
python3 eval/intent/runner/decision_gap_guard.py scan --requirement-file req.txt
python3 eval/intent/runner/decision_gap_guard.py audit \
  --requirement-file req.txt --output-file answer.md
```

`prepare` 已把上述通用维度注入盲测提示，并要求输出 `已核对：…` 行逐项覆盖或标 N/A；N/A 必须带仓库证据，否则按未决决策提问。**规则测试通过 ≠ 模型盲测通过**；两者在报告中必须分开统计。

独立模型运行（未设置模型命令时明确 NOT EVALUATED）：

```bash
INTENT_MODEL_CMD='<读 stdin 的模型命令>' INTENT_MODEL_NAME='<模型名>' \
  python3 eval/intent/runner/run_blind.py --suite holdout
```

该 runner 不读取答案键；未运行前不得写通过率。

两套配置分别验收：

```bash
# 通用配置：不加载 override
INTENT_RUNS_DIR=eval/intent/runs/generic-v7 \
  python3 eval/intent/runner/intent_eval.py validate --suite blind \
  --scorecard eval/intent/scorecard-generic-v7.md

# 生产配置：加载 .grill-overrides.md
python3 eval/intent/runner/intent_eval.py validate --suite blind
```

通用配置结果见 [`scorecard-generic-v7.md`](scorecard-generic-v7.md) 与 [`docs/testing/acceptance-report-generic-intent.md`](../../docs/testing/acceptance-report-generic-intent.md)；生产配置见 [`scorecard.md`](scorecard.md)。

## intent-v2：独立运行 + 独立评分 + 硬失败

`eval/intent/datasets/intent-v2/` 是新的 8 类覆盖数据集（8 dev + 9 holdout，**小样本/smoke test**）：

```bash
# 1) 数据集/标签隔离/冻结输入 hash
python3 eval/intent/runner/intent_dataset.py check \
  --dataset-dir eval/intent/datasets/intent-v2

# 2) 只运行模型（不读 labels；未设置模型命令/端点 ⇒ NOT EVALUATED，退出 2）
INTENT_MODEL_CMD='<读 stdin 的模型命令>' INTENT_MODEL_NAME='<模型名>' \
  python3 eval/intent/runner/run_blind.py \
    --dataset-dir eval/intent/datasets/intent-v2 --split holdout

# 2b) 只跑隔离探针：未提供 --sandbox-cmd ⇒ NOT VERIFIED，退出 2
python3 eval/intent/runner/run_blind.py \
  --dataset-dir eval/intent/datasets/intent-v2 --split holdout --probe

# 3) 独立评分（scorer 是唯一读取 labels 的步骤）
python3 eval/intent/runner/intent_score.py score \
  --dataset-dir eval/intent/datasets/intent-v2 --split holdout \
  --runs-dir eval/intent/runs/intent-v2/holdout \
  --independence <independence.json> \
  [--human-scorecard eval/intent/scorecard-v2.md] \
  [--judge-cmd '<judge 命令>' --calibration <calibration.json>] \
  --out-json <report.json> --out-md <report.md>

# 4) 基线 vs 候选
python3 eval/intent/runner/intent_score.py compare \
  --baseline <baseline.json> --candidate <candidate.json> \
  --out-json <compare.json> --out-md <compare.md>
```

**独立性证据**（`independence.json`）至少包含：`run_by`、`scored_by`（不得相同）、`model_receives_labels=false`、`scorer_reads_labels=true`。缺它 ⇒ `NOT EVALUATED`。
**标签审核门槛（fail-closed）**：数据集 manifest 的 `labels_review_status` 与**每条**标签的
`review_status` 必须都是显式 `approved`，且带 `reviewer` / `reviewed_at`；任何 draft / reviewed /
frozen、审核人缺失、案例 ID 重复、labels 或输入 hash 不匹配 ⇒ 评分器只输出 `NOT EVALUATED`
（不是 FAIL，也不是 PASS）。报告新增 `label_eligibility` 与 `layers` 字段，分别记录
“确定性 rubric 执行 / 标签资格 / 盲测隔离 / 独立评分 / 语义评估”。
**评分来源**：人工评分卡或**已校准** judge 才能给出语义结论；只有确定性 rubric 时，指标只作诊断，`verdict=NOT EVALUATED`。
**硬失败**：`hard_fail_on_miss` / `hard_fail: true` 的权限、安全、迁移、分布式、不可逆风险遗漏，不能被其他高分或人工 PASS 抵消。
**Judge**：未与人工标注对照校准前，只能标为 `assistive_uncalibrated`，不得作为独立验收结论。
**盲测隔离**：`run_blind.py` 把模型命令放进只含 `prompt.txt` 的临时工作目录，并运行隔离探针实测
相对/绝对路径能否读到标签与答案键。没有 OS 级沙箱（`--sandbox-cmd`）时，同用户进程仍可读绝对路径
⇒ 运行 manifest 标 `independence_status: NOT VERIFIED`，评分器据此输出 `NOT EVALUATED`。
自报的 `model_receives_labels: false` **不是**隔离成立的充分证据。
**compare**：只有双方报告都 `status=EVALUATED`、`label_eligibility=approved`、`isolation.verified=true`
且 dataset/split 相同时才给 `comparison_status=EVALUATED`；否则退出 2，差异只作诊断。
**当前状态**：[`scorecard-v2.md`](scorecard-v2.md) 为 `NOT EVALUATED` —— 标签未审核、
没有真实模型运行、独立评分与已验证隔离；不得声称意图识别能力已提升。

## intent-v3：候选新样本（未审核）

`eval/intent/datasets/intent-v3/` 新增 **3 dev + 9 holdout** 的新写需求，覆盖 8 个既有类别 +
`non-functional-requirements`（SLA / 延迟 / 降级 / 容量）。标签由本 agent 草拟（`draft`），
编写者与标签作者同源，**不构成独立标注**；当前评测资格同样为 `NOT ELIGIBLE`。
逐类数量、新旧样本口径与审核清单见 [`datasets/STATS.md`](datasets/STATS.md) 与
[`intent-v3/README.md`](datasets/intent-v3/README.md)。

## 真实模型运行入口：ZCode / DeepSeek

**接口现状（2026-11-25 实测）**：ZCode 桌面版**没有** PATH 上的 `zcode` CLI，应用包内无 `bin`
入口，也没有本地监听端口；`~/.zcode/cli/exec/` 是内部会话日志，不是批量任务/导出接口。
可用入口是 ZCode 配置里的 **Anthropic 兼容 provider**（实测：`name=deepseek`，
`endpoint=https://api.deepseek.com/anthropic`，`model=deepseek-flash`）。

```bash
# 0) 只打印非敏感配置（provider / endpoint / model / CA 路径；不打印 key）
python3 eval/intent/runner/zcode_model_adapter.py --info

# 1) 真实运行：从 stdin 读 prompt，调用已配置 provider（key 只在内存中使用）
INTENT_MODEL_CMD="python3 $(pwd)/eval/intent/runner/zcode_model_adapter.py" \
INTENT_MODEL_NAME='deepseek-flash' \
INTENT_RUN_BY='<运行者标识>' \
INTENT_MODEL_MAX_TOKENS=8000 \
python3 eval/intent/runner/run_blind.py \
  --dataset-dir eval/intent/datasets/intent-v3 --split holdout \
  --case H01 --runs-dir eval/intent/runs/intent-v3/holdout

# 2) 独立评分（另一个步骤；缺独立性证据 ⇒ NOT EVALUATED）
python3 eval/intent/runner/intent_score.py score \
  --dataset-dir eval/intent/datasets/intent-v3 --split holdout \
  --runs-dir eval/intent/runs/intent-v3/holdout \
  --independence <independence.json> \
  --out-json <report.json> --out-md <report.md>
```

配置来源：`INTENT_ZCODE_CONFIG`（默认 `~/.zcode/v2/config.json`）、`INTENT_ZCODE_PROVIDER`
（默认 `deepseek`）、`INTENT_ZCODE_MODEL`、`INTENT_ZCODE_BASE_URL`、`INTENT_ZCODE_API_KEY`、
`INTENT_ZCODE_CA_BUNDLE`（内网代理 CA；默认优先 certifi / 系统 bundle）。**适配器不会打印或写入
API Key**；错误信息会脱敏。`deepseek-flash` 是推理型模型，`max_tokens` 过小可能只返回思考内容；
评测建议 ≥ 8000。

`--case` / `--limit` 只用于 smoke 子集；**子集运行永远不能判 PASS**（其余案例计为缺输出）。
运行与评分必须是两个步骤；若同一执行者既跑又评，`independence_status` 只能是 `NOT VERIFIED`。
本次实测 1 条（H01）：运行与导入成功，但因标签 draft、隔离 NOT VERIFIED、同一执行者评分，
最终仍是 `NOT EVALUATED`（详见 `docs/testing/acceptance-report-intent-eval-hardening.md`）。

## OS 级隔离（macOS sandbox-exec）与状态机

本轮实测：Docker daemon 不可用；`/usr/bin/sandbox-exec` 可用。`zcode_sandbox.py` 生成严格白名单
profile（只允许沙箱根、系统运行时与网络，拒绝 `/Users`、keychain、`/private/etc/ssh`），
并把适配器放入沙箱根；API Key 仅经环境变量传入。

```bash
python3 eval/intent/runner/zcode_sandbox.py setup --root /Users/Shared/intent-sandbox
python3 eval/intent/runner/zcode_sandbox.py check --root /Users/Shared/intent-sandbox \
  --label "$(pwd)/eval/intent/datasets/intent-v3/holdout/labels.json"
```

`check` 的 `independence_status=VERIFIED` 才表示相对与绝对读取都被阻断。运行完整 holdout：

```bash
# 外层只负责把 key 放进环境，不打印
eval "$(python3 - <<'PY'
import os, shlex, sys
sys.path.insert(0, "eval/intent/runner")
import zcode_model_adapter as Z
p = Z.resolve_provider(os.path.expanduser("~/.zcode/v2/config.json"), "deepseek")
print("export INTENT_ZCODE_API_KEY=" + shlex.quote(p["api_key"]))
print("export INTENT_ZCODE_BASE_URL=" + shlex.quote(p["base_url"]))
print("export INTENT_ZCODE_MODEL=" + shlex.quote(p["model"]))
PY
)"
TMPDIR=/Users/Shared/intent-sandbox/tmp \
INTENT_MODEL_CMD="sandbox-exec -f /Users/Shared/intent-sandbox/profile.sb python3 /Users/Shared/intent-sandbox/zcode_model_adapter.py" \
INTENT_MODEL_NAME=deepseek-flash INTENT_RUN_BY='<runner>' INTENT_MODEL_MAX_TOKENS=16000 \
python3 eval/intent/runner/run_blind.py --dataset-dir eval/intent/datasets/intent-v3 --split holdout \
  --runs-dir <runs> --sandbox-probe-cmd "sandbox-exec -f /Users/Shared/intent-sandbox/profile.sb"
```

**状态机**：`intent_status.py` 把运行（RUN_NOT_STARTED/PARTIAL/COMPLETE）、标签（LABELS_NOT_APPROVED/
APPROVED）、评分（SCORING_NOT_STARTED/PARTIAL/COMPLETE）、独立性、隔离与总体（NOT EVALUATED/EVALUATED）
分开输出并逐项给原因。

**审核/盲评**：`intent_review.py` 生成标签审核包与匿名评分包；导入校验会拒绝模板/缺审核人/
hash 不符/reviewer=runner/标签未批准。Agent 不得自行把 draft 改成 approved。

**人工审批门禁**：`intent_gate.py` 在自动流程后生成审批请求，由人类对 `run` / `labels` /
`scoring` / `final` 做 `approve` 或 `reject`：

```bash
python3 eval/intent/runner/intent_gate.py request \
  --dataset-dir eval/intent/datasets/intent-v3 --split holdout \
  --runs-dir <runs> --score-report <report.json> --out <gate-dir>
python3 eval/intent/runner/intent_gate.py decide \
  --request <gate-dir>/gate-request.json --gate run \
  --decision approve --reviewer '<human-id>' --reason '<理由>' --out <gate-dir>
```

宿主探测（决定弹窗还是回退）：

```bash
python3 eval/intent/runner/intent_gate.py host
```

`host=zcode` 时 Agent 应调用结构化提问工具弹窗审批；cursor/claude-code/codex 未验证则回退到
`gate-request` + chat/CLI；CI 保持 `BLOCKED`。非 TTY 环境可用 `decide-interactive` 会被拒绝。

身份认证（默认 `none`，现有决定均为 `identity_verified=false`）：

```bash
# HMAC：token 绑定 request/gate/decision，带 nonce/过期；密钥只在环境变量
INTENT_GATE_HMAC_SECRET='<secret>' python3 eval/intent/runner/intent_gate.py decide ... \
  --identity-verifier hmac --identity-token token.json --require-verified-identity

# OIDC/GitHub：外部验证器适配（必须校验 request_sha256 并返回平台账号 ID）
INTENT_GATE_IDENTITY_CMD='<verify-command>' python3 eval/intent/runner/intent_gate.py decide ... \
  --identity-verifier oidc   # 或 github；缺命令则 BLOCKED
```

没有验证器或验证失败时，`--require-verified-identity` 会拒绝 final；不会把填名字当成已认证。

规则：`reviewer` 不得等于 runner；`run` 仅在 `RUN_COMPLETE` 时可批准；`labels` 必须附逐条
`review.json` 并通过 dry-run；`final` 仅在 `overall=EVALUATED` 时可批准；`reject` 必须写理由。
决定只追加到 `decisions.json`，不改写运行/评分证据。Agent 不代替人类决定。

## 纪律

1. runner **不判**「模型意图识别通过」；只校验资料完备与记录齐全。
2. 缺行、缺 run 记录、verdict 越域或无依据 ⇒ 非零退出且**不输出通过率**。
3. 判分依据里出现「格式校验通过 / fixture 通过 / 静态检查通过」⇒ 视为冒充，判失败。
4. `legacy` 套件（18 条）期望可见，**不计入盲测通过率**；它的角色是剧本一致性回归。
5. 报告必须注明模型、提示词、仓库 revision、评审人与 `isolation` 级别；通过率只在该隔离声明内成立。**不以用户签字作为完成前置**。
