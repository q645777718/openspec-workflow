# Acceptance Samples

| AS-id | 对应 | 输入 | 预期 | verify |
|-------|------|------|------|--------|
| AS-R1 | R1 | redo evidence verify-all | FAIL=0 且无 workpad FAIL | `verify.py all --change implementation-handoff-actions-redo` |
| AS-R2 | R2 | workpad G3/G4 | 台账=复算 | `verify.py workpad --change implementation-handoff-actions-redo` |
| AS-R3 | R4 | workpad 首行 | host:abs@rev | 人工+workpad |
| AS-R4 | R3 | D 归档目录 | 无同名嵌套 | `test ! -d archive/.../implementation-handoff-actions/` |

### seam × 边界类勾选

适用：台账/证据一致性；不适用运行时边界类 N/A。
