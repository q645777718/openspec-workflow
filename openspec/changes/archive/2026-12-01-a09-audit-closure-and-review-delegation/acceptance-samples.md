# Acceptance Samples: a09-audit-closure-and-review-delegation

| 判据 | 层 | VERIFY | 正常路径 | 边界/异常 |
|------|----|--------|----------|-----------|
| A09-1 | L3 | `decision_ctl verify` | 带 key true | 缺签名 NE |
| A09-2 | L2 | unittest | challenge 一致 | 错 challenge 拒绝 |
| A09-3 | L3 | `verify.py archive` | PASS | 哈希不符 FAIL |
| A09-4 | L3 | decision + report | delegated 字段齐全 | 缺字段报告不成立 |
| A09-5 | L3 | G3/G5 基准复算 | 旧归档产物基准一致 | 篡改→baseline 不符 FAIL |

## REQ ↔ AS 映射

> 与签名基线一致：签名需求 = REQ-1、REQ-2；A09-4/A09-5 为衍生验证项（支撑 REQ-1/REQ-2）。

| REQ-ID | AS 判据 ID |
|--------|------------|
| REQ-1（旧 store 重签并验证） | A09-1, A09-2 |
| REQ-2（归档 verify 入口） | A09-3 |
| （衍生，支撑 REQ-1） | A09-4 |
| （衍生，支撑 REQ-2） | A09-5 |

## Failure ↔ AS 映射

| 失败模式 | AS |
|----------|----|
| 未签名 | A09-1 |
| challenge 不符 | A09-2 |
| 归档哈希漂移 | A09-3 |

## 必过 / 必失败样本（positive / negative）

> 成对给出：`G-` = 必过样本（positive），`B-` = 必失败样本（negative）。样本为可复跑命令/输入。

| AS | positive（G-） | negative（B-） |
|----|----------------|----------------|
| A09-1 | `G-A09-1`：`decision_ctl verify --change-dir <a09> --json`（带 decision key）→ `verified: true` | `B-A09-1`：无 key / 错 key 运行 `verify` → `verified: false`　或 篡改某 `dec-*.json` 后 `verify` → problem |
| A09-2 | `G-A09-2`：`unittest tests.test_unified_decision`（challenge 一致路径）→ `OK` | `B-A09-2`：构造 response 缺 `challenge` 或 challenge≠presentation.challenge → `store.verify()` 报 `missing challenge binding` / `challenge mismatch` |
| A09-3 | `G-A09-3`：`verify.py archive --change 2026-12-01-trusted-evidence-and-reuse-precision` → `archive: PASS` | `B-A09-3`：篡改归档产物使 baseline 漂移 → `archive: FAIL`（`baseline-hash 不符`） |
| A09-4 | `G-A09-4`：delegated 报告含 `review_mode/delegation_decision/context_inheritance=none/shared_inputs` 且 identity true → 成立 | `B-A09-4`：缺任一 delegated 字段 或 `agent-mediated` 用于 L3 → 报告不成立 |
| A09-5 | `G-A09-5`：`python3 scripts/verify.py archive --change 2026-12-01-trusted-evidence-and-reuse-precision` → `archive: PASS`（G0/G2/G3/G5 基准一致；workpad 不入复算集） | `B-A09-5`：篡改旧归档 evidence 文件使 G3 基准漂移 → `archive: FAIL`（baseline 不符） |

- 样本分层：positive = 必过（G-），negative = 必失败（B-）；两端均可复跑。
