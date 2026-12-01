# A09 状态对账（Supersession Overlay）

**Change**: `a09-audit-closure-and-review-delegation`
**被对账归档 change**: `2026-12-01-trusted-evidence-and-reuse-precision`
**权威**: `evidence/a09-supersession.json`

## 结论

旧归档 change 中的以下快照在 A09 复核时按 **HISTORICAL** 处理，不再作为当前状态：

| 文件 | 旧状态 | 处理 |
|------|--------|------|
| `evidence/requirement-ledger-status.md` | NE | HISTORICAL；被签名 baseline 取代 |
| `evidence/fh09-interview-status.txt` | exploring/unsigned | HISTORICAL；被签名 baseline 与 9 轮真实弹窗记录取代 |
| `defect-closure-report.md` §5/§8 | NE/drift 快照 | HISTORICAL；时点快照，不覆盖后续重过门禁 |
| `workpad.md` 第 52 行 | 无真实 requirement_scope 批准 | HISTORICAL；以当前签名 baseline 与 `dec-23a75444089eff24` 为准 |

当前权威：

- `.flow/requirements.json`：`status=confirmed`、`version=3`、`semantic-v2`、HMAC 签名可由外部 `ra.key` 复算；
- 决策证据：旧 `.decisions` 已由 `decision_ctl resign` 使用外部 decision key 重签；证据见 `a09-decision-resign.json`。

## 约束

- 本 overlay 只做**历史引用标注**（HISTORICAL）：不修改旧归档文件、不改旧 G5。
- **不对 `workpad.md` 作「字节未改 / 冻结」断言**：workpad 是单一权威状态源，按设计被 G3/G5 的复算集恒定剔除（`gate_files` 剔除 `workpad.md`），不纳入字节级复算。
- 旧归档产物的**可执行完整性证据 = `verify.py archive` 对旧 change 的 G0/G2/G3/G5 基准复算**（实测 `archive: PASS`，G0/G2/G3/G5 baseline 均与归档产物一致），而不是对旧文件的「逐字节不变」声明。
- 引用旧文件时必须同时引用本 overlay，并以 HISTORICAL 标注解释其非当前性。
- 若 FH09 需要从 NE 升级为 PASS，必须另有一条 `identity_verified=true` 的升级决策；overlay 不替代该决策。
