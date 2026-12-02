# Review Report: approval-gate-bootstrap

**Change**: `approval-gate-bootstrap`
**Fixed point**: `4e1bf86cb8fc9985c47d5fad12aef2075800b7f6`（HEAD）+ 未提交工作区（本 change 的实现/测试/change 产物均为未跟踪或未提交；规则层为已跟踪文件的未提交修改）
**审核范围**: `git diff HEAD -- AGENTS.md WORKFLOW.md docs/glossary.md runtime-skills/sdd/SKILL.md runtime-skills/workflow-conductor/SKILL.md .gitignore`；未跟踪文件 `eval/intent/runner/intent_gate.py`、`eval/intent/runner/identity_verifier.py`、`tests/test_intent_gate.py`、`tests/test_identity_verifier.py`、`templates/approval-profile.json` 与 change 目录全文；运行时副本 `~/.zcode/skills/openspec-sdd/SKILL.md`、`~/.cursor/skills/sdd/SKILL.md`
**结论**: `return-to-phase-3`
**返工模式**: `微调回流`
**attempt**: `3`
**被审产物集**: 非空，清单如下（全部存在）
- 实现：`eval/intent/runner/intent_gate.py`、`eval/intent/runner/identity_verifier.py`
- 测试：`tests/test_intent_gate.py`、`tests/test_identity_verifier.py`
- 规则层 / 配置：`AGENTS.md`、`WORKFLOW.md`、`docs/glossary.md`、`templates/approval-profile.json`、`.gitignore`
- 运行时副本：`runtime-skills/sdd/SKILL.md`、`runtime-skills/workflow-conductor/SKILL.md`、`~/.zcode/skills/openspec-sdd/SKILL.md`、`~/.cursor/skills/sdd/SKILL.md`
- 规约 / 验收 / 证据：`openspec/changes/approval-gate-bootstrap/specs/approval-gate-bootstrap/spec.md`、`acceptance-samples.md`、`equivalence-inventory.md`、`acceptance-attack-list.md`、`requirement-trace.md`、`test-strategy.md`、`tasks.md`、`execution-contract.md`、`workpad.md`、`qc-report.md`、`evidence/test-results.md`、`evidence/security-analysis.md`、`human-brief.md`、`constituent-depth.md`、`architecture-fitness.md`、`design.md`、`clarify.md`、`proposal.md`
- 本报告 `review-report.md` 自身也是 G4 被审产物集成员；它为语义审查产物，G4 baseline 不能在其落盘前机械复算（见 limitations）。

> 本报告是第三轮审查（上一轮 `attempt=2`，结论 `return-to-phase-3`）。本报告取代上一轮报告；上一轮的 `STD-*` / `SPEC-*` / `AR-*` 编号仅在“上一轮意见回归”表中被引用。
> 逐条表态纪律：下方每条编号意见，Phase 3 必须在改代码**之前**给出 `accept` / `clarify` / `justified pushback` 与理由；未表态意见视为未处理，复审不得判 `pass`。

## 复跑证据（本次审查实际执行）

| 命令 | 实际结果 |
|------|----------|
| `python3 -m unittest tests.test_intent_gate tests.test_identity_verifier` | `Ran 25 tests ... OK` |
| `python3 -m unittest discover -s tests -p 'test_*.py'` | `Ran 216 tests ... OK` |
| `python3 scripts/verify.py revision` | PASS；复算 revision = `cebaf9060f87`；两份副本标记 = `cebaf9060f87` |
| `python3 scripts/verify.py copies` | PASS；两份副本 sha256 均 `e26cb94008e3e7dd…`（与仓内 `runtime-skills/sdd/SKILL.md`、`workflow-conductor/SKILL.md` 一致） |
| `python3 scripts/verify.py pinned-skills` | PASS（4 个 pinned 斜杠技能 + 3 处挂载） |
| `python3 scripts/verify.py specs` | PASS（33 份规约；只核章节/六列/R↔V，**不**覆盖双向样本与 §4′ 形状） |
| `python3 scripts/verify.py human-brief` | PASS |
| `python3 scripts/verify.py workpad` | PASS：4 行门禁记录；G4 被标为不可复算；G0/G2/G3 哈希与当前产物一致 |
| `python3 scripts/verify.py completion` | PASS |
| `python3 scripts/verify.py reports` | PASS（2 份命中；只核头部字段/结论域/返工模式/产物集非空） |
| `python3 scripts/verify.py test-evidence` | PASS（`evidence/test-results.md` 汇总形状已合规） |
| `python3 scripts/verify.py all` | PASS=38 FAIL=0 SKIP=1 |
| `python3 scripts/verify.py all --strict` | **FAIL=5**（`quality-metrics`、`ambiguity-scan`、`fault-derivation`、`intake`、`trace`，均为 advisory 级子命令被 strict 提升） |
| `python3 scripts/verify.py selftest` / `python3 scripts/ext_selftest.py` | PASS / PASS |

### 行为探针（临时目录，只读复现，未改仓库）

| 探针 | 实际结果 | 判定 |
|------|----------|------|
| A 无 READY profile 时 CLI `intent_gate.py request` | `Traceback ... KeyError: 'request_id'`，rc=1 | **失败：STD-1** |
| B `bootstrap --action status` on BLOCKED profile | `status=BLOCKED`，rc=2 | 通过 |
| C `CI=true` + 父链含 `zcode-cli/ZCode` | `host=ci, approval_mode=blocked`，rc=2（bootstrap） | 通过（CI 优先于宿主标记） |
| D `make_request` 前宿主变化（READY zcode → cursor） | `BLOCKED`，`approval-profile 的宿主与当前宿主不一致` | 通过 |
| E 旧 request 删掉 `project_root` 后 `decide` | `BLOCKED`，`gate request 缺 project_root（旧请求）` | 通过 |
| F 只篡改 `profile_sha256` | `BLOCKED`，`profile_sha256 与内容不一致` | 通过 |
| G HMAC 错签 / 过期 / 同 out 重放 / 换 `--out` 重放 / 损坏 nonce 台账 / reviewer≠token | 全部 `BLOCKED` | 通过 |
| H command 验证器同一 token 重放 | 第一次 `RECORDED`，第二次 `BLOCKED`（`nonce 已使用`） | 通过 |
| I profile `verifier=hmac`、confirm 不带 token | `READY` + `identity_verified=false` + policy 仍为 `hmac`；随后无 token 的 `decide` `BLOCKED` | 部分（不降级，但 confirm 未执行策略） |
| J `decide`：reviewer == `profile.runner`，而 `request.runner` 不同（或为空） | **`RECORDED`** | **失败：SPEC-1** |
| K 把 request 的 `gates.final.can_approve` 改为 true（原为 false，overall=NOT EVALUATED） | **`RECORDED`** | **失败：SPEC-2** |
| L REJECTED profile 再次 `bootstrap --action request` | `EXISTS`，rc=0 | 建议：SPEC-9 |
| M 仓库根 `.flow/approval-profile.json` | READY；`profile_sha256` 复算一致；不含密钥/token 字段 | 通过 |

## 上一轮意见回归（逐条）

| 上轮项 | 本轮结论 | 证据 / 残留 |
|--------|----------|-------------|
| STD-1 CLI `request` 缺 profile 崩溃 | **未修复（阻塞）** | 探针 A；`main` 仍无条件取 `req["request_id"]` |
| STD-2 规则层 request 缺 `--runner` | 已修复 | `WORKFLOW.md:20,25,28`、两份 runtime skill 均带 `--runner` |
| STD-3 nonce 台账非原子 | 未修复 | `identity_verifier.py:108-113` 仍是读改写覆盖 |
| STD-4 `verify_command` 使用 `shell=True` | 未修复 | `identity_verifier.py:166` |
| STD-5 宿主启发式含未验证断言、无 `ceiling/upgrade` | 未修复 | `intent_gate.py:126-127` 无条件追加“当前会话提供结构化提问工具” |
| STD-6 bootstrap/decide 校验两套分叉 | 未修复（并衍生 SPEC-1） | bootstrap 比 `profile.runner`，decide 只比 `request.runner` |
| STD-7 `status` 折叠状态 | 部分修复 | BLOCKED 已 rc=2；`EXISTS`/`REJECTED`/退出码仍未在规则层文档化 |
| STD-8 词汇表 `blocked` 多定义点 | 未修复 | `docs/glossary.md` 仍同时有管道 `blocked`、审批 `blocked`、`BLOCKED` |
| STD-9 模板与代码形状不一致 | 部分修复 | 模板已补 `approval_mode/popup/status/reviewer_source`；仍缺 `host.parent_chain`、`host.identity`、顶层 `identity` |
| STD-10 测试缺口 | 部分修复 | 仍无 `main(["request"])`、跨 runner、伪造 request、command 重放、换 out 重放用例 |
| STD-11 `p = sub.add_parser("host")` 被覆盖 | 未修复 | `intent_gate.py:609-610` |
| STD-12 哈希算法重复 | 未修复 | `intent_gate.py:234-236` 与 `:309-312` |
| SPEC-1 QC/台账结论冲突 | **未修复（阻塞）** | 唯一 QC 报告仍为 `return-to-phase-1`（attempt 2）；workpad 写 G2 pass attempt 1 |
| SPEC-2 全量测试红 / test-evidence 形状 | 已修复 | 216 OK；`test-evidence` PASS；但证据计数已陈旧（SPEC-10） |
| SPEC-3 CI 判定优先级 | 已修复 | 探针 C；`intent_gate.py:106-108` CI 最先 |
| SPEC-4 fallback 文档无 `confirm` | 已修复 | `WORKFLOW.md:27-29`、两份 runtime skill 均写 `confirm`（不要 `--smoke-ok`） |
| SPEC-5 旧 request 静默回退 | 已修复 | 探针 E；`intent_gate.py:452-455` |
| SPEC-6 `make_request` 不检查宿主 | 已修复 | 探针 D；`intent_gate.py:349-352` |
| SPEC-7 `verifier` 被降级 | 部分修复 | 探针 I：policy 不再写回 `none`，但 confirm 可在未验证策略的情况下写 READY |
| SPEC-8 requirement-trace 旧快照 | 未修复 | `requirement-trace.md:15-19` 仍「待实现」且引用不存在的 `AS-POPUP-1`/`AS-FALLBACK-1` |
| SPEC-9 状态/退出码未文档化 | 未修复 | 规则层仍无 `EXISTS`/`MISSING`/`REJECTED`/`bootstrap status`/rc=2 |
| SPEC-10 可证伪证据不完整 | 部分修复 | `test-results.md` 汇总形状修好；负向样本仍只有结论列表，无逐条命令+输出 |
| SPEC-11 workpad G4 行形状 | **未修复（阻塞）** | 见 AR-1 |
| SPEC-12 Seam 证据用单测冒充结构影响面 | 部分修复 | 宿主探测已有 `host` 命令；gate/identity 两个 seam 仍是 `unittest` |

---

## Standards

### 硬违规（阻塞）

- **STD-1 [阻塞] CLI `request` 在“无 READY profile”这条主失败路径上抛异常，而不是返回 `BLOCKED`**
  - 位置：`eval/intent/runner/intent_gate.py:649-654`。`make_request` 在缺 profile 时返回 `{"status": "BLOCKED", "problems": [...], "target": ...}`（`:344-348`，无 `request_id`），`main` 仍无条件执行 `req["request_id"]`。
  - 复现（本机实测）：
    ```bash
    tmp=$(mktemp -d)
    python3 eval/intent/runner/intent_gate.py request \
      --dataset-dir /nonexistent --split dev --runs-dir /nonexistent \
      --target "$tmp" --out "$tmp/gate"
    # Traceback ... KeyError: 'request_id'; rc=1
    ```
  - 影响：文件头声明的“退出码 2 = 被门禁阻止”在 R5 的主失败路径上不成立；Agent 拿到的是未捕获异常，无法按 WORKFLOW Step 0 解释结果。这是上一轮 STD-1 的**原样复现**，且本轮全量测试仍无 `main()` 级 request 用例，所以再次漏网。
  - 需要：`main` 先判断 `req.get("status") == "BLOCKED"` 并打印 problems、`return 2`；补一条真正经过 `main(["request", ...])` 的必失败用例（`G-`/`B-` 成对）。

### 判断项（12 种坏味道 / 可维护性）

- **STD-2 [建议] nonce 台账非原子读改写，且在“最终 BLOCKED”的决定上也会消耗 nonce**：`identity_verifier.py:108-113` 先读后覆盖；`decide` 在 `problems` 非空时仍先执行 `IV.verify`（`intent_gate.py:499-500`），验证通过即 `_record_nonce`，随后才因其它问题 BLOCKED。后果：并发可双用、失败决定会烧掉 token。建议 temp-file + `os.replace`，并把 nonce 记录放到“决定确定成功”之后或做补偿。
- **STD-3 [建议] `verify_command` 仍使用 `shell=True`**：`identity_verifier.py:166`；`--identity-cmd` 来自环境，建议 argv 列表或显式文档化信任边界。
- **STD-4 [建议] 宿主启发式含未验证断言，且无 `ceiling:` / `upgrade:`**：`intent_gate.py:126-127` 在 `host == "zcode"` 时无条件追加“当前会话提供结构化提问工具”，这不是探测结果；按 AGENTS「刻意简化的可收割标记」应成对留痕。
- **STD-5 [建议] 校验与哈希逻辑重复，且 bootstrap/decide 已分叉**：`intent_gate.py:234-236` 与 `:309-312` 两套哈希；`bootstrap` 的 reviewer/identity 校验（`:260-301`）与 `decide`（`:472-509`）是两份实现，已直接导致 SPEC-1。建议抽 `_profile_digest()` 与 `_check_reviewer_identity()` 单一实现。
- **STD-6 [建议] `templates/approval-profile.json` 不能作为形状核对依据**：模板缺 `host.parent_chain`、`host.identity` 与顶层 `identity`（代码 confirm 后会写这些字段）；`reviewer_source` 枚举含 `hmac|command`，代码只写 `host-popup-confirmed|fallback-confirmed`。
- **STD-7 [建议] 测试覆盖缺口**：无 `main(["request"])` 失败路径；无跨 runner（`profile.runner` ≠ `request.runner`）用例；无伪造 `gates.can_approve` 用例；无 command 重放与换 `--out` 重放用例；`AS-REUSE-1` 仍以整模块 `unittest tests.test_intent_gate` 作为 VERIFY。上述缺口直接对应本轮两个阻塞安全发现。
- **STD-8 [小改进] `intent_gate.py:609-610`**：`host` parser 被下一行同名变量覆盖；`status` 分支的 `out["status"]` 同时可表示 profile 状态与查询结果，语义易混。
- **STD-9 [小改进] 词汇表同一 token 三个定义点**：`docs/glossary.md` 的管道 `blocked`、审批 `blocked`、`BLOCKED`；建议限定为 `approval_mode=blocked` / profile 状态值并合并词条。

### 值得肯定

CI 判定已提升到最高优先级；HMAC 使用 `compare_digest`、nonce 只存 sha256；profile/decisions 不含原始 token 或密钥；缺 token/错签/过期/重放/损坏台账均失败关闭；`.flow/approval-profile.json` 与 `identity-nonces.json` 已加入 `.gitignore`。

### 本轴未覆盖

- **正确性缺陷**：本流水线**无归属角色**（规约集登记的已知空白；触发条件 = 为其设立角色的 change 被提出）。本轴只给命令 + 实际输出，不替代 `testing-reality-checker` 的诊断单。
- **安全漏洞专项测试 / 渗透测试**：本轴不做；安全专项在本流水线**无归属角色**，Architecture & Risk 轴的架构级检查不替代它。
- **性能退化**：性能基准支援角色（`testing-performance-benchmarker`）只出证据、不评判；本轴不判定性能退化。
- **真实宿主弹窗实测**：本轴只运行代码与 mock，不验证真实 ZCode `AskUserQuestion` 回执。

---

## Spec

### 阻塞项

- **SPEC-1 [阻塞] R4「reviewer 等于 runner 必须阻止」在 `decide` 上可绕过**
  - 位置：`intent_gate.py:475-477`。`decide` 只把 reviewer 与 `request.get("runner")`（来自 runs manifest 的 `_meta.run_by`）比较；**从不比较 `profile.runner`**。`request.runner` 为空时该检查直接跳过。
  - 复现（本机实测）：
    ```text
    profile.runner = "the-agent"; request.runner = "test-runner"
    decide --reviewer "the-agent"  =>  RECORDED
    request.runner = ""; decide --reviewer "the-agent"  =>  RECORDED
    ```
  - 影响：Agent 以自己在 profile 中的 runner 身份即可自批；`bootstrap confirm` 的 `reviewer != profile.runner` 只保护了通道建立，没有保护真正的审批动作。这直接违反 R4（`spec.md:19`）、AGENTS「禁止 Agent 代填 reviewer、自批」（`AGENTS.md:102`）与测试策略中 `reviewer=runner → BLOCKED` 的意图（`spec.md:35,59`）。
  - 需要：`decide` 同时比较 `request.runner` 与 `profile.runner`（两者之一命中即 BLOCKED；任一为空时按失败关闭或至少用 `profile.runner` 兜底）；补 `profile.runner` ≠ `request.runner` 的必失败用例。

- **SPEC-2 [阻塞] “final 只有在 overall=EVALUATED 时才允许 approve”只校验 Agent 可写的 request 快照，可被伪造**
  - 位置：`intent_gate.py:480,496`。`decide` 直接读取 `request["gates"][gate]["can_approve"]`，不重算 `ST.compute_statuses`，也不校验 request 与 dataset/runs 的一致性。
  - 复现（本机实测，原始 `gates.final.can_approve=False`、`overall=NOT EVALUATED`）：
    ```text
    将 gate-request.json 的 gates.final.can_approve 改为 true、state 改为 EVALUATED
    decide --gate final --decision approve  =>  RECORDED
    ```
  - 影响：request 是 Agent 生成的可写 JSON；默认 `identity_verifier=none` 时没有任何签名保护。Agent 可以自造“已 EVALUATED”的 request，让门禁记录一次非法 final approve。这违反 R4/验收“final 只在 EVALUATED 时通过”（`spec.md:19`）、proposal「不自动批准任何门禁」（`proposal.md:630`）与 `evidence/security-analysis.md` 的控制声明。
  - 需要：`decide` 用 `dataset_dir`/`split`/`runs_dir`/score report **重算** gate 状态并与 request 比对（不一致则 BLOCKED），或让 request 只携带可验证的输入路径与哈希；补“篡改 gates → BLOCKED”的必失败用例。

- **SPEC-3 [阻塞] R5 的 CLI 出口形状不成立（与 STD-1 同根）**
  - 位置：`intent_gate.py:24` 声明 `2 = 被门禁阻止`；R5（`spec.md:21-23`）要求 profile 缺失/非 READY 时停止。实际无 profile 的 `request` 以未捕获 `KeyError`、rc=1 结束。
  - 影响：这是“失败关闭但形状错误”的典型：流水线确实停下了，但停在了未声明出口，Agent 无法区分“参数错误”与“门禁阻止”。
  - 需要：同 STD-1；修完后用真实 CLI 复跑并记录 rc。

- **SPEC-4 [阻塞] 仓内唯一的 G2 报告结论是 `return-to-phase-1`，workpad 的 G2/G3 pass 行无报告支撑；G4 因此不能 pass**
  - 证据：`qc-report.md:4` 为 `**结论**: return-to-phase-1`（attempt 2，`return-to-phase-1` 在正文出现 2 次）；仓内不存在第二份 QC 报告。`workpad.md` 却写 `G2 pass / attempt 1 / verified=true`，`G3 pass / attempt 1`，`G4 pass / attempt 1 / baseline N/A`。
  - `verify.py workpad` 的 PASS **不能**作为 G2 有效的证据：它只复算“台账哈希 = 当前产物哈希”，不证明有裁判做过 G2；本轮 `verify.py workpad` 明确输出 G4 “不可复算”。
  - 当前规约/测试策略仍不足以支撑一份新的 G2 pass（见 SPEC-5/SPEC-6/SPEC-7）。
  - 需要：主 Agent 作废现有 G2/G3/G4 行；先按本报告与 QC 报告补齐 G2 产物，**重跑 QC 产出新的 `qc-report.md`**（而不是只重算 baseline），再重过 G3，最后 G4。不得以“哈希复算通过”替代裁判结论。

- **SPEC-5 [阻塞] G2 fatal ⑤「双向样本齐备」仍不成立**
  - `spec.md:29-36` 有 8 个 Validation Matrix 项；`spec.md:56-62` 的 Test Strategy 只有 **5** 行（缺 `V2-R2-2`、`V3-R3-2`、`V4-R4-2`），且没有 `### 双向样本（good / bad）` 小节、没有既有缺口的数量与“触发条件 = 其下次被修改”登记。
  - `spec.md:48` 的 DoD 却声称“每个验证项有 G-/B- 成对样本”，与正文自相矛盾；`verify.py specs` PASS 只说明它不扫这一项，不能反证。
  - 需要：为 8 个 VM 项补齐 `G-<ID>` / `B-<ID>` 与可复造构造；补既有缺口登记；补 `### 双向样本` 小节。

- **SPEC-6 [阻塞] G3 第 6 项「故障推导表形状」不成立**
  - `test-strategy.md:141-151` 的 §4′ 只有 4 列（`信号｜结构性风险｜用例｜断言`），而 `fault-derivation` R1 要求每行 8 列（信号 / 识别信号 / 触发证据 / 用例 / 可观察断言 / 层次 / 环境工具 / 验收样本编号）。本轮实际输出：
    ```text
    ADVISORY: ERROR: approval-gate-bootstrap/test-strategy.md §4′ S1 列不足（须 8）
    ... S7 列不足（须 8）
    ```
  - 本 change 的 `risk-profile.md` 声明 `high`，属“高风险时”表必须成立的情形；`verify.py fault-derivation` 默认 advisory，但 AGENTS 把**形状核对**定为 G3 fatal。
  - 需要：把 §4′ 改成 8 列并逐行给出触发/未触发证据；§4″ 保留“抓住”结论；重过 G3。

### 部分实现 / 建议

- **SPEC-7 [建议] G2 fatal ⑩/⑪ 与边界类覆盖仍偏弱**：
  - `acceptance-attack-list.md:303` 的 ATK-6 以“AS-ID-1 断言 profile 不含密钥”关闭，但两份测试文件都没有该断言（`grep` 无 profile secret 断言）——关闭动作不可复跑。
  - `equivalence-inventory.md:323` 对 `P-AS-LAZY-CLASS` 的处置写“已覆盖：每个边界类至少 1 条 AS”，这正好是活库禁止的“每类 1 条假装完备”形态；`acceptance-samples.md:282-288` 仍只有 4 条 seam bullet，无法证明 10 类边界与 AS 的覆盖关系。
  - 需要：ATK-6 补真实断言或降级为残留风险；按 `P-AS-LAZY-CLASS` 的要求登记“每类几条、缺口几条、触发条件”。
- **SPEC-8 [建议] 追溯链仍是旧快照**：`requirement-trace.md:15-19` 全部「待实现」，REQ-2/REQ-3 引用不存在的 `AS-POPUP-1`/`AS-FALLBACK-1`（实际为 `AS-BOOT-1/2`）；`clarify.md:523-527` 的 REQ 状态全为 `open`，与 `execution-contract.md:389` 的 `implemented`、`tasks.md` 的 `done` 冲突；`verify.py trace` 仍给 4 条 ADVISORY（INT-1 的 REQ `'2'`/`'3'` 非法、REQ-2/3 未回溯）。
- **SPEC-9 [建议] `bootstrap request` 在 REJECTED profile 上返回 `EXISTS`、rc=0**：探针 L。R5 说非 READY 应重新 bootstrap 或停止；`EXISTS` 会让 Agent 误以为通道可用（真正的 gate 会 BLOCKED，但状态语义已失真）。规则层也没有 `EXISTS`/`MISSING`/`REJECTED`/`status`/退出码的定义（SPEC-9 上轮项未修）。
- **SPEC-10 [建议] `evidence/test-results.md` 的汇总数字已陈旧**：文件写 `PASS=34 FAIL=0 SKIP=5`，本轮实际 `all` 为 `PASS=38 FAIL=0 SKIP=1`；负向样本仍只有结论列表（`test-results.md:225-231`），没有逐条“命令 + 实际输出”。DoD 的“可证伪证据存在”因此只有部分支撑。
- **SPEC-11 [建议] 强身份的命令行契约未文档化**：`WORKFLOW.md:32-33` 只写 `--identity-token`，没有 HMAC token 的 `token_version/reviewer/reviewer_id/request_sha256/gate/decision/issued_at/expires_at/nonce` 形状、`INTENT_GATE_HMAC_SECRET`、签名算法，也没有 `--identity-cmd` 的 stdin/stdout 契约。用户按文档无法构造一个合法 token（本轮验证只能靠读代码与测试夹具）。同时，探针 I 显示 profile 配置 `verifier=hmac` 时 `confirm` 仍可在**未做身份验证**的情况下写 READY（policy 字符串保留、`identity_verified=false`）；后续 `decide` 会挡，但 READY 的语义应显式说明“通道 READY ≠ 身份已验证”，或让 confirm 在 `verifier != none` 时要求 token。
- **SPEC-12 [建议] request 未绑定 profile 哈希，决定也未绑定 profile reviewer**：`make_request` 的 request dict（`intent_gate.py:388-414`）不含 `profile_sha256`；在 request 与 decide 之间 `bootstrap --force` 重建同宿主 READY profile，旧 request 仍可被新 profile 接受。`decide` 也不要求决定 reviewer 等于 profile 中确认的 reviewer（允许 A 确认通道、B 审批）。两者是否可接受需在 design 中显式决策；当前无记录。

### 范围与追踪链

- **Scope creep**：未发现。`.gitignore` 新增 profile/nonce 忽略属本 change 的本地状态治理；规则层只加 bootstrap 段，未改既有阶段路由表与门禁分级表。
- **R1–R5 覆盖**：R1/R2/R3/R5 主路径成立；R4 因 SPEC-1 的 self-approval 绕过而不成立；R5 的 CLI 失败路径因 STD-1 不成立。

| 链路 | 结论 | 证据 / 缺口 |
|------|------|-------------|
| INT → REQ | fail（advisory） | INT-1 写 `REQ-1/2/3`，解析出 `'2'`/`'3'` 非法；REQ-2/3 未回溯意图 |
| REQ → design / ADR / selection | 部分 | REQ-1..5 均有 design 节；但审批信任边界无 ADR（AR-6）；selection N/A 理由成立 |
| REQ → task → AS / 测试 | fail | `requirement-trace.md` 引用幽灵 `AS-POPUP-1`/`AS-FALLBACK-1` 且全部「待实现」；实际 AS 为 `AS-BOOT-1/2`、`AS-ID-1` |
| 测试证据 → REQ | 部分 | `coverage-matrix.md` 5 行且 `verify.py coverage` PASS；`test-results.md` 负向样本无命令+输出；`trace` 4 条 ADVISORY |

### 本轴未覆盖

- **正确性缺陷**：本流水线**无归属角色**（已知空白）；本轴只判定“实现是否符合规约”，不替代 `testing-reality-checker` 的复现/最小化/假设验证。
- **安全漏洞专项测试 / 渗透测试**：无归属角色；本轴只按规约文字核对 R3/R4 行为，不替代安全专项。
- **性能退化**：性能基准支援角色只出证据、不评判；本轴不判定性能退化。
- **真实弹窗 / 真实 CI**：未在真实 ZCode 宿主弹窗与真实 GitHub Actions 中执行；CI 结论来自本机进程树复现。
- **G2 的语义重审**：本轴不替代 `project-manager-senior`；SPEC-4 只核对“报告结论 ↔ 台账结论”的一致性，不重做 QC 的语义判断。

---

## Architecture & Risk

### 隔离状态

- 独立 subagent：**是**（Phase 4 审查 subagent 的新 context；未读取实现者中间推理；所有复现都在临时目录，未修改代码/规约）。
- 只读工具：**是**（Read/Python 只读与临时目录执行；未写仓库文件，除本报告）。
- **轴间独立性降级（isolation=degraded）**：Standards / Spec / Architecture & Risk 三轴由**同一审查者、同一上下文**产出，不是三个独立 subagent；不得据本报告宣称“三轴独立验证”。
- 锚定说明：为保证回归核对，本审查**读过**上一轮 `review-report.md` 与现行 `qc-report.md`（审查类产物，不是实现者推理）；关键结论均以独立命令/探针交叉验证。

### architecture-fitness 引用

| 项 | 结论 | 证据指针 / N/A 理由 |
|----|------|---------------------|
| 适应度表存在或合法 N/A | 存在 | `architecture-fitness.md` 有 C1/C2 与 QAS-1..3；`verify.py architecture-fitness` PASS（advisory） |
| 高优 QAS fitness | 部分 | QAS-1/2 用单测（`tests.test_intent_gate`、`tests.test_identity_verifier`）作为 fitness；无独立性能/可用性证据 |
| Seam 影响面 | 不足 | §3 宿主探测已用 `intent_gate.py host`；gate profile 读取与身份验证仍是 `unittest`，不是结构影响面；未使用 CodeGraph，也未写“不可用 + 通用兜底命令 + 实际输出” |
| ADR 一致性 | N/A（有保留） | 未新增/修改 ADR；但本 change 建立“谁算人类审批 / 自述 reviewer 的效力 / `--smoke-ok` 边界”的信任边界，没有 ADR 承接（AR-6） |

### Finding

| # | 类别 | 位置 | 发现 | 依据 | 建议 |
|---|------|------|------|------|------|
| AR-1 | 数据所有权 / 单一权威状态 | `workpad.md:1-13`；`qc-report.md:4`；`review-report.md` | 台账写 G0/G2/G3/G4 全 pass、`verified=true`、attempt 1；唯一 QC 报告结论是 `return-to-phase-1`（attempt 2），本报告结论是 `return-to-phase-3`（attempt 3）。台账 `target=/Users/mjl/Documents/project/openspec-workflow@nogit` 在该机**不存在**（实际工作目录为 `openspec-workflow`）。状态机出现多个互斥事实，门禁记录本身不可信。 | AGENTS「单一权威状态」「报告不成立 ⇒ 不得 pass」「verified 由裁判判定」；expert 边界「缺基准哈希即门禁不成立」 | 主 Agent 作废 G2/G3/G4 现有行；修正 workpad 环境戳/target/attempt；先产出新的 G2 报告，再按新报告写 G2/G3/G4；G4 若接受语义审查 baseline，须在行内注明“不可机械复算”而不是只写 N/A 而无说明 |
| AR-2 | 失败模式 / 信任边界 | `intent_gate.py:480,496` | 消费者（decide）信任生产者（Agent）写的 gate 结论；request 可被改写后仍被当作审批依据（SPEC-2）。 | proposal「不自动批准」；R4；`evidence/security-analysis.md` 的控制声明 | decide 重算状态或校验 request 与权威输入；request 只携带输入路径与哈希，不携带 `can_approve` 的最终判定 |
| AR-3 | 安全 / 鉴权 | `intent_gate.py:475-477` vs `:256-259` | “runner” 在 bootstrap 与 decide 是两份不同来源（profile.runner vs request.runner），导致 self-approval 绕过（SPEC-1）。 | R4；AGENTS 禁止自批 | 统一 runner 语义并同时检查；runner 缺失时失败关闭 |
| AR-4 | 安全 / 残留风险（即使修完） | `intent_gate.py:267-268,293`；`acceptance-attack-list.md` | `popup_verified` 只由调用方 `--smoke-ok` 决定；`reviewer` 仍是自述字符串；无第二位评审人。ATK-1/ATK-2 的“关闭”只是策略声明，不是外部证据。 | R2；design 非目标；`evidence/security-analysis.md` 已承认 | 在报告/字段中区分 `popup_claimed` 与 `popup_verified`；把这两项作为**残留风险**写入 `ACCEPT_WITH_RISKS`，或引入宿主回执/外部验证器；不得表述为“已消除” |
| AR-5 | 数据完整性 / 可运维性 | `identity_verifier.py:108-113`；`.flow/identity-nonces.json` | nonce 台账非原子、只增不减、无清理/归档；删除台账即可重放（本地文件信任边界）；profile 的 `profile_sha256` 只能检测“未重算的篡改”，有写权限者可重算。 | R4；可运维性 | 原子写；按 request 归档/清理；明确 profile/nonce 的信任边界（本地文件不是信任锚）；记录保留期 |
| AR-6 | 架构决策 / 可运维性 | `design.md`；`docs/adr/` | 没有 ADR 承接“谁算人类审批、自述 reviewer 的效力、`--smoke-ok` 的边界”；没有 profile 损坏/nonce 损坏/发现重放/READY 后宿主变化的 runbook；只有 JSON stdout 与三个 JSON 文件，无指标/trace/告警。 | ADR 一致性；可运维性 | 补 ADR 或在 design 中登记为已知空白 + 触发条件；补 runbook 与结构化审计日志 |
| AR-7 | 边界与耦合 | `intent_gate.py:388-414`；`:446-500` | request 未绑定 `profile_sha256`；request 与 decide 之间 `--force` 重建同宿主 profile 不会被发现；decide 使用 request 里的 gate 快照，状态变化后仍可批准旧快照。 | R5；边界与耦合 | request 记录 profile 哈希并在 decide 复算；decide 重算 gate 状态或拒绝过期 request |
| AR-8 | 安全（正向） | `identity_verifier.py:27,116-158,211-244` | HMAC 密钥仅环境变量；`compare_digest`；nonce 只存 sha256；profile/decisions 不含原始 token/密钥；command 有 30s 超时；未知 verifier/缺 token 均失败关闭；CI 判定已最优先；`.flow` 已忽略。 | R4；DoD“未记录 API Key/密钥” | 保持；可补一条机械扫描（profile/decisions 不含 secret） |

### 逐项判定

| 项 | 结论 | 理由 |
|----|------|------|
| ADR 一致性 | finding | AR-6：没有 ADR 承接审批信任边界；N/A 理由只覆盖“业务架构选型”。 |
| 边界与耦合 | finding | AR-7：request/decide 未绑定 profile 哈希，gate 状态快照可陈旧。 |
| 数据所有权 | finding | AR-1 / AR-5：状态源冲突；profile/nonce 归属与信任边界未定。 |
| 失败模式 | finding | STD-1（CLI 崩溃）、SPEC-2（伪造 gate 状态）、SPEC-1（自批绕过）。 |
| 安全 | finding | AR-3 / AR-4：reviewer 自述、`--smoke-ok` 自述、runner 语义分叉。 |
| 可运维性 | finding | AR-6：无 runbook / 指标 / 告警；nonce 无清理。 |
| 复杂度 | finding | STD-5：bootstrap/decide 校验分叉、哈希重复。 |

### 本轴未覆盖

- **正确性缺陷**：本流水线**无归属角色**（已知空白）；本轴不替代 `testing-reality-checker` 的诊断单。
- **安全漏洞专项测试 / 渗透测试**：本轴只做架构级检查（信任边界、密钥、失败关闭、输入校验），不替代安全专项；该专项**无归属角色**。
- **性能退化**：性能基准支援角色只出证据、不评判；本轴不判定性能退化。
- **部署 / 容量实测**：本 change 不触部署与容量，容量结论 N/A；未做真实 CI/宿主部署演练。

---

## 代码质量度量

| 度量 | 结论 | 证据指针 / N/A 理由 |
|------|------|---------------------|
| lint | N/A（缺证据） | 无 `evidence/quality-metrics.md`（`verify.py quality-metrics` 在 `--strict` 下 FAIL，默认 ADVISORY）；未跑 lint 工具，不以 `py_compile` 冒充。 |
| 复杂度 | 观察项 | `bootstrap()` 约 115 行、`decide()` 约 94 行、`detect_host()` 约 50 行；分支多，且 bootstrap/decide 两套校验。 |
| 重复率 | 观察项 | `_profile_sha` 与内联哈希重复；bootstrap/decide 的 reviewer/identity 校验分叉；测试夹具 `make_ready`/`ready` 重复。 |
| 公共 API 文档 | 部分 | 顶部 docstring 与 argparse help 可用；但 `bootstrap status`/`EXISTS`/`MISSING`/`REJECTED`/退出码、强身份 token schema 未在规则层文档化（SPEC-9/SPEC-11）。 |
| 依赖 / 安全 | N/A（无新增依赖） | 仅标准库；未运行 SAST/依赖漏洞扫描，不能宣称“已覆盖”。 |

**结论**：质量度量整体为“证据缺失”（advisory），不是本次 `return` 的主因；但归档前应补 `evidence/quality-metrics.md` 或整表 N/A + 理由。

## Operations Readiness

| 项 | 结论 | 证据 / 理由 |
|----|------|-------------|
| Rollout | 不可发布（当前） | CLI `request` 崩溃（STD-1）；可自批/伪造 final（SPEC-1/2）；G2/G3/G4 台账与唯一报告冲突（SPEC-4/AR-1）。 |
| Rollback | 低风险 | 无数据迁移；删除 `.flow/approval-profile.json` 与 `.flow/identity-nonces.json` 可重建；规则层回滚需重算 revision 并同步副本（`evidence/rollback-plan.md`）。 |
| Observability | 不足 | 只有 JSON stdout 与三个 JSON 文件；无指标/trace/告警（AR-6）。 |
| Capacity | 通过 | 一次性启动探测；profile 单文件；nonce 台账线性增长但当前规模可忽略（无清理策略，AR-5）。 |
| Failure modes | 部分 | 已修：CI 优先级、缺/篡改 profile、宿主变化、旧 request 缺 `project_root`、HMAC 错签/过期/重放/换 out、损坏 nonce、command 重放、reviewer≠token、`require_verified` 继承。未修：CLI request 崩溃、reviewer vs profile.runner 绕过、伪造 gate 状态、verifier=hmac 的 confirm 未验证、REJECTED→EXISTS。 |
| Runbook | 不足 | fallback 的 confirm 已补；仍无 profile/nonce 损坏、发现重放、READY 后宿主变化、强身份 token 签发的处置步骤（AR-6）。 |

## limitations

- 本结论基于 **未提交工作区**（HEAD `4e1bf86` + 未跟踪/未提交实现）；`intent_gate.py` 中既有 intent-eval 功能与本 change 的 bootstrap 改动无法从 git 历史完全分离，行号以当前文件为准。
- 未在真实 ZCode 宿主执行弹窗 smoke；`popup_verified=true` 的来源仍是调用方 `--smoke-ok`，无法独立证明弹窗发生。
- CI 复现基于本机进程树（父链含 `zcode-cli/ZCode`）；未在真实 GitHub Actions 上复跑。该复现足以证明 CI 优先级已修，但真实 CI 的具体父链可能不同。
- 未执行安全专项测试/渗透测试；SPEC-1/SPEC-2/AR-3 是代码级/流程级结论，不是完整威胁建模。
- 运行时副本（`~/.zcode`、`~/.cursor`、`~/.agents`）位于用户作用域；本报告只核对 revision/copies/pinned 的机械一致性，不核对同步是否获得用户显式授权。
- G0/G2 的语义重审不在本报告范围；SPEC-4 只核对“报告结论 ↔ 台账结论”的一致性，不替代 QC。
- G4 baseline 不可机械复算：本报告本身是语义审查产物，其 baseline 只能在落盘后由主 Agent 记录；`verify.py workpad` 对 G4 明确输出“不可复算”。
- 本机对部分工作区文件存在透明加密/DLP 现象：非 Python 工具（`md5`/`wc`/Read）对本 change 的两个 `.py` 看到的是密文与填充字节，而 `python3` 看到明文且测试全部通过。本报告所有读取与执行均经 `python3`；若团队用非 Python 工具做“字节级未改”类证据，需先确认该 DLP 行为，否则该证据不可复跑。

## 台账建议（只声明，不写台账）

- G4 行建议：结论 `return-to-phase-3`、mode `微调回流`、attempt `3`、`verified=true`（本报告由独立新 context 的裁判产出；三轴同 context 的独立性降级已在报告声明）。被审产物集与 baseline 由主 Agent 按本报告清单记录。
- G2/G3 现有 `pass` 行建议作废：唯一 QC 报告为 `return-to-phase-1`，G3 的 §4′ 形状仍不满足 `fault-derivation` R1；不得以 workpad 哈希复算替代裁判结论。
- workpad 的 `target=...@nogit` 与 attempt 1 需修正为当前工作目录与本轮 attempt。

## 结论声明

- 本结论为 **`return-to-phase-3`**（返工模式 **`微调回流`**，attempt **`3`**），只对上述覆盖范围成立；**不等于**对未审维度（正确性缺陷、安全专项测试/渗透测试、性能退化）的判断，也不表示“代码没有问题”。
- 重过 G4 的最低前置条件：
  1. 修 STD-1 / SPEC-3（CLI `request` 的 BLOCKED 出口，rc=2，无 KeyError）并补 `main()` 级必失败用例；
  2. 修 SPEC-1（decide 同时比对 `profile.runner`）与 SPEC-2（decide 重算/校验 gate 状态，禁止伪造 request 快照），并补对应必失败用例；
  3. 修 SPEC-5/SPEC-6/SPEC-7（双向样本、§4′ 八列、ATK-6 与活库勾选），再**重跑 G2 并产出新的 `qc-report.md`**；随后重过 G3（含 Refactor 收口与故障推导形状）；
  4. 更新 workpad 的 G2/G3/G4 行（结论、attempt、baseline、target、verified）；
  5. 最后重过 G4。
- 即使上述修复完成，仍保留的**剩余风险**（必须在归档报告中显式登记，不得表述为已消除）：
  - `--smoke-ok` 与 `reviewer` 均为调用方自述，无第二评审人、无宿主回执或外部验证器证据；
  - `profile_sha256` 只能检测未重算的篡改，本地有写权限者可重算，profile 本身不是信任锚；
  - nonce 台账是本地单文件，删除/替换即可重放，且无保留期与索引；
  - G4 baseline 不可机械复算（语义审查产物），台账必须显式注明而非留空。
