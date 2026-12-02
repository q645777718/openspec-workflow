# H1 Phase 3 再确认证据

**Change**: `cursor-sdd-e2e-dogfood`
**通道**: Cursor H1 fallback（结构化聊天 + `decision_ctl respond`）；**不是**原生弹窗。

## 决策

| decision_id | type | option | status |
|-------------|------|--------|--------|
| `dec-9b8fbf40f252cdda` | privilege_escalation | none | APPROVED |
| `dec-99285267e67a93e9` | budget_increase | hold | APPROVED |
| `dec-f6ae14c177bb9349` | rollback_or_rerun | first-run | APPROVED |

## 绑定

- input_hash: `fabc0d1ccc9ed2ea`
- gate_hash（创建时预览）: `G3:c1709beafeca`；证据落盘后 G3 聚合以前进后的台账行为准
- source: `host-mediated` / adapter=`cursor` / host-session=`cursor-chat-2026-12-02-sdd-e2e`
- responder: `amireux`

## 复跑（指纹刷新后）

```text
$ python3 scripts/flow_gate.py phase --change-dir openspec/changes/cursor-sdd-e2e-dogfood --phase 3
PASS: phase-3
  · 人工决策门禁: enforced（无阻塞）
  · requirement-hardening: baseline v1 OK
EXIT:0
```

探测：`decision_ctl probe --host cursor` → `level=H1`（见 `host-probe.json`）。
