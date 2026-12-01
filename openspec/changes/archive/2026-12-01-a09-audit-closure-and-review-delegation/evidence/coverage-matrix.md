# Coverage Matrix: a09-audit-closure-and-review-delegation

> 测试 ID 与 `evidence/test-results.md` 明细一致；证据均为**仓库内命令 + 实际输出**（无 `sha256sum` 等仓外一次性命令）。

| 验证项 | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令 + 输出） | 状态 |
|--------|--------|-------------|---------|------|---------------------|------|
| A09-1 | store signed/unsigned | 负：缺签名 / 错 key / 篡改记录 → 拒绝 | T-A09-DECISION | L3 | `python3 -m unittest tests.test_unified_decision` → `Ran 50 / OK`；`decision_ctl verify`（带 key）verified true | passing |
| A09-2 | challenge match/mismatch/missing | 负：缺 challenge / 错 challenge → 拒绝；L2+terminal 缺 challenge→回填 expected 且可验 | T-A09-DECISION | L2 | `python3 -m unittest tests.test_unified_decision` → `Ran 50 / OK`（含 challenge 绑定 + `test_l2_terminal_missing_challenge_backfills_and_store_verifies` 回归） | passing |
| A09-3 | archive match/drift/missing | 负：归档哈希不符 → FAIL | T-A09-ARCHIVE | L3 | `python3 -m unittest tests.test_flow_integration` → `Ran 20 / OK`；`python3 scripts/verify.py archive --change 2026-12-01-trusted-evidence-and-reuse-precision` → `archive: PASS` | passing |
| A09-4 | review mode fresh/delegated/degraded | 负：缺 delegation 字段 → 拒绝 | T-A09-DELEGATION | L3 | `python3 scripts/verify.py reports` → PASS；`evidence/a09-final-independent-review.md` | passing |
| A09-5 | 旧归档产物 G3/G5 基准一致 vs 篡改 | 负：篡改旧 evidence 文件 → `verify.py archive` baseline 不符 → FAIL | T-A09-OVERLAY | L3 | `python3 scripts/verify.py archive --change 2026-12-01-trusted-evidence-and-reuse-precision` → `archive: PASS`（G0/G2/G3/G5 baseline 一致；workpad 按设计不入 G3/G5 复算集，不作字节冻结声明） | passing |
| — | identity reviewer≠runner | 负：reviewer==runner → 拒绝 | T-A09-IDENTITY | L2 | `python3 -m unittest tests.test_identity_verifier` → `Ran 12 / OK` | passing |
