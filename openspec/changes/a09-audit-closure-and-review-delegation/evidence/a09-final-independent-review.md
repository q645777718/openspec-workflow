# A09 最终独立复审（第二次 / 无记忆子代理）

- 审核者：无记忆独立审核子代理（A09 final independent review #2）
- 仓库：`/Users/amireux/Documents/project/openspec-workflow`
- 被审归档 change：`openspec/changes/archive/2026-12-01-trusted-evidence-and-reuse-precision`
- carrier change：`openspec/changes/a09-audit-closure-and-review-delegation`
- 冻结 SHA（任务给定）：`9a3230c0893455cce6e2c39f7bb93c48ce9c3e06`
- 授权/接受决策（只读核对）：
  - `dec-e1b383e7202a4a79` — L3 `independent_review_delegation`，状态 `APPROVED`，`responses[0].identity_verified=true`，channel `native-tool`，source `os-user`，reviewer `os-amireux`。
  - `dec-79a3cd27d06be97f` — L3 `risk_acceptance`（NE→PASS 升级/风险接受），状态 `APPROVED`，`responses[0].identity_verified=true`，`input_hash=gate_hash=e8aaf7014932f65e6fff7f1a6d91684807d6ff026b5470aad33e6ae5039d28ab`（与任务给定一致）。
- 约束执行：本审核只读；未修改仓库、未 commit、未 push。唯一写操作 = 本报告写入 `/tmp/a09-final-independent-review-2.md`。

---

## 0. 结论（先说）

**A09 = PASS（限定范围：被审归档 change 的证据可信性 + REQ-1/REQ-2 验收成立）。**

理由摘要：
- 五条指定命令全部实际执行并记录；四条实质性验收（重签可验证、单测、归档校验入口、共享输入哈希）全部通过；`verify.py all` 唯一失败项恰为任务预告的 runtime 副本 `revision`。
- 未发现**伪造**：决策库签名在外部 key 下 `verified=true`；共享输入 5 项哈希全部匹配；supersession 的 authority 与 4 项历史文件哈希全部匹配（旧归档文件字节未改）；归档 G0/G2/G3/G5 基准哈希可复算并被 `verify.py archive` 判 PASS。
- 用户已用 `dec-79a3cd27` 显式接受「同宿主/同 OS 用户/无记忆子代理」独立性上限，故不因「非全新会话」重判 NE。

**但这不是一张「干净结项」。** carrier（A09 载体 change）本身仍有多处**未登记/未闭环**的规则级缺口（见 §4 A–F）。按用户自设口「仍存在未登记的未闭环缺陷则不应给 PASS」，这些缺口若按 **carrier 级**口径衡量，足以把结论压到 FAIL/不予签核。本报告把 PASS 明确**限定在「归档 change 的审计闭合」这一被审对象**，并逐条列出阻断 carrier 过 G2/G5 的条件。

---

## 1. 指定命令 / 退出码 / 关键输出

### 命令 1 — decision_ctl verify（归档决策库）
```
OPENSPEC_DECISION_HMAC_KEY_FILE="$HOME/.config/openspec-workflow/decision.key" \
  python3 scripts/decision_ctl.py verify \
  --change-dir openspec/changes/archive/2026-12-01-trusted-evidence-and-reuse-precision --json
```
- 退出码：**0**
- 关键输出：
  - `"verified": true`
  - `"problems": []`
  - `store.total = 16`，`INVALIDATED=1 / APPROVED=13 / CANCELLED=2`，`key_id=f2a66b623f8d5daa`
- 说明：外部 key 验证通过，13 条 APPROVED 决策在外部 key 下验签成立。

### 命令 2 — 单元测试
```
python3 -m unittest tests.test_unified_decision tests.test_workflow_runtime
```
- 退出码：**0**
- 关键输出：`Ran 79 tests in 13.280s` → `OK`
- 补充（本审核追加）：`python3 -m unittest tests.test_identity_verifier tests.test_flow_integration` → `Ran 30 tests`，退出码 0，`OK`（覆盖新增 `cmd_resign` 与 `check_archive` 测试）。

### 命令 3 — verify.py all（全量）
```
OPENSPEC_REQUIREMENT_HMAC_KEY_FILE="$HOME/.config/openspec-workflow/ra.key" \
  python3 scripts/verify.py all
```
- 退出码：**1**
- 关键输出：
  - `PASS=43 FAIL=1 SKIP=2`
  - `「OpenSpec 产物齐全」: fail（失败：['revision']）`
  - `「业务门禁通过」: pass`
  - 唯一 FAIL 详情：
    ```
    ❌ revision: FAIL
       关键文档集 = AGENTS.md + WORKFLOW.md + docs/glossary.md
       复算 revision = 668283ec7367
       ~/.zcode/skills/openspec-sdd/SKILL.md → 1545e909cda7
       ~/.cursor/skills/sdd/SKILL.md → 1545e909cda7
       派生标记 1545e909cda7 ≠ 复算值 668283ec7367
    ✅ copies: PASS（两副本逐字节一致，sha256 8cafb5028dc60bea…）
    ```
- 判断：失败项**仅剩 runtime 副本 revision**，符合任务 #5 的预期。成因 = carrier 对规则层（`AGENTS.md`/`WORKFLOW.md`/`docs/glossary.md`）做了未提交改动 ⇒ 复算 revision 变为 `668283ec7367`，而用户作用域的两份派生副本仍为 `1545e909cda7`，未回同步。

### 命令 4 — verify.py archive（归档显式校验入口）
```
python3 scripts/verify.py archive --change 2026-12-01-trusted-evidence-and-reuse-precision
```
- 退出码：**0**
- 关键输出：
  ```
  ✅ archive: PASS
     G0: baseline-hash e52b1b837423 与归档产物一致
     G2: baseline-hash 8159759b0b6d 与归档产物一致
     G3: baseline-hash 6c7f99cf66da 与归档产物一致
     G4: N/A 接受（语义审查）
     G5: baseline-hash f12a46ad9b73 与归档产物一致
  PASS=1 FAIL=0 SKIP=0
  ```
- 说明：读 `scripts/verify.py::check_archive` 实现——它从归档 workpad 解析 G0/G2/G3/G4/G5 行，要求 `结论=pass 且 verified=true`，并对被审产物集**复算** baseline-hash 后比对；G4 允许合法 N/A。这是**实质性复算**，不是橡皮章。REQ-2（「归档 change 有显式 verify 入口」）成立。

### 命令 5 — carrier 状态核对
- `verify.py all` 失败项：**仅 `revision`**（见命令 3），无其他 FAIL。
- carrier workpad（`openspec/changes/a09-audit-closure-and-review-delegation/workpad.md`）：**门禁记录表为空**，进度条目 0 条；`verify.py metrics` 亦报「a09…/workpad.md：进度 0 条」。`gate-bindings.json` 的 G2/G4/G5 全部为 `"baseline_hash": "PENDING"`。
- 结论：**carrier 尚未通过 G0–G3（事实上连一条门禁行都没有）**。按任务要求如实记录；carrier 属在建状态，非本次被审对象。

---

## 2. 追加完整性核对（本审核自主执行）

| 核对项 | 方法 | 结果 |
|---|---|---|
| 共享输入 5 项哈希 | `a09-shared-inputs.json` 逐项 sha256 | **全部 MATCH**（含 final-acceptance-matrix / fh10-all-phases / review-report-fh10 / a09-supersession.json / a09-decision-resign.json） |
| supersession 权威哈希 | archive `.flow/requirements.json` | **MATCH** `db8f7d8a7bf8b085…`（与 overlay 声明一致） |
| supersession 历史文件哈希 | 4 个旧文件 sha256 | **全部 MATCH**（旧归档文件字节未改，符合 overlay「不修改旧归档」声明） |
| `resign` 是否可能伪造 | 读 `scripts/decision_ctl.py::cmd_resign` | 先校验 `record_sha256` 与规范 payload 一致，仅回填缺失 `challenge` 并重签；**不改** status/identity/responses身份。无损/无伪造路径。 |
| challenge 绑定 | 读 `scripts/wf/decision/store.py` diff | 新增：response `challenge` 缺失或不匹配 ⇒ problem。**加强**了绑定。 |
| 决策状态明细 | 逐条读 `.decisions/decisions/dec-*.json` | 13 APPROVED（其中仅 `dec-e1b38`、`dec-79a3cd`、以及 INVALIDATED 的 `dec-112dc` 为 `identity_verified=true`）；requirement_scope/release_irreversible 类均为 `identity_verified=false`（详见 §4-F）。 |
| 冻结 SHA 是否包含 A09 实现 | `git show 9a3230c:scripts/verify.py`、`:scripts/decision_ctl.py` | 冻结 SHA **无** `check_archive`、**无** `cmd_resign`；二者仅存在于**未提交工作树**。归档目录内 tracked 文件相对冻结 SHA **无改动**（`git status` 对 archive 为空）。 |
| `.decisions`/`.flow` 是否入库 | `git check-ignore` | 均被 `.gitignore`（`.decisions/` 第 26 行、`.flow/` 第 23 行）忽略 ⇒ 决策库与需求基线是**本地运行时状态**，不在冻结 SHA 内。 |

---

## 3. 关键判定依据（为何判 PASS）

1. **REQ-1（旧决策库可用外部 key 重签并验证）= 成立**：命令 1 `verified=true, problems=[]`，key_id `f2a66b623f8d5daa`；`resign` 逻辑不触及身份字段，13 条 APPROVED 签名链有效。
2. **REQ-2（归档 change 有显式 verify 入口）= 成立**：命令 4 `archive: PASS`，G0/G2/G3/G5 基准哈希复算一致，G4 合法 N/A；入口已纳入 `verify.py` 子命令与 `WORKFLOW.md` 命令表（`verify.py all` 的 `commands` 检查 PASS：49 子命令 / 49 行）。
3. **未发现伪造**：共享输入与历史文件哈希全匹配；决策签名在外部 key 下全部有效；身份为 OS-user command 验证（`verified_by=command:os-user`），且该身份上限已被 `dec-79a3cd27` 显式接受（假设 A-1 标 `validated`、Q1 标「已答（批准）」）。
4. **唯一全局失败 = runtime 副本 revision**，即用户预判并由 `dec-79a3cd27` 接受范畴内的「规则层已改、用户作用域副本未回同步」状态；不影响归档证据可信性。
5. **不重判 NE**：用户已显式接受独立性上限；本次复审未发现新的、未被接受的伪造。

---

## 4. 残余风险 / 未闭环项（**carrier 级**，阻断 carrier 过 G2/G5）

> 说明：以下 A–F 大多属**在建 carrier change** 的缺口，均有落点但**尚未闭环/未登记**。它们不否定「归档证据可信」这一 A09 子结论，但在 carrier 通过 G2/G3/G5 前**必须**处置。若以「未登记的未闭环缺陷 ⇒ 不 PASS」按 carrier 口径从严解释，本审核的整体结论应下调为 **FAIL / 不予签核**。

- **A. NE→PASS 决策引用了不存在的证据文件（真实缺陷，未登记）**
  `dec-79a3cd27d06be97f.evidence_refs = ["evidence/a09-final-independent-review.md"]`，全仓 `find` 无此文件；决策库 `verify` **不校验 evidence_ref 存在性**，故静默通过。这正是本流水线「幽灵引用清零 / 证据不得只落在临时目录（L-12）」所禁止的形态。**建议**：把本报告（#2）提升进仓库 `evidence/` 或修正该 ref，并让 `decision verify` 增加 evidence_ref 存在性校验。

- **B. carrier 是「规则变更类 change」但缺少运行时副本 DoD 条与死文档声明（真实规则违反，未登记）**
  `git diff` 显示 carrier 改了规则层三件套（`AGENTS.md` +1、`WORKFLOW.md` +5、`docs/glossary.md` +3，新增 `independent_review_delegation` 与 `verify.py archive` 行）。按 `AGENTS.md`「运行时副本是派生副本（防再漂移）」：规则变更类 change 的规约集**至少一份 DoD** 必须含「运行时副本已同步，且其派生标记的 `revision` 已更新」条；未授权同步时须**显式声明**「运行时副本未同步 ⇒ 运行时不生效（死文档状态）」并作为遗留风险移交。现状：carrier `spec.md` 的 DoD **无**该条；`revision` 实测 FAIL；全 carrier 检索无任何死文档/degraded 声明。**必须先补 DoD 条并在 G2 前决定「同步（需用户授权）」还是「显式声明死文档」。**

- **C. 身份验证器被放宽且无测试/无登记（信任链，未闭环）**
  `eval/intent/runner/identity_verifier.py`（被 `scripts/decision_ctl.py` 用于身份验证）：
  `if runner and reviewer in (runner, reviewer_id):` → `if runner and reviewer == runner:`，即**不再拒绝** `reviewer == reviewer_id`（当 runner 非空）。该改动未附测试、未登记。可能为修正「reviewer 名 == reviewer_id（os-amireux）」的误报，但它落在身份信任链上，属审计敏感改动。**建议**：补测试并登记理由（正/反对照）。

- **D. carrier 需求集自相矛盾：REQ-1..5 vs 签名基线 REQ-1..2（未闭环）**
  carrier `.flow/requirements.json` 与 `evidence/requirement-baseline.json` 的签名基线只有 **REQ-1、REQ-2**；但 `clarify.md`（intake 报 `reqs=5`）、`requirement-trace.md`、`evidence/coverage-matrix.md` 列了 **REQ-1..REQ-5**，且 coverage 的 REQ-2、REQ-4 状态为 **planned（未 passing）**。`verify.py coverage/test-evidence` 的 PASS 是**自指**（从矩阵自身派生 REQ，而非对签名基线对账），因而未能发现该背离。**建议**：收敛为单一需求集并在 G2 前完成对账。

- **E. 冻结 SHA 不含 A09 实现；证据落在被 gitignore 的本地目录（可复现性受限）**
  冻结 `9a3230c` 的 `verify.py`/`decision_ctl.py` **无** `archive`/`resign`；实现仅存在于**脏工作树**。决策库与 `.flow/requirements.json` 被 `.gitignore` 忽略 ⇒ 他人以冻结 SHA 无法复现「重签 + 归档校验」状态。这是 A09 证据的**可复现性上限**（依赖本机本地状态）。本报告被要求输出到 `/tmp`，与 A 的「证据只在 /tmp」同型。**建议**：把 A09 实现与其决策/基线证据纳入版本库或显式登记为「本地运行时状态、依赖宿主 key」。

- **F. 历史人类审批多为 `identity_verified=false`（身份强度弱，已被接受但需登记）**
  归档 16 条决策中，`requirement_scope`、`release_irreversible` 等历史 APPROVED 均 `identity_verified=false`；仅两条 A09 决策为 true。即归档的「需求基线确认 / 发布批准」本身**非强身份**。该风险已被 `dec-79a3cd27`（NE→PASS 风险接受）与假设 A-1 覆盖，但应在 carrier 的遗留风险与归档 sync 报告中**明写**，避免被 PASS 表述掩盖。

---

## 5. 复审声明

- 本报告为「无记忆子代理」审核产物，**不是全新独立会话**；共享输入严格限于任务给定的 brief + 共享文档清单（哈希已复核）。独立性上限已由 `dec-79a3cd27d06be97f` 显式接受。
- 本结论 **PASS 仅对「被审归档 change 的审计闭合（证据可信 + REQ-1/REQ-2）」成立**；不构成对 carrier `a09-audit-closure-and-review-delegation` 已通过 G2/G3/G5 的宣称。carrier 门禁状态实测为**未通过（空台账、PENDING）**。
- 本审核未读取任何既往 `/tmp/a09` 报告；未修改仓库、未 commit、未 push。

### 结论一览

| 项 | 结果 |
|---|---|
| 命令 1 decision_ctl verify | ✅ exit 0，verified=true |
| 命令 2 单测（79） | ✅ exit 0，OK |
| 命令 3 verify.py all | ⚠️ exit 1，PASS=43/FAIL=1/SKIP=2，唯一 FAIL=`revision`（runtime 副本未同步） |
| 命令 4 verify.py archive | ✅ exit 0，archive PASS（G0/G2/G3/G5 复算一致，G4 N/A） |
| 命令 5 carrier 状态 | 记录：carrier 未过 G0–G3（空门禁台账，bindings PENDING） |
| 共享输入/历史哈希 | ✅ 全 MATCH |
| 伪造检查 | ✅ 未发现伪造 |
| **A09 判定** | **PASS（限定：归档审计闭合 + REQ-1/REQ-2）**；carrier 级残留 A–F 为阻断项 |
