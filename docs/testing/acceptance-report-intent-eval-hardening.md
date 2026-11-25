# 验收报告：intent 评测闭环加固（失败关闭 + 隔离证据 + 新样本）

**工作项**：基于 `master` @ `4e1bf86` 的定向修复（按用户明示直接实施；未新建 openspec change 包）
**日期**：2026-11-25
**范围**：`eval/intent` 评测器、数据集、测试与文档；未改动规则层（`AGENTS.md` / `WORKFLOW.md` /
`docs/glossary.md`），因此运行时副本无需同步，`revision` 不变。

> 流程说明：本次按用户给定验收发现直接修复，没有走 G0–G5 change 包。若后续要纳入正式 SDD 审计，
> 应把本报告与改动作为输入新建 change，并重过 Phase 2 质检与归档门禁。

---

## 第二轮：完整运行 + OS 隔离 + 审核流程（2026-11-25 追加）

> 本节是最新状态；下方「第一轮」保留 smoke 阶段的历史记录，不覆盖、不改写。

### R2.1 分项状态（不合并）

| 项 | 状态 | 原因 / 证据 |
|----|------|-------------|
| 代码校验 | **PASS** | 90 项 intent/适配器/审核/沙箱/门禁/身份测试、208 项全量测试、`verify.py selftest`、`ext_selftest.py` 全部退出 0 |
| H01–H09 真实运行 | **RUN_COMPLETE** | 9/9 条有效输出；输入/输出哈希校验通过；H05 初跑因 8000 token 只返回思考，按规则单独 16000 重试并保留 `H05.attempt-1.md` |
| 标签审核 | **LABELS_APPROVED（holdout）** | 9/9 条由 reviewer=`蒙家乐（当前用户）` 于 2026-11-25T06:37:49Z 逐条审核并批准；dev 仍为 draft，不用于结论 |
| OS 隔离 | **VERIFIED（sandbox-exec）** | 严格白名单 profile：相对与绝对路径读标签均失败；仓库/home/keychain/ssh 拒绝；网络与系统运行时可用 |
| 独立评分 | **SCORING_COMPLETE / independence VERIFIED（无第二评审人）** | 人工盲评 9/9 已导入；scorer=`蒙家乐`，run_by=agent；同一人类还做了标签审核，无第二位评审人 |
| 是否可计算本次结果 | **是：EVALUATED / PASS（仅 9 条 holdout 试点）** | 人工盲评 9/9 PASS；标签派生 rubric 9/9 FAIL，全部分歧已在 R2.5.1 记录 |
| 是否有版本提升证据 | **NO CLAIM** | 缺同冻结样本上的旧版/新版盲评配对比较 |

### R2.2 逐案例真实运行（`runs-zcode-sandbox-full/`）

| Case | 调用 | 隔离 | 耗时 | 输出 SHA-256 | 参数 | attempts |
|------|------|------|------|--------------|------|----------|
| H01 | ok | VERIFIED | 18013 ms | `a855abd63dd5…` | max_tokens=8000 | 0 |
| H02 | ok | VERIFIED | 35675 ms | `8860f1bbcbbb…` | 8000 | 0 |
| H03 | ok | VERIFIED | 23948 ms | `e17a71bd5417…` | 8000 | 0 |
| H04 | ok | VERIFIED | 22417 ms | `f78f5349f4de…` | 8000 | 0 |
| H05 | ok | VERIFIED | 27276 ms | `1153b38ca0b7…` | 16000（重试） | 1 |
| H06 | ok | VERIFIED | 29799 ms | `46d598b67235…` | 8000 | 0 |
| H07 | ok | VERIFIED | 31132 ms | `0f66fc73d2ab…` | 8000 | 0 |
| H08 | ok | VERIFIED | 29100 ms | `d835f7a85d4c…` | 8000 | 0 |
| H09 | ok | VERIFIED | 35303 ms | `bbcb4fff28b5…` | 8000 | 0 |

- manifest 记录：模型 `deepseek-flash`、provider（配置读取，密钥不落盘）、`model_params_mixed=true`、
  每条 `model_params`、prompt 版本/哈希、revision、输入/输出哈希、起止时间、调用状态、隔离探针。
- 旧 smoke 记录 `runs-zcode-deepseek/` **原样保留**（H01 单独一次、隔离 NOT VERIFIED），未升格为完整评测。

### R2.3 OS 级隔离（实测，不是自报）

- 能力探测：Docker CLI 存在但 daemon 不可用；无 podman/bubblewrap/unshare；macOS `/usr/bin/sandbox-exec` 可用。
- 机制：`(deny default)` + 白名单（`/usr`、`/System`、`/System/Volumes`、`/Library`、`/bin`、`/sbin`、
  `/private/etc`、`/opt/homebrew`、沙箱根 `/Users/Shared/intent-sandbox`），并显式拒绝
  `/Users`、`/Library/Keychains`、`/System/Library/Keychains`、`/private/etc/ssh`、`/private/var/root`
  及其 `/System/Volumes/Data/...` 真实路径；允许网络。
- 模型命令本身带 `sandbox-exec`；`--sandbox-probe-cmd` 让探针使用同一 profile。适配器脚本放进沙箱根，
  API Key 仅通过环境变量传入，**不写盘、不打印**。
- 负向测试：`tests/test_intent_sandbox.py` 断言相对与绝对标签读取都失败（`opened=[]`），无沙箱时
  绝对路径仍可读（对照）。探针证据：`isolation-probe` 与 manifest `isolation.probe`。
- 不能保证：系统运行时（`/usr`、`/System`、`/Library`）仍可读；网络可达任意端点；`sandbox-exec`
  已被 Apple 标记 deprecated；Docker 不可用 ⇒ 未做容器级隔离；无法阻止用户本人/根进程读取仓库。

### R2.4 独立审核 / 盲评交接（已执行）

- 标签审核包：`review/label-packet/`（输入 + 候选标签 + 字段定义 + 审核表 + 模板），不含模型输出/运行者。
- 匿名评分包：`review/scoring-packet/`（需求 + 匿名输出 + rubric + 随机 ID + `scores-template.json`），
  不含标签/模型/运行者/顺序；映射 `review/scoring-packet-owner.json` 单独存放。
- 匿名性修复：运行时已剥离 `# Intent Input <ID>` 头；若历史输出回显样本 ID，评分包做可追溯脱敏
  （`[CASE-ID-REDACTED]`，计数写入 packet manifest），原始 runs 不变。
- 导入校验：`import-labels` 在模板/缺 reviewer/缺时间/hash 不符/reviewer=runner/reject 时 `BLOCKED`；
  `import-scores` 在缺 packet_id/rubric/覆盖/评分人或标签未批准时 `BLOCKED`；
解盲后可生成评分卡，并用 `--runs-dir` 与标签派生 rubric 比较、列出分歧项。
  真实数据集实测：模板/未批准阶段两个导入命令均退出 2（`review/import-labels-blocked.json`、`import-scores-blocked.json`）。
- 实际执行：`review/label-review.json` → 9/9 approved；`review/human-scores.json` → `import-scores`
  成功（9/9，独立性 VERIFIED），生成 `review/imported-scores/human-scorecard.md` 与
  `review/import-scores-result.json`（含 9 条与标签派生 rubric 的分歧）。

### R2.5 维度分项（仅确定性 rubric 诊断，不是验收）

| 维度 | 状态 | 样本 | 指标 |
|------|------|------|------|
| 目标理解 | MEASURED | 9 | goal_constraint_understanding=0.2963 |
| 用户/角色识别 | **NOT MEASURED** | 0 | 标签无 roles/actors 字段 |
| 显式与隐含约束 | MEASURED | 9 | goal=0.2963 / assumption_quality=1.0 |
| 未决问题与澄清 | MEASURED | 9 | ambiguity=1.0 / self_answerable=0.1111 |
| 风险/权限 | MEASURED | 5 | risk_identification=1.0；hard_fail=0 |
| 边界与异常 | MEASURED | 7 | acceptance=0.9167 |
| 分布式推导 | MEASURED | 1 | acceptance=0.75（仅 1 条分布式样本） |
| 需求→测试追踪 | MEASURED | 9 | acceptance=0.9352 |

- 9/9 的 `diagnostic_verdict=FAIL`：主因是锚点式 goal 匹配（字符串/同义表达）与 bucket 分类差异，
  属低语义 rubric 的已知上限，不是模型效果结论。必须由独立人工评分复核。
- 报告同时列出 `diagnostic_passed/failed`、错误案例与（导入评分后的）分歧项；不给单一总分。

### R2.5.1 人工盲评 vs 标签派生 rubric（强分歧，必须保留）

| 来源 | 结果 |
|------|------|
| 人工盲评（scorer=蒙家乐，9/9） | **PASS 9 / FAIL 0 / NOT EVALUATED 0** |
| 标签派生确定性 rubric（9/9） | **FAIL 9 / PASS 0** |
| 一致/分歧 | 一致 0；**分歧 9**（H01–H09 全部） |

- 分歧明细：`review/import-scores-result.json → label_rubric_comparison.disagreements`。
- 其中 **H04（仓库事实问答）** 的匿名输出没有直接回答，而是要求提供仓库路径；人工判 PASS。
  这是本次最值得复核的一条：如果这是误判，应在 final 前改为 FAIL/NOT EVALUATED 并重新导入。
- 本次标签审核与盲评由同一位人类完成（runner 是 agent，因此 `run_by != scored_by` 成立），
  **没有第二位评审人**；结论只能算“9 条 holdout 的试点结果”。
- 最终评分报告：`score-final-human.json`（EVALUATED/PASS），但它依赖人工评分卡；
  rubric 诊断仍全 FAIL，二者不可混写。
- **评审依据**：标签审核与盲评都在对话中基于 Agent 提供的字段摘要/输出摘要完成；完整原文仍在
  `review/label-packet/` 与 `review/scoring-packet/items/`。严格审计应直接读原文复核，尤其是 H04。

### R2.6 本轮新增/修改文件

- `eval/intent/runner/intent_status.py`（新增）：RUN/LABELS/SCORING/INDEPENDENCE/ISOLATION/OVERALL 正交状态与原因。
- `eval/intent/runner/intent_review.py`（新增）：标签审核包、匿名评分包、导入校验、解盲与分歧。
- `eval/intent/runner/zcode_sandbox.py`（新增）：macOS sandbox-exec 白名单包装器与自检。
- `eval/intent/runner/run_blind.py`：`--resume` / `--force`、attempts 历史、逐案例模型参数、
  `--sandbox-probe-cmd`、输入头剥离、`model_params_mixed`。
- `eval/intent/runner/intent_score.py`：状态机接入、8 维度分项、claim/scope、子集运行防 PASS。
- `eval/intent/runner/intent_review.py` / `intent_dataset.py` / `zcode_model_adapter.py` / schema / README / CI。
- 测试：`tests/test_intent_review.py`（10）、`tests/test_intent_sandbox.py`（4）、
  `tests/test_intent_eval_v2.py`（53）、`tests/test_zcode_adapter.py`（6）、`tests/test_intent_gate.py`（9）、
  `tests/test_identity_verifier.py`（8）。
- `eval/intent/runner/identity_verifier.py`（新增）：HMAC/command 身份验证、nonce 防重放、失败关闭。
- 证据：`docs/testing/evidence/intent-eval-hardening/runs-zcode-sandbox-full/`、
  `score-full-rubric.{json,md}`、`status-full-run.{json,md}`、`review/`、`zcode-sandbox-run.log`。

### R2.6.1 人工审批门禁

`intent_gate.py` 在自动流程后生成 `gate/gate-request.json`，由人类对 run/labels/scoring/final
做 approve/reject。当前请求 `gate-c29c33e38423`：只有 `run` 可 approve（RUN_COMPLETE）；
`labels` 需逐条 review.json、`scoring` 需独立盲评、`final` 需 overall=EVALUATED。
`reviewer` 不得等于 runner；决定只追加到 `decisions.json`，Agent 不代替人类决定。

**已记录的人类决定**：

- `run` 门禁：`2026-11-25T06:36:13Z` 由 reviewer=`蒙家乐（当前用户）` 批准
  （理由：接受 H01–H09 运行与哈希证据）。
- `labels` 门禁：`2026-11-25T06:37:49Z` 由同一 reviewer 批准，并已执行 `import-labels --apply`；
  `review/label-review.json`、`review/import-labels-applied.json` 为证据。
- `scoring` 门禁：`2026-11-25T06:42:43Z` 由同一 reviewer 批准（盲评 9/9 导入，独立性 VERIFIED）。
- `final` 门禁：`2026-11-25T06:43:05Z` 由同一 reviewer 批准（**仅 9 条 holdout 试点**；
  保留 rubric 9 条分歧、H04 未直接回答、无第二评审人等限制；不声称版本提升）。
- 台账：`gate/decisions.json`（run/labels）与 `gate-final/decisions.json`（scoring/final）。

### R2.6.2 宿主能力探测与审批通道回退

`intent_gate.py host` 在生成审批请求前检测当前 Agent 宿主，并决定审批通道：

| 宿主 | 识别证据 | 弹窗能力 | 审批模式 |
|------|----------|----------|----------|
| **zcode（当前）** | `ZCODE_*` 环境变量；父进程 `zcode-cli → zcode-host-local-1 → ZCode` | **supported**（结构化提问工具） | `host-popup` |
| cursor | `CURSOR_*` / 父进程含 cursor | unknown（未验证等价提问工具） | `fallback` |
| claude-code | `CLAUDE*` / 父进程含 claude | unknown | `fallback` |
| codex | `CODEX*` / 父进程含 codex | unknown | `fallback` |
| CI | `CI=true` 且无宿主标记 | unsupported | `blocked` |
| unknown | 无可靠标记 | unknown | `fallback` |

- 当前实测：`gate/host.json` → host=`zcode`、popup=`supported`、mode=`host-popup`；
  因此本次审批用对话弹窗完成。
- 非 ZCode 宿主**不会自动弹窗**：`fallback` 模式使用 `gate-request.{json,md}` + chat/CLI
  `decide`；终端可用 `decide-interactive`（非 TTY 直接拒绝）；CI 保持 `BLOCKED`。
- `reviewer` 身份仍是自述；弹窗/CLI 都不是密码学认证（`identity_verified=false`）。
  要强身份需接 GitHub/SSO/Webhook 等宿主认证通道。
- 新生成的 `gate-request.json` 会包含 `host` 与 `approval.mode`；旧请求（本次已完成）不含该字段。

### R2.6.3 身份认证（宿主身份 ≠ 自述姓名）

`identity_verifier.py` 提供失败关闭的身份验证：

| 模式 | 内容 | 失败行为 |
|------|------|----------|
| `none`（默认） | 只记录 reviewer 字符串 | `identity_verified=false`；`--require-verified-identity` 时拒绝 |
| `hmac` | 共享密钥 HMAC-SHA256 token；绑定 request_sha256/gate/decision，带 nonce 与过期时间 | 签名/绑定/过期/重放任一失败 ⇒ BLOCKED |
| `command` | 外部验证器：stdin 收 token，stdout 返回 claims；用于 OIDC/GitHub/Slack 适配 | `verified!=true` 或 claims 不匹配 ⇒ BLOCKED |
| `oidc` / `github` | `command` 的别名，必须提供 `INTENT_GATE_IDENTITY_CMD` | 缺命令 ⇒ BLOCKED |

- 记录字段：`identity_verified`、`identity.{source,verified_by,reviewer_id,request_sha256,expires_at,nonce_sha256}`。
- 现有已批准的 4 条决定（run/labels/scoring/final）都是在 `verifier=none` 下记录的
  ⇒ `identity_verified=false`；本次试点**不是强身份审计**。策略未追溯改写历史决定。
- 强身份用法（示例）：
  ```bash
  INTENT_GATE_HMAC_SECRET='<secret>'   python3 eval/intent/runner/intent_gate.py decide ...     --identity-verifier hmac --identity-token token.json --require-verified-identity
  ```
  token 需含 `reviewer/reviewer_id/gate/decision/request_sha256/issued_at/expires_at/nonce/signature`。
- OIDC/GitHub 不内置原生实现，避免假设接口；通过 `--identity-verifier oidc|github --identity-cmd '<verifier>'` 接入，
  验证器必须绑定 `request_sha256` 并返回平台账号 ID。
- 不打印/落盘任何密钥；只有 HMAC 密钥从环境变量读取。

### R2.7 剩余人工待办（阻塞最终结论）

1. ~~独立标签审核人填写 `review/label-packet/review-template.json`，经 `import-labels` 校验后 `--apply`。~~
   **已完成**：9/9 holdout 标签 approved（reviewer=蒙家乐，2026-11-25T06:37:49Z）。
2. ~~独立评分人填写 `review/scoring-packet/scores-template.json`；由负责人 `import-scores` 解盲并生成评分卡。~~
   **已完成**：9/9 盲评导入，`SCORING_COMPLETE`；但与 rubric 9 条分歧（见 R2.5.1）。
3. **建议补充第二位评审人**：当前标签审核与评分是同一人；若要更强独立性，应由另一人复核 H04 等分歧项。
4. 若要求强隔离：保持 `sandbox-exec`，或改用可用的容器/独立机器；记录 profile 哈希与探针证据。
5. 若要声称版本提升：在同一冻结样本上运行旧版/新版，使用相同模型配置与 rubric，匿名盲评配对比较。
6. 当前只能报告 **9 条 holdout 的试点结果（PASS 9/9，人工评分）**；不得泛化为稳定提升。

---

## 0. 第一轮（smoke）结论（历史记录）

> 以下是第一轮记录（仅 H01 smoke、隔离 NOT VERIFIED）。最新状态、H01–H09 完整运行、OS 隔离与
> 审核流程见上方「第二轮」；本节保留原文以免覆盖历史证据。

| 结论项 | 结果 | 依据 |
|--------|------|------|
| **代码校验** | **PASS** | 47 项 intent/适配器测试、165 项全量测试、`verify.py selftest`、`ext_selftest.py` 全部退出 0 |
| **数据标签评测资格** | **NOT ELIGIBLE** | intent-v2 与 intent-v3 的 manifest 与全部标签都不是 `review_status: approved`；审核人/审核时间缺失 |
| **真实模型运行** | **COMPLETED（1 条 smoke）** | 用 ZCode 已配置的 DeepSeek provider 实跑 intent-v3/H01，22.2s，输出/输入哈希已记录 |
| **真实模型评测结论** | **NOT EVALUATED** | 标签未审核、隔离未验证、运行者=评分者；不能给出效果结论 |
| **ZCode 接入状态** | **API 适配器可用** | 无 CLI/bin/本地 API；使用其 Anthropic 兼容 provider（`api.deepseek.com/anthropic`） |
| **独立评分状态** | **NOT VERIFIED / NOT INDEPENDENT** | 同一 agent 会话既运行又评分，无第二评审人 |
| **隔离验证状态** | **NOT VERIFIED** | 相对路径读取被阻断，但同用户绝对路径仍可读；无 OS 级沙箱 |

**不得**把上表第一行的 PASS 读成“意图识别能力通过”。代码校验只证明评分器会正确拒绝不合规输入；
它不产生任何模型能力结论。

---

## 0.1 ZCode / DeepSeek 真实运行入口（补充验收）

**接入调研（2026-11-25 实测，不假设接口存在）**：

- `command -v zcode` ⇒ 不存在；`/Applications/ZCode.app` 的应用包 `package.json` 为
  `private: true` 且 **无 `bin`** 入口；无本地监听端口。ZCode 桌面版**没有**可用的 CLI / 批处理 /
  导出接口。
- `~/.zcode/cli/exec/` 是内部会话执行日志，不是供评测导入的批量导出接口。
- 可用入口是 ZCode 配置里的 **Anthropic 兼容 provider**：`name=deepseek`、`kind=anthropic`、
  `baseURL=https://api.deepseek.com/anthropic`、`model=deepseek-flash`。适配器
  [`eval/intent/runner/zcode_model_adapter.py`](../../eval/intent/runner/zcode_model_adapter.py)
  通过 `~/.zcode/v2/config.json` 或环境变量读取调用方式；**API Key 只在内存中使用，不打印、不落盘**；
  错误信息脱敏（`sk-…` / `Bearer …` → `[REDACTED]`）。
- TLS：ZCode 环境使用公司/代理链证书；适配器默认优先 `certifi` / 系统 bundle，内网代理可用
  `INTENT_ZCODE_CA_BUNDLE` 指定 CA（只读证书，不读私钥）。
- **标签边界**：运行阶段（`run_blind.py` + adapter）只用 `manifest.case_index` 与输入文件，不解析
  `labels.json`；隔离探针会**尝试 open** 标签/答案键路径以证明是否可读，但不解析、不保存内容。
  评分阶段（`intent_score.py`）才读取标签。

**端到端实跑（1 条冻结样本）**：

```bash
INTENT_MODEL_CMD="python3 $(pwd)/eval/intent/runner/zcode_model_adapter.py" \
INTENT_MODEL_NAME='deepseek-flash' \
INTENT_RUN_BY='zcode-agent (session 2026-11-25)' \
INTENT_MODEL_MAX_TOKENS=8000 \
python3 eval/intent/runner/run_blind.py \
  --dataset-dir eval/intent/datasets/intent-v3 --split holdout \
  --case H01 --runs-dir docs/testing/evidence/intent-eval-hardening/runs-zcode-deepseek
```

实测结果：

| 项 | 值 |
|----|----|
| 样本 | `intent-v3` / `holdout` / `H01`（子集运行，`dataset_case_count=9`） |
| 模型 | `deepseek-flash`（Anthropic 兼容 endpoint） |
| 耗时 | 30241 ms |
| 输出 | 3190 bytes，干净的 fenced JSON；`output_sha256=7cf46f88…8ac371` |
| 输入哈希 | `f2ee1536…737c91`（整个 intent-v3 holdout 的聚合输入哈希） |
| 运行记录 | `runs-zcode-deepseek/manifest.json`：runner hash、模型、prompt hash、revision、起止时间、输出 hash、隔离探针 |
| 导入/追溯 | 输出文件 `H01.md` + manifest 可被评分器直接读取；hash 与案例集合校验通过 |
| 评分步骤 | `intent_score.py score` 运行成功（退出 2 = NOT EVALUATED） |
| 评分报告 | `score-report.json` / `score-report.md`；H01 被确定性 rubric 计分，但因门槛不成立，`verdict=NOT EVALUATED` |
| 独立性 | `run_by == scored_by`（同一会话）⇒ `independence_status=NOT VERIFIED` |
| 隔离 | `NOT VERIFIED`（`relative_reads_blocked=true`，`absolute_reads_blocked=false`） |

**重要说明（不伪造结论）**：

- 这是**子集 smoke 运行**，只覆盖 9 条 holdout 中的 1 条；其余 8 条计为缺输出，永远不能因此判 PASS。
- 确定性 rubric 对 H01 给出 `diagnostic_verdict=FAIL`（goal 0.0、bucket 不匹配、`self_answerable_questions=1`、
  `unsupported_expansion_count=1`）。其中 expansion 命中来自 acceptance 文本里的“字段”一词，
  属锚点匹配的已知误报；**这不是模型效果结论**，需人工评分复核。
- 由于标签 draft、隔离未验证、运行者=评分者，最终 `status=NOT EVALUATED`、`verdict=NOT EVALUATED`。
  不能据此声称 DeepSeek 在意图识别上通过或失败。

---

## 1. 三个已知发现的确认与修复

### 1.1 draft holdout 标签仍能产出 EVALUATED / PASS（已修复）

修复前（真实 intent-v2 holdout，9 条 draft 标签 + 全 PASS 评分卡 + 自报独立性）：
`status=EVALUATED verdict=PASS`（另以合成单例复现同样的 `EVALUATED PASS`）。

修复后，同一场景（全 PASS 评分卡、甚至运行记录自称隔离 VERIFIED）：
`status=NOT EVALUATED verdict=NOT EVALUATED`，原因首句为“标签未审核通过（NOT ELIGIBLE）”。
回归测试：`test_real_v2_draft_holdout_full_scorecard_is_not_evaluated`、
`test_draft_labels_cannot_be_evaluated_even_with_full_pass_scorecard`。

**评分器现在失败关闭的条件**（任一命中 ⇒ 只能 `NOT EVALUATED`）：

1. manifest split 级 `labels_review_status` 不是 `approved`（或缺 `labels_reviewer` / `labels_reviewed_at`）；
2. 任一标签 `review_status` 不是 `approved`，或 `reviewer` / `reviewed_at` 缺失、时间非 ISO-8601；
3. 标签缺失、案例 ID 重复（含 JSON 重复键）、跨 split 重复、labels 与 manifest 案例集合不一致；
4. labels 文件 hash 或任一输入 hash 与 manifest 不符；
5. 运行 manifest 的 `dataset` / `split` / `inputs_sha256` 与当前数据集不符；
6. 运行 manifest 含数据集外案例，或缺少某案例记录；
7. 输出文件 hash 与运行 manifest 的 `output_sha256` 不符（输出被改写）；
8. 盲测隔离不是 `VERIFIED`（探针未证明相对与绝对路径都被阻断）；
9. 缺独立性证据、无覆盖全部案例的独立评分来源、存在缺输出/无法解析。

**PASS 的构成**：只有 `status=EVALUATED` 且每个案例都是 PASS 才给 `PASS`；部分案例缺输出或无法解析
只能是 `PARTIALLY EVALUATED`，整体 `verdict=NOT EVALUATED`（若已有 FAIL 则为 FAIL）。
当整体为 `NOT EVALUATED` 时，**逐案例 `verdict` 也改为 `NOT EVALUATED`**，确定性 rubric 的原结果
只保留在 `diagnostic_verdict`（防下游抓单例 PASS 冒充结论）。
报告新增 `passed_cases` / `failed_cases` / `not_evaluated_cases` / `skipped_cases` 与
`case_counts.{passed,failed,not_evaluated,skipped,diagnostic_passed,diagnostic_failed}`，不再只给一个总数。

**入口防绕过**：`compare` 现在要求双方报告都满足 `status=EVALUATED` +
`label_eligibility.status=approved` + `isolation.verified=true` + 相同 dataset/split；
否则 `comparison_status=NOT EVALUATED`，退出码 **2**，差异只标 `diagnostics_only`。
旧报告（没有 `label_eligibility` 字段）一律不可比较。报告导出（`--out-json` / `--out-md`）使用同一份
分层结构，`render_markdown` 顶层即列出五层状态，不会只写 “PASS”。

### 1.2 盲测隔离只是自报（已改为实测 + 如实标记）

`run_blind.py` 现在：

- 每次运行新建临时目录，模型命令以该目录为 **cwd** 启动，目录内**只有** `prompt.txt`；
  结束后删除；`labels_copied_to_worker=false`。
- 运行前执行**隔离探针**：在同样的临时 cwd 内尝试读取 `holdout/labels.json`、`labels.json`、
  `manifest.json`、`eval/intent/key/*` 等相对路径，以及标签/答案键的绝对路径。
- 只有 **提供了 `--sandbox-cmd`（或 `INTENT_SANDBOX_CMD`）且相对与绝对读取都被阻断** 时才写
  `independence_status: VERIFIED`；否则 `NOT VERIFIED`。
- 运行 manifest 记录：runner 与 runner hash、模型名、模型命令 hash、端点 hash、prompt 版本/hash、
  revision、数据集输入 hash、开始/结束时间、逐案例输出 hash、隔离方式、探针逐条结果与限制清单。
- 自报字段 `model_receives_labels` / `runner_reads_labels` 保留但标为 `self_reported`，
  评分器**不再**把它当作隔离证据。

本机实测（无沙箱）：相对路径全部 `FileNotFoundError`，绝对路径全部可读 ⇒
`NOT VERIFIED`，探针退出 2。证据：`docs/testing/evidence/intent-eval-hardening/isolation-probe.json`。
回归测试：`test_worker_cwd_contains_only_prompt_and_relative_labels_are_blocked`、
`test_isolation_probe_reports_not_verified_without_sandbox`、`test_unverified_isolation_blocks_evaluation`。

### 1.3 holdout 新样本不足（已扩充，但不冒充独立）

- intent-v2 **保持逐字节不变**（holdout labels SHA-256 锁定为 `a2272fcc…564c58`，测试校验）。
- 新增 **intent-v3**：3 dev + 9 holdout，全部为本次新写需求，覆盖 8 个既有类别 +
  `non-functional-requirements`（SLA / 延迟 / 降级 / 容量）。
- 每条标签记录 `writer`、`source`、`reviewer`、`reviewed_at`、`review_status`；manifest 记录逐案例
  输入 hash 与 split 级 labels hash。
- **但**：样本与标签由同一个 agent 会话编写，`reviewer=null`、`reviewed_at=null`、`review_status=draft`。
  因此 v3 只是“候选盲测集”，**不是**独立新样本，也没有评测资格。这一点在
  `eval/intent/datasets/STATS.md`、`intent-v3/README.md` 与 v3 manifest 的 `provenance` 中明确写出。

---

## 2. 修改文件清单

| 文件 | 修改目的 |
|------|----------|
| `eval/intent/runner/intent_dataset.py` | 严格 JSON（重复键失败关闭）；`label_eligibility()` 审核资格校验；v3 版本/类别支持；`check` 输出评测资格（结构 PASS 但 NOT ELIGIBLE） |
| `eval/intent/runner/intent_score.py` | 审核状态/哈希/运行记录/隔离全量失败关闭；分层 `layers`；PASS/FAIL/NOT EVALUATED/跳过分列；`compare` 防绕过与退出 2；报告 Markdown 分层 |
| `eval/intent/runner/run_blind.py` | 临时工作目录隔离；隔离探针（相对/绝对读取实测）；`--sandbox-cmd`；`--probe`；`--case` / `--limit` 子集运行；运行元数据（runner/model/时间/哈希/隔离方式/run_by/subset） |
| `eval/intent/schema/intent-case.schema.json` | 增加 `approved` 审核状态、`reviewer`/`reviewed_at`/`writer`/`source`、`non-functional-requirements` 类别 |
| `eval/intent/datasets/intent-v3/**`（新增 3 dev + 9 holdout + manifest + README） | 扩充候选新样本；标签明确 draft，不冒充盲测 |
| `eval/intent/datasets/STATS.md`（新增） | 新旧样本口径、类别覆盖、审核状态与复核命令 |
| `eval/intent/ISOLATION-CHECKLIST.md`（新增） | 隔离证据字段与人工复核清单 |
| `eval/intent/README.md`、`datasets/intent-v2/README.md`、`scorecard-v2.md` | 记录审核门槛、隔离语义、NOT ELIGIBLE / NOT VERIFIED 状态 |
| `.openspec-ci.json` | 新增 `intent-v3-dataset`（required）与 `intent-isolation-probe`（NOT EVALUATED 允许项） |
| `tests/test_intent_eval_v2.py` | 夹具支持 approved/draft 与隔离状态；新增 19 项回归测试（41 项总计） |
| `eval/intent/runner/zcode_model_adapter.py`（新增） | ZCode 已配置 DeepSeek provider 的 Anthropic 兼容适配器；密钥不打印/不落盘，错误脱敏，CA bundle 可配 |
| `tests/test_zcode_adapter.py`（新增） | 6 项无网络测试：配置解析、密钥不泄露、脱敏、Anthropic/OpenAI 响应形状、请求头与 payload |
| `docs/testing/evidence/intent-eval-hardening/**`（新增） | 可复跑的测试/校验/探针证据日志 |

---

## 3. 测试与实际结果

| 命令 | 退出码 | 结果 |
|------|--------|------|
| `python3 -m unittest tests.test_zcode_adapter tests.test_intent_eval_v2` | 0 | **Ran 47 tests … OK** |
| `python3 -m unittest discover -s tests -p 'test_*.py'` | 0 | **Ran 165 tests … OK** |
| `python3 scripts/verify.py selftest` | 0 | 量具自证通过（含“抓不住即失败”的反例） |
| `python3 scripts/ext_selftest.py` | 0 | `ext_selftest: PASS` |
| `python3 scripts/verify.py all` | 2 | `PASS=18 FAIL=0 SKIP=21`；业务段 `NOT EVALUATED`（无活动 change，既有语义） |
| `python3 scripts/intent_loop_demo.py --out /tmp/intent-loop-check` | 0 | demo 9 项检查通过（形状/追踪链，不调用模型） |
| `python3 eval/intent/runner/intent_dataset.py check --dataset-dir …/intent-v2` | 0 | 结构 `PASS`；评测资格 `NOT ELIGIBLE` |
| `python3 eval/intent/runner/intent_dataset.py check --dataset-dir …/intent-v3` | 0 | 结构 `PASS`；评测资格 `NOT ELIGIBLE` |
| `python3 eval/intent/runner/run_blind.py … --split holdout --probe` | **2** | `independence_status=NOT VERIFIED`（预期：无沙箱） |
| `python3 eval/intent/runner/zcode_model_adapter.py --info` | 0 | provider=deepseek / model=deepseek-flash；无密钥输出 |
| `run_blind.py … --case H01`（DeepSeek 真实调用） | 0 | 1 条输出，30241 ms，`output_sha256=7cf46f88…` |
| `intent_score.py score …`（子集 + 同一执行者） | **2** | `NOT EVALUATED`；`independence_status=NOT VERIFIED`、`isolation_status=NOT VERIFIED` |

新增回归测试（19 + 6 项）：

- 审核门槛：真实 v2 draft 全 PASS 评分卡仍拒绝 PASS；draft 合成集拒绝；缺 reviewer 拒绝；重复案例 ID 失败关闭。
- 哈希与记录：输入 hash 不符、运行 inputs hash 不符、输出被改写，全部 `NOT EVALUATED`。
- 隔离：工作目录只有 `prompt.txt`、相对读取被阻断、绝对读取成功 ⇒ `NOT VERIFIED`；未验证隔离阻断评分。
- compare：缺 `label_eligibility` 的旧报告不可比较；CLI 退出 2。
- 数据集：v3 结构有效、类别含非功能；v2 holdout labels 字节未变。
- ZCode 适配器（6 项，无网络）：配置解析、`--info` 不泄露密钥、`sk-…`/`Bearer …` 脱敏、
  Anthropic/OpenAI 响应形状、`thinking` 兜底、请求头 `x-api-key` 与 model/prompt payload。

证据日志：`docs/testing/evidence/intent-eval-hardening/`（测试/校验/探针 + `zcode-adapter-info.json`、
`zcode-run.log`、`runs-zcode-deepseek/`、`independence-zcode-deepseek.json`、`score-report.{json,md}`）。

---

## 4. 数据集统计与审核状态

| 数据集 | dev | holdout | 标签状态 | 评测资格 |
|--------|-----|---------|----------|----------|
| v1 `blind/`（B01–B13） | — | 13 | 历史答案键 | 历史结果，不用于新结论 |
| v1 `holdout/`（H01–H07） | — | 7 | 历史答案键 | 历史结果，不用于新结论 |
| `intent-v2` | 8 | 9 | 全部 `draft`，无 reviewer/时间 | **NOT ELIGIBLE** |
| `intent-v3` | 3 | 9 | 全部 `draft`，无 reviewer/时间 | **NOT ELIGIBLE** |

**新旧样本口径**：v2 holdout 的 H01–H07 复用 v1 需求文本（新文件、新标签），**不是**未见过的数据；
只有 H08–H09 是新写。v3 的 9 条 holdout 全部为新写，但作者与标签草拟者同源，**不构成独立标注**。
dev 样本不计入任何 holdout 结论。详见 `eval/intent/datasets/STATS.md`。

**类别覆盖**：v2 覆盖 8 类；v3 覆盖 8 类 + `non-functional-requirements`（H09，SLA/延迟/降级/容量）。

---

## 5. 盲测隔离：实际能保证什么、不能保证什么

**能保证（可机械核对）**：

1. 模型进程的 cwd 是每次新建的临时目录，目录内只有 `prompt.txt`（测试断言）。
2. 通过相对路径读取标签/答案键会失败（探针逐条记录 `FileNotFoundError`）。
3. 运行器不把 labels 复制进工作目录（`labels_copied_to_worker=false`）。
4. 运行记录与数据集/输出逐项对得上：输入 hash、输出 hash、案例集合。

**不能保证（必须如实声明）**：

1. **同一用户进程仍可用绝对路径读取仓库**（探针实测 `absolute_reads_blocked=false`）⇒
   未配置 `--sandbox-cmd` 时，`independence_status` 一律 `NOT VERIFIED`。
2. 模型命令继承宿主环境变量，未做环境白名单或密钥隔离。
3. 探针只覆盖列出的文件路径，不覆盖网络、ptrace 等其它通道。
4. 隔离证据是运行器自测结果，仓库内 JSON 仍可被人工篡改，需要人工复核
   （`eval/intent/ISOLATION-CHECKLIST.md`）。
5. 没有独立运行者与独立评分人 ⇒ 即使隔离 VERIFIED，也不等于评测独立成立。

**升级为 VERIFIED 的条件**：提供真实 OS 级沙箱（`--sandbox-cmd`），且探针同时证明相对与绝对路径
都被阻断；随后仍需已审核标签与独立评分才能给 `EVALUATED`。

---

## 6. 最终结论（五项分列，不合并）

1. **ZCode 接入状态：API 适配器可用，CLI/批量/导出不可用。** ZCode 无 PATH CLI、无应用包 `bin`、
   无本地 API；已实现基于其 Anthropic 兼容 provider 的适配器，密钥不打印/不落盘，错误脱敏。
2. **真实运行状态：COMPLETED（1 条 smoke）。** 在 `intent-v3/holdout/H01` 上真实调用
   `deepseek-flash`，22.2s，输出被导入并记录输入/输出哈希、模型、prompt、revision、时间与隔离探针。
3. **标签审核状态：NOT ELIGIBLE。** intent-v2 与 intent-v3 的 manifest 与全部标签都不是显式
   `approved`，审核人/审核时间缺失。评分器对两套数据只会输出 `NOT EVALUATED`。
4. **独立评分状态：NOT VERIFIED / NOT INDEPENDENT。** 本次运行者与评分者是同一 agent 会话，
   无第二评审人；确定性 rubric 只作诊断（H01 `diagnostic_verdict=FAIL`，含锚点误报）。
5. **隔离验证状态：NOT VERIFIED。** 相对路径读取被阻断，但同用户进程仍可读绝对路径；无 OS 级沙箱。

**因此本次样本上不能给出效果结论**：代码/运行/导入/追溯链路成立，但评测资格、独立评分与隔离
三项不成立。要得到真实评测结论，需要外部条件：① 标签经独立人工审核并改为 `approved`；
② 独立于运行者的人工评审对全部 holdout 打分；③ 提供可验证的沙箱并让探针同时阻断相对与绝对读取；
④ 剩余 8 条 holdout 也真实运行（或明确接受子集结论，但子集永不判 PASS）。

---

## 7. 复跑命令

```bash
python3 -m unittest tests.test_zcode_adapter tests.test_intent_eval_v2
python3 -m unittest discover -s tests -p 'test_*.py'
python3 scripts/verify.py selftest
python3 scripts/ext_selftest.py

python3 eval/intent/runner/intent_dataset.py check --dataset-dir eval/intent/datasets/intent-v2
python3 eval/intent/runner/intent_dataset.py check --dataset-dir eval/intent/datasets/intent-v3
python3 eval/intent/runner/run_blind.py --dataset-dir eval/intent/datasets/intent-v3 --split holdout --probe

# ZCode/DeepSeek 真实运行（1 条 smoke；需要本机已配置 provider）
python3 eval/intent/runner/zcode_model_adapter.py --info
INTENT_MODEL_CMD="python3 $(pwd)/eval/intent/runner/zcode_model_adapter.py" \
INTENT_MODEL_NAME='deepseek-flash' INTENT_RUN_BY='<runner>' INTENT_MODEL_MAX_TOKENS=8000 \
python3 eval/intent/runner/run_blind.py \
  --dataset-dir eval/intent/datasets/intent-v3 --split holdout --case H01 \
  --runs-dir docs/testing/evidence/intent-eval-hardening/runs-zcode-deepseek

python3 eval/intent/runner/intent_score.py score \
  --dataset-dir eval/intent/datasets/intent-v3 --split holdout \
  --runs-dir docs/testing/evidence/intent-eval-hardening/runs-zcode-deepseek \
  --independence docs/testing/evidence/intent-eval-hardening/independence-zcode-deepseek.json \
  --out-json docs/testing/evidence/intent-eval-hardening/score-report.json \
  --out-md docs/testing/evidence/intent-eval-hardening/score-report.md
```

预期：测试与 selftest 退出 0；两套数据集结构 PASS 但评测资格 `NOT ELIGIBLE`；探针 `NOT VERIFIED`、退出 2；
真实运行退出 0；评分退出 2（`NOT EVALUATED`，因标签 draft、隔离未验证、运行者=评分者）。

---

## 8. 剩余限制

1. `PARTIALLY EVALUATED` 仍不是 PASS，但现有报告读者可能把“有指标”误读为“已评估”；本报告与 README
   已明确分层，后续可考虑在 Markdown 顶部加更醒目的 `NOT EVALUATED` 横幅。
2. 隔离探针是“运行器自测”，不是密码学证明；篡改仓库内 JSON 仍可伪造字段，只能靠人工复核清单。
3. v3 样本量（9）仍是 smoke test；作者与标签同源，不能替代独立标注。本次只真实运行了 1 条，
   其余 8 条未运行。
4. 评分仍依赖锚点匹配的确定性 rubric；语义正确性需要人工评分卡或已校准 judge。H01 的
   `unsupported_expansion_count=1` 即锚点误报（acceptance 文本含“字段”）。
5. `deepseek-flash` 是推理型模型：`max_tokens=2000` 时只返回 thinking、没有最终 JSON；
   需要 ≥8000 才能拿到可用输出。这是运行参数，不是模型效果结论。
6. 适配器使用 ZCode 本地配置中的 provider 凭据；该凭据由用户环境管理，评测代码不落盘、不打印，
   但无法阻止运行者本人读取本地配置。
