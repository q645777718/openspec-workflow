# A12 独立验收报告（同工作树 · 独立上下文）

- 冻结 commit：`ceccd6371378fcdb9fc5cd6f0f135597054faa8c`
- 分支：`a09-closure`
- 工作树：`/Users/amireux/Documents/project/openspec-workflow`（直接使用既有工作树，未 clone、未新建 worktree）
- 验收会话：A12（全新、无记忆、只读；未修改仓库 tracked 文件，未 commit，未 push）
- 日期：2026-12-01

---

## 1. HEAD 与工作树状态

命令：

```
git rev-parse HEAD          # EXIT 0 -> ceccd6371378fcdb9fc5cd6f0f135597054faa8c
git status --porcelain      # EXIT 0 -> （无输出，工作树干净）
```

- HEAD 与冻结 commit **完全一致**。
- `git status --porcelain` 无任何输出 ⇒ 无 tracked 文件被修改/新增/删除。
- 验收运行前后各检查一次，均干净。

## 2. 单元测试（默认）

命令：

```
python3 -m unittest discover -s tests
```

- **EXIT: 0**
- 关键输出：`Ran 581 tests in 55.956s` / `OK (skipped=5)`

## 3. 单元测试（CI=1）

命令：

```
CI=1 python3 -m unittest discover -s tests
```

- **EXIT: 0**
- 关键输出：`Ran 581 tests in 55.409s` / `OK (skipped=5)`

## 4. 校验器全量

命令：

```
OPENSPEC_REQUIREMENT_HMAC_KEY_FILE="$HOME/.config/openspec-workflow/ra.key" \
  python3 scripts/verify.py all
```

- **EXIT: 0**
- 关键输出：
  - `PASS=44 FAIL=0 SKIP=2`
  - `「OpenSpec 产物齐全」: pass`
  - `「业务门禁通过」: pass`
  - `✅ revision: PASS`（复算 revision = `668283ec7367`）
  - `✅ copies: PASS`（运行时副本 sha256 `613fc408a30360e8…`，两份一致）
  - `✅ skills: PASS`（基线文件数 = 80，当前 = 80）
  - `✅ experts: PASS`（专家文件数 = 17）
- 说明：输出中存在多条 `ADVISORY: ERROR`（意图卡/追溯等 advisory 项，位于 **其它** change：`a09-audit-closure-and-review-delegation`、`approval-gate-bootstrap`、`expert-context-governance`、`unified-human-decision-orchestration`）。这些是 **advisory**（默认只记录不阻断），**不影响**退出码，也不属于本次被验收的归档 change。

## 5. 归档核对（verify.py archive）

命令：

```
python3 scripts/verify.py archive --change 2026-12-01-trusted-evidence-and-reuse-precision
```

- **EXIT: 0**
- 关键输出：
  ```
  ✅ archive: PASS
       G0: baseline-hash e52b1b837423 与归档产物一致
       G2: baseline-hash 8159759b0b6d 与归档产物一致
       G3: baseline-hash 6c7f99cf66da 与归档产物一致
       G4: N/A 接受（语义审查）
       G5: baseline-hash f12a46ad9b73 与归档产物一致
  PASS=1 FAIL=0 SKIP=0
  「OpenSpec 产物齐全」: NOT EVALUATED（0 项适用检查；0 项 SKIP）
  「业务门禁通过」: NOT EVALUATED（0 项适用检查；0 项 SKIP）
  ```
- 说明：该子命令只聚合 archive 段检查，两个分组为 `NOT EVALUATED`（无适用检查项），**不能**据此推断全量通过；全量通过以第 4 项 `verify.py all` 为准。

## 6. 归档门禁（flow_gate archived）

命令：

```
OPENSPEC_REQUIREMENT_HMAC_KEY_FILE="$HOME/.config/openspec-workflow/ra.key" \
  python3 scripts/flow_gate.py archived \
  --change-dir openspec/changes/archive/2026-12-01-trusted-evidence-and-reuse-precision
```

- **EXIT: 0**
- 关键输出：
  - `PASS: archived`
  - `requirement-hardening: baseline v3 OK`
  - `必需门禁（tier=high，archived）= ['G0', 'G2', 'G3', 'G4', 'G5']`
  - `门禁基准: G0/G2/G3 baseline-hash 与当前产物一致`
  - `门禁基准: G4 N/A 接受（语义审查，以独立审查报告 review-report-fh10.md 为证据）`
  - `门禁基准: G5 baseline-hash f12a46ad9b73 与当前产物一致`
  - `归档批准: dec-e112847280b8146e 绑定 G5 f12a46ad9b73`
  - `规则包已加载：['core', 'phase-5']`
  - `项目知识已刷新（Phase 5）：assets=42`
  - `项目知识上下文: Phase 5 已注入（layers=12，CodeGraph hits=20）`

## 7. 运行态核对

### 7.1 六个 `project-context-phase-*.json`

位置（归档 change 内，共 6 个，phase 0–5）：

```
openspec/changes/archive/2026-12-01-trusted-evidence-and-reuse-precision/.flow/project-context-phase-{0,1,2,3,4,5}.json
```

每个文件均为合法 JSON，顶层键 = `phase/owner/status/layers/provenance/bytes/codegraph/generated_at`，`status` 均为 `OK`：

| 文件 | phase | status | layers |
|------|------:|--------|-------:|
| project-context-phase-0.json | 0 | OK | 9 |
| project-context-phase-1.json | 1 | OK | 10 |
| project-context-phase-2.json | 2 | OK | 9 |
| project-context-phase-3.json | 3 | OK | 10 |
| project-context-phase-4.json | 4 | OK | 8 |
| project-context-phase-5.json | 5 | OK | 12 |

### 7.2 决策库（decision_ctl verify，带 decision key）

命令：

```
OPENSPEC_DECISION_HMAC_KEY_FILE="$HOME/.config/openspec-workflow/decision.key" \
  python3 scripts/decision_ctl.py verify \
  --change-dir openspec/changes/archive/2026-12-01-trusted-evidence-and-reuse-precision --json
```

- **EXIT: 0**
- 关键输出：
  - `verified = True`
  - `problems = []`
  - `store = { root: …/2026-12-01-trusted-evidence-and-reuse-precision/.decisions, total: 16, by_status: {INVALIDATED: 1, APPROVED: 13, CANCELLED: 2}, key_id: f2a66b623f8d5daa }`

---

## A12 结论

**同工作树独立上下文通过。**

依据：

- HEAD = 冻结 commit `ceccd63`，工作树干净（验收前后一致，无 tracked 改动）。
- 单元测试两轮（默认 / `CI=1`）均 `581 tests OK (skipped=5)`，EXIT 0。
- `verify.py all` = `PASS=44 FAIL=0 SKIP=2`，OpenSpec 产物齐全与业务门禁均 pass，EXIT 0；revision 复算、运行时副本、技能基线、专家数与基线一致。
- `verify.py archive` 与 `flow_gate.py archived` 均 PASS（G0/G2/G3/G5 基准哈希与归档产物一致，G4 合法 N/A 语义审查），EXIT 0。
- 归档 change 的 6 个 `project-context-phase-*.json` 全部合法且 `status=OK`。
- 决策库 `decision_ctl verify` 带 decision key：`verified=True`、`problems=[]`、16 条记录（13 APPROVED / 2 CANCELLED / 1 INVALIDATED）。

## 限制声明

- 本结论为「**同工作树独立上下文通过**」：验收直接复用既有工作树与既有 ignored 运行态（`.flow/`、`.decisions/`、`.openspec/`、`.codegraph/` 保留未删改），**不是**「干净环境复现通过」。未执行 clone 或全新 worktree，不能据此声称干净环境可复现。
- 运行 `verify.py all` 时出现的 `ADVISORY: ERROR` 属其它 change 的 advisory 项，不阻断、不影响退出码，**不**构成本次归档 change 的缺陷；但如实记录以免误读。
- `verify.py archive` 两个末端分组显示 `NOT EVALUATED`（该子命令 0 项适用检查），不视为归档 change 失败；全量通过的判定依据是 `verify.py all` 的成功退出码与分组 pass。
- 本次只读验收：未修改任何 tracked 文件、未 commit、未 push；仅在 `/tmp` 写入本报告与命令日志。
