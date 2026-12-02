# QC Report: approval-gate-bootstrap

**Change**: `approval-gate-bootstrap`
**结论**: `return-to-phase-1`
**返工模式**: `微调回流`
**attempt**: `3`
**审查者角色**: `project-manager-senior`（只审不修）
**isolation**: `new-context`（独立 subagent；历史 qc-report / review-report 仅作对照输入，本轮结论均以当前文件与实跑为准）
**被审产物集**: Phase 0/1：`proposal.md` / `clarify.md` / `assumptions.md` / `open-questions.md` / `design.md` / `architecture.md` / `architecture-fitness.md` / `execution-contract.md` / `tasks.md` / `risk-profile.md` / `requirements-decomposition.md` / `requirement-trace.md` / `selection-matrix.md` / `specs/approval-gate-bootstrap/spec.md` / `acceptance-samples.md` / `equivalence-inventory.md` / `acceptance-attack-list.md` / `test-strategy.md` / `constituent-depth.md` / `human-brief.md` / `evidence/{test-results,coverage-matrix,security-analysis,rollback-plan}.md` / `workpad.md` / `.openspec.yaml` / `.flow/route.json`；规则层：`AGENTS.md` / `WORKFLOW.md` / `docs/glossary.md` / `templates/approval-profile.json` / `runtime-skills/sdd/SKILL.md` / `runtime-skills/workflow-conductor/SKILL.md`；实现与测试：`eval/intent/runner/intent_gate.py` / `eval/intent/runner/identity_verifier.py` / `tests/test_intent_gate.py` / `tests/test_identity_verifier.py`；运行时副本：`~/.zcode/skills/openspec-sdd/SKILL.md` / `~/.cursor/skills/sdd/SKILL.md`。

> 硬隔离：本报告在独立 subagent 中产出，未读取实现者中间推理；历史报告只用于对照，不作为当前证据。
> 填空纪律：下方「语义对抗」三节均已填写 finding；无空节。

## 结论

**结论**：`return-to-phase-1`
**返工模式**：`微调回流`
**依据**：DoD 的六个必填条款现已齐全，R5 的 profile 缺失/篡改/宿主变化/旧请求缺 `project_root` 在**函数级**均为 `BLOCKED`，身份验证失败路径也成立。但 G2 仍不成立：① CLI `request` 在缺 profile/篡改/宿主变化等 `BLOCKED` 分支直接抛 `KeyError`（rc=1，而非声明的 rc=2 BLOCKED）；② 双向样本仍只有 5/8 个 VM；③ 边界 10 类未按 seam 建立覆盖，`P-AS-LAZY-CLASS` 的“已覆盖”声明不实，且出现活库中不存在的 `P-OTHER`；④ 可证伪证据仍无“种红 → 变红 → 回滚”的命令+实际输出；⑤ `requirement-trace.md` 仍有幽灵 AS 与“待实现”；⑥ `evidence/test-results.md` 的校验器数字与实测不一致；⑦ workpad 的 G2/G3/G4 pass 与两份报告冲突，环境戳 `@nogit` 与复算 revision 不一致。故退回 Phase 1 修规约/验收/证据/台账，再重过 G2。

## 命令与退出码（本轮实跑）

| 命令 | rc | 关键输出 |
|------|----|----------|
| `python3 -m unittest discover -s tests -p 'test_*.py'` | 0 | `Ran 216 tests ... OK` |
| `python3 -m unittest tests.test_intent_gate tests.test_identity_verifier` | 0 | `Ran 25 tests ... OK` |
| `python3 scripts/verify.py all` | 0 | `PASS=38 FAIL=0 SKIP=1`；`scope: SKIP` |
| `python3 scripts/verify.py all --strict` | **1** | `PASS=33 FAIL=5 SKIP=1`；失败：`quality-metrics` / `ambiguity-scan` / `fault-derivation` / `intake` / `trace` |
| `python3 scripts/verify.py --strict test-evidence` | 0 | `PASS`（汇总节形状已合规） |
| `python3 scripts/verify.py workpad` | 0 | 4 行门禁记录；`G4 不可复算…按语义如实报告` |
| `python3 scripts/verify.py revision` | 0 | 复算 revision = `cebaf9060f87`；两份 sdd 副本一致 |
| `python3 scripts/verify.py trace --change approval-gate-bootstrap` | 0 | 4 条 ADVISORY：INT-1 的 REQ `2`/`3` 非法；REQ-2/3 未回溯意图 |
| `python3 scripts/verify.py fault-derivation --change approval-gate-bootstrap` | 0 | 7 条 ADVISORY：`§4′ S1–S7 列不足（须 8）` |
| `python3 scripts/verify.py specs` / `copies` / `human-brief` / `completion` | 0 | 均 PASS |

### 行为探针（临时目录，未改仓库）

| 探针 | 实际结果 | 判定 |
|------|----------|------|
| 缺 profile 时 `make_request`（函数级） | `BLOCKED`（“缺 .flow/approval-profile.json”） | 通过 |
| 缺 profile 时 `intent_gate.py request`（CLI） | **rc=1，`KeyError: 'request_id'`** | **失败（声明应为 rc=2 BLOCKED）** |
| 缺 profile 时 `decide`（CLI） | rc=2，`BLOCKED` | 通过 |
| profile 篡改后 `make_request`（函数级） | `BLOCKED`（`profile_sha256` 不一致） | 通过 |
| 但同一篡改场景走 `request` CLI | **rc=1，`KeyError: 'request_id'`** | **失败** |
| 宿主变化后 `make_request`（函数级） | `BLOCKED`（宿主不一致需 force） | 通过 |
| 旧 request 缺 `project_root` 后 `decide` | `BLOCKED`（旧请求需重新 bootstrap/request） | 通过 |
| `CI=true` 下 `bootstrap --action request` | rc=2，`status=BLOCKED`，`host=ci`，`approval_mode=blocked` | 通过 |
| `CI=true` 下 `request` CLI | **rc=1，`KeyError: 'request_id'`** | **失败（同一 CLI 缺陷）** |
| HMAC 重放：同 token 换 `--out` | 第一次 `RECORDED`，第二次 `BLOCKED`（`nonce 已使用（重放）`） | 通过 |
| command 重放：同 token 换 `--out` | 第一次 `RECORDED`，第二次 `BLOCKED`（`nonce 已使用（重放）`） | 通过（仓内无该用例） |
| HMAC 错签 / 过期 / reviewer≠token | 单测均 `BLOCKED` | 通过 |
| 损坏 nonce 台账 | 单测 `BLOCKED` | 通过 |
| fallback confirm 步骤 | `WORKFLOW.md:27-29`、`runtime-skills/sdd/SKILL.md:109` 有 confirm 步骤；`test_bootstrap_fallback_and_blocked` 通过 | 通过（真实 Cursor CLI 未验） |

## Mechanical checks（fatal 七项 + 既有）

| 检查 | 结论 | 证据 |
|------|------|------|
| Validation Matrix | pass | 6 列、8 行、R1–R5 均有行；`verify.py specs` rc=0 |
| Definition of Done | pass（形状） | `spec.md:44-52` 已含：运行时副本同步、全部 fatal 通过/advisory 记录、范围闭包、G-/B- 样本、边界 10 类、可证伪证据；但依赖事实未成立（见下） |
| R↔V 覆盖 | pass | `verify.py specs` rc=0；R1–R5 各有验证项 |
| 规约无路径/代码片段 | **fail（按本轮“命令名”口径）** | 无文件路径；但 `spec.md:7` 有 `/sdd`，`spec.md:40` 有 `bootstrap request/confirm/status`，`spec.md:61` 有 `换 out`。若按 AGENTS ④ 的“文件路径/代码片段”字面口径，此项可判 pass；按本轮核对口径为 fail |
| 双向样本 G/B | **fail** | VM 8 项 vs Test Strategy 仅 5 行；缺 `V2-R2-2` / `V3-R3-2` / `V4-R4-2` 的独立 `G-`/`B-` 对；表中无 `G-<ID>` / `B-<ID>` 标签 |
| 边界类 R↔E | **fail** | `spec.md` 有 10 类处置表，但 `acceptance-samples.md` 只有 5 个 AS；边界 3（顺序）、5（超时）、9（回滚）、10（旧请求兼容）无 AS/测试映射；`equivalence-inventory.md` 声称“每个边界类至少 1 条 AS”不实 |
| 可证伪证据 | **fail** | `test-strategy.md §4″` 只有结论列（抓住/未抓），无“种入缺陷 → 变红 → 回滚”的命令+实际输出；`evidence/test-results.md` 负向样本也仅结论 bullet；`fault-derivation` strict 因 `§4′` 列不足而 FAIL |
| AS 同轮非空 | pass | `acceptance-samples.md` 非空，`design.md` §0 引用 |
| design §0 无 stale | pass | `design.md` §0′/§0 均填写，未见与现状冲突的 stale 摘要 |
| 术语入表 | advisory | `verify.py test-quality` PASS；未单独做 `_Avoid_` 语义复核 |
| 意图↔REQ↔设计/任务/AS 追溯 | **fail** | `requirement-trace.md:16-17` 仍为 `AS-POPUP-1` / `AS-FALLBACK-1`（不存在），`REQ-1..5` 仍写“待实现”；`verify.py trace` 的 4 条 ADVISORY 即此 |

## 追踪链（意图 → 需求 → 设计/选型 → 任务 → 测试）

| 链路 | 结论 | 证据 / 缺口 |
|------|------|-------------|
| INT → REQ | advisory | `verify.py trace`：INT-1 的 `REQ-1/2/3` 只解析出 REQ-1，`'2'`/`'3'` 非法；REQ-2/3 未回溯意图 |
| REQ → design / ADR / selection | pass | REQ-1..5 落在 `design.md` §2–§5；`selection-matrix` 合法 N/A |
| REQ → task → AS / 测试 | **fail** | `requirement-trace.md:15-19` 的 AS 为幽灵引用；实际 AS 为 `AS-BOOT-1/2/3`、`AS-ID-1`、`AS-REUSE-1`；状态仍“待实现” |
| 缺失 / 冲突处置 | — | 退回 Phase 1 修追踪链与验收映射，不派发 Phase 3 |

## 语义对抗（默认 advisory；导致不可测或范围漂移 → Blocking）

### 1. 一致性

- **finding（Blocking）**：`intent_gate.py:649-654` 的 `request` 分支无条件执行 `req["request_id"]`；`make_request` 在缺 profile、profile 篡改、宿主变化时返回 `{"status":"BLOCKED",...}`，无 `request_id` ⇒ CLI 抛 `KeyError`，rc=1。与 `spec.md` R5/边界类 1 声明的 `BLOCKED` 出口冲突；`decide` 分支已正确返回 rc=2，属于同一入口的两套行为。
- **finding（Blocking）**：`workpad.md:9-12` 写 `G0/G2/G3/G4 pass / verified=true / attempt=1`；但当前 `qc-report.md` 为 `return-to-phase-1`（attempt 2），`review-report.md:6` 为 `return-to-phase-3`（attempt 2）。G4 的 `baseline` 写 `N/A: 评审报告为语义审查`，**诚实标注=是**，但 pass 仍无报告支撑；G0/G2/G3 哈希虽可复算（`verify.py workpad` PASS），不能替代裁判结论。
- **finding（Blocking）**：`workpad.md:1-2` 环境戳为 `@nogit`，但 `verify.py revision` 复算 `cebaf9060f87`；关键文档集可读，`@nogit` 不满足取值规则。
- **finding（Blocking）**：`evidence/test-results.md:46-47` 写 `verify.py all → PASS=34 FAIL=0 SKIP=5`；本轮实测 `PASS=38 FAIL=0 SKIP=1`。汇总节 `216/0/0` 与实测一致，但同文件校验器数字不自洽。
- **finding（advisory）**：`workpad.md:16-20` 进度表只有 5 列，缺模板要求的「动作」「时间戳」，无法按模板核对时序。

### 2. 遗漏

- **finding（Blocking）**：边界类 3/5/9/10 无 AS/测试：顺序（PENDING 先于 READY）、外部验证器超时、删除 profile 可重建、旧 gate 请求缺 `project_root`。`P-AS-LAZY-CLASS` 的“每个边界类至少 1 条 AS”不成立。
- **finding（Blocking）**：`equivalence-inventory.md:18` 的 `P-OTHER` 不是 `docs/testing/missed-test-probes.md` 中的探针 ID（活库只有 `P-AS-LAZY-CLASS` / `P-CLEAN-CTX` / `P-COUPLE-FAIL` / `P-SCALE-LADDER`）；活库勾选纪律不成立。
- **finding（Blocking）**：`acceptance-attack-list.md:12` 的 ATK-6 以“AS-ID-1 断言 profile 不含密钥”关闭，但 `tests/test_identity_verifier.py` / `tests/test_intent_gate.py` 没有该断言；关闭动作不可复跑。
- **finding（advisory）**：command 验证器重放行为已实测 BLOCKED，但仓内无对应测试；`request` 主入口的 CLI 失败路径无测试，导致本轮的 `KeyError` 未被单测抓住。
- **finding（advisory）**：`test-strategy.md §4′` 为 4 列（信号/结构性风险/用例/断言），严格核对要求 8 列（信号/识别/触发证据/用例/断言/层次/环境/AS-id）；strict 下 `fault-derivation` FAIL。

### 3. 过度设计

- `N/A + 理由`：未发现超出 proposal / 非目标的额外抽象；`oidc` / `github` 只是 `command` 别名，属于 proposal 明示的接入方式；`profile_sha256` 已参与校验，不是装饰字段。

### 对抗 → AS 落点（N10 / T6）

| 对抗项 | 影响 | 建议 | 落到 AS-id 或「新建 AS」 |
|--------|------|------|-------------------------|
| CLI request 在 BLOCKED 分支崩溃 | R5/边界 1 出口不成立 | `main` 对 `req.get("status") == "BLOCKED"` 打印并返回 2；补 `main()` 级测试 | 新建 `AS-CLI-1`（或扩展 `AS-REUSE-1`） |
| 边界 3/5/9/10 无样本 | 边界覆盖差集非空 | 每类给 AS-id + 样本，或合法 `N/A + 理由` | 新建对应 AS |
| ATK-6 无测试 | 对抗关闭不合法 | 补“profile/decisions 不含密钥字段”的断言，或登记为风险 | 新建 `AS-ID-2` |
| 幽灵 AS / 待实现 | 追踪链断 | 改 `AS-BOOT-1/2`，状态改“已实现 + 测试证据” | 现有 AS |
| 证据数字不一致 | 证据不可复跑 | 重跑并回写 `PASS=38 FAIL=0 SKIP=1` / strict 结果 | N/A（证据形状） |
| workpad 假 pass / `@nogit` | 单一权威状态不真 | 作废旧 pass 行；写 G2 `return` / attempt 3 / 微调回流；环境戳改 `cebaf9060f87` | N/A（台账） |

## Structured issues（可选 JSON 围栏）

```json
[
  {"issue": "CLI request 在 BLOCKED 分支 KeyError", "impact": "R5/边界 1 出口不成立", "suggestion": "main 先判 status 并返回 2；补 main 级测试", "as_ref": "新建 AS-CLI-1"},
  {"issue": "双向样本仅 5/8", "impact": "G2 fatal ⑤", "suggestion": "补 V2-R2-2 / V3-R3-2 / V4-R4-2 的 G-/B-", "as_ref": "VM"},
  {"issue": "边界 3/5/9/10 无 AS", "impact": "G2 fatal ⑥/⑪", "suggestion": "补 seam×10 类矩阵与样本", "as_ref": "新建 AS"},
  {"issue": "P-OTHER 非活库探针", "impact": "G2 fatal ⑪", "suggestion": "改为真实探针 ID 或统一 N/A + 理由", "as_ref": "N/A"},
  {"issue": "ATK-6 无测试", "impact": "G2 fatal ⑩", "suggestion": "补密钥不落盘断言或登记风险", "as_ref": "新建 AS-ID-2"},
  {"issue": "可证伪证据无命令+输出", "impact": "G2 fatal ⑦", "suggestion": "补种红→变红→回滚记录", "as_ref": "AS"},
  {"issue": "trace 幽灵 AS / 待实现", "impact": "追踪链断", "suggestion": "改真实 AS 与实现证据", "as_ref": "现有 AS"},
  {"issue": "证据数字不一致", "impact": "DoD 量具自证不成立", "suggestion": "回写实测值", "as_ref": "N/A"},
  {"issue": "workpad 假 pass / @nogit / 缺列", "impact": "单一权威状态不真", "suggestion": "作废 pass 行并按本轮 return 重写", "as_ref": "N/A"}
]
```

## Blocking (fatal)

1. **CLI `request` 的 BLOCKED 出口崩溃**
   **依据**：缺 profile 的实测 `rc=1` + `KeyError: 'request_id'`；`intent_gate.py:649-654`。同一场景 `make_request` 函数级已返回 `BLOCKED`，`decide` CLI 已返回 rc=2。
   **需要的修订**：`main` 先判 `req.get("status") == "BLOCKED"` 并打印 + 返回 2；补 `main()` 级缺 profile / 篡改 / 宿主变化用例。

2. **G2 fatal ⑤：双向样本不齐**
   **依据**：VM 8 项，Test Strategy 仅 5 行；缺 `V2-R2-2` / `V3-R3-2` / `V4-R4-2` 的独立成对样本。
   **需要的修订**：为每个新增/修改 VM 补 `G-<ID>` / `B-<ID>` 与可复造构造；已有验证项缺口显式登记触发条件。

3. **G2 fatal ⑥/⑪：边界类与活库不成立**
   **依据**：10 类表存在，但仅 5 个 AS；边界 3/5/9/10 无 AS/测试；`P-AS-LAZY-CLASS` 的“每类至少 1 条 AS”不实；`P-OTHER` 非活库 ID。
   **需要的修订**：按 seam 建 10 类矩阵，每格 AS-id 或 `N/A + 理由`；活库只列真实探针 ID。

4. **G2 fatal ⑦：可证伪证据缺失**
   **依据**：`test-strategy.md §4″` 只有结论表；无“种红 → 变红 → 回滚”的命令+实际输出；`fault-derivation` strict FAIL（`§4′` 7 行均列不足）。
   **需要的修订**：每条覆盖边界类的测试补命令 + 实际输出 + 回滚；补足 `§4′` 8 列与 `§4″` 反向验证。

5. **G2 fatal ⑩：ATK-6 关闭不合法**
   **依据**：`acceptance-attack-list.md:12` 声称 AS-ID-1 断言 profile 不含密钥；测试文件无该断言。
   **需要的修订**：补“profile/decisions 不含密钥”测试（`AS-ID-2`），或按 `ACCEPT_WITH_RISKS` 登记到 workpad。

6. **追踪链幽灵引用**
   **依据**：`requirement-trace.md:16-17` 的 `AS-POPUP-1` / `AS-FALLBACK-1` 不存在；5 行状态仍“待实现”；`verify.py trace` 报 4 条 ADVISORY。
   **需要的修订**：改为 `AS-BOOT-1/2` 等真实 AS，状态与证据改为已实现；修 INT-1 的 REQ 引用与 REQ-2/3 回溯。

7. **证据与台账不实**
   **依据**：`evidence/test-results.md:46-47` 的 `PASS=34/SKIP=5` 与实测 `38/1` 不一致；`workpad.md` 的 G2/G3/G4 pass 与 `qc-report`/`review-report` 的 return 冲突；环境戳 `@nogit` vs `cebaf9060f87`；进度表缺动作/时间戳。
   **需要的修订**：回写实测数字；作废旧 pass 行并按本轮 return 重写；环境戳改为复算 revision；补进度表字段。

8. **规约命令名（按本轮口径）**
   **依据**：`spec.md:7` `/sdd`、`spec.md:40` `bootstrap request/confirm/status`、`spec.md:61` `换 out`。
   **需要的修订**：改为资产角色名/行为描述；若团队按 AGENTS ④ 字面口径只禁文件路径与代码片段，可把本条降为 advisory，但仍建议消除命令名。

## Non-blocking (advisory)

- `verify.py all --strict` 的 5 个失败均为 advisory 级：`quality-metrics` 缺证据、`ambiguity-scan` 缺 §2″ 示例/§7 计数、`fault-derivation` 列不足、`intake` 风险证据不足、`trace` 的 4 条映射错误；其中 `fault-derivation` 与 `trace` 已分别并入上述 Blocking 3/4/6。
- command 验证器重放行为已实测 BLOCKED，但仓内无对应用例；建议补测试。
- `evidence/test-results.md` 的负向样本无逐条命令+输出；`evidence/quality-metrics.md` 缺失。
- `proposal.md` 无 `Out of Scope` 表；`verify.py scope` 因“无可枚举外部范围权威”SKIP。历史被移除的校验器形状核对项仍未登记，归档前应消解。
- `workflow-conductor` 两份用户副本未纳入 `verify.py copies` 自动比对（当前仅两份 sdd 副本自动核对）。

## limitations

- 未在真实 ZCode 会话触发 `AskUserQuestion`；`popup_verified=true` 的唯一来源仍是 `--smoke-ok`，代码不能证明弹窗实际发生。
- 根目录 `.flow/approval-profile.json` 为 READY、reviewer 非 runner，但“人类确认”无独立回执；reviewer 仍为自述。
- 无第二位评审人；G4 的 baseline 按语义审查记为不可复算，不能作为可复算的基准哈希。
- 未执行真实 CI 与真实 Cursor/Claude/Codex 弹窗；CI 仅用 `CI=true` 环境模拟；fallback CLI 因父进程链固定为 zcode，仅用单测验证。
- 本结论只覆盖 G2 与本报告列出的被审产物集，不覆盖 G3/G4/G5，也不覆盖正确性缺陷、安全专项测试/渗透测试与性能退化。
- 行为探针均在临时目录执行，未改仓库；历史 qc/review 报告已读，但关键结论均用当前代码与实跑交叉验证。

## 复核记录（回归验证）

- **上轮**：`attempt=2`，`return-to-phase-1`（qc）/ `return-to-phase-3`（review），`微调回流`。
- **本轮已确认修复**：DoD 六个必填条款齐全；`make_request` 宿主变化已 BLOCKED；profile 篡改 BLOCKED；旧请求缺 `project_root` BLOCKED；HMAC/command 换 `--out` 重放 BLOCKED；损坏 nonce BLOCKED；CI bootstrap rc=2 BLOCKED；fallback confirm 文档与单测存在；`verify.py test-evidence --strict` 已 PASS。
- **本轮仍未成立**：CLI `request` 的 BLOCKED 出口 KeyError；G2 ⑤/⑥/⑦/⑩/⑪；追踪链幽灵 AS；证据数字不一致；workpad 假 pass / `@nogit` / 缺列；规约命令名（按本轮口径）。
- **本轮实跑**：全量 216 tests（rc=0）、目标 25 tests（rc=0）、`verify.py all`（rc=0）/`all --strict`（rc=1）、6 个专项 verify 子命令、10 个函数级与 CLI 行为探针；未修改仓库，仅写本报告。

## Routing

- `return-to-phase-1`：先修 `spec.md`（命令名/边界 10 类映射）、`test-strategy.md`（8 列 §4′ + §4″ 命令+输出+回滚）、`acceptance-samples.md` / `equivalence-inventory.md` / `acceptance-attack-list.md`（G/B、AS、活库、ATK-6）、`requirement-trace.md`（幽灵 AS/待实现）、`evidence/test-results.md`（实测数字）、`workpad.md`（作废旧 pass、attempt 3、环境戳、进度列），再修 `intent_gate.py` 的 CLI BLOCKED 分支。
- 修完后复跑：`python3 -m unittest discover -s tests -p 'test_*.py'`、`python3 scripts/verify.py all --strict`、`python3 scripts/verify.py workpad`、缺 profile 的 `request` CLI 探针，再以新 baseline-hash 与新 attempt 重过 G2。
- `微调回流`：目标与范围不变；保留已完成的调查与可用实现，不重做 kickoff。
- 本裁判不写台账；主 Agent 需写入 G2 `return` / `attempt=3` / `mode=微调回流`，并作废现有无报告支撑的 pass 行。
