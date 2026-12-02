# Test Results: cursor-sdd-e2e-dogfood

**Change**: `cursor-sdd-e2e-dogfood`
**Owner**: `testing-integration`（主 Agent 代录复跑输出；未自填 `verified`）
**日期**: 2026-12-02
**说明**: Type A 狗粮；G3 = 复跑既有脚本，无新可执行程序。完整命令输出见 `evidence/replay-commands.txt`。

## 汇总

| 字段 | 值 |
|------|-----|
| 命令 | `python3 scripts/verify.py …` + `decision_ctl status|probe` + `flow_gate phase 3` + `req_ctl status`（全文 `evidence/replay-commands.txt`） |
| 时间 | 2026-12-02T01:32:00Z |
| 通过 | 11 |
| 失败 | 0 |
| 跳过 | 0 |
| planned | 1（T-AS-ARCHIVE → G5） |
| 覆盖率 | N/A: 无产品源码 diff |
| 变异分 | N/A: 未执行变异测试 |
| 属性用例数 | N/A: 未引入属性测试 |
| 证据路径 | `evidence/test-results.md` + `evidence/replay-commands.txt` |

## 执行输出（摘要；全文在 replay-commands.txt）

```text
$ python3 scripts/verify.py workpad --change cursor-sdd-e2e-dogfood
workpad: PASS / gate-binding: PASS / EXIT:0

$ python3 scripts/verify.py clarify --change cursor-sdd-e2e-dogfood
clarify: PASS / EXIT:0

$ python3 scripts/decision_ctl.py status --change-dir openspec/changes/cursor-sdd-e2e-dogfood --phase 3 --json
gate.ok=true pending=[] / EXIT:0

$ python3 scripts/req_ctl.py status --change-dir openspec/changes/cursor-sdd-e2e-dogfood --json
state=confirmed hash=fabc0d1ccc9ed2ea / EXIT:0

$ python3 scripts/decision_ctl.py probe --host cursor --json
detected.host=cursor detected.level=H1 / EXIT:0

$ python3 scripts/flow_gate.py phase --change-dir openspec/changes/cursor-sdd-e2e-dogfood --phase 3
PASS: phase-3 / EXIT:0

$ python3 scripts/verify.py coverage|test-evidence|closed-loop|refactor-log --change cursor-sdd-e2e-dogfood
均 PASS / EXIT:0（test-evidence 有 advisory）
```

## 明细

| 测试 ID | 结果 | 类型 | 证据 |
|---------|------|------|------|
| T-AS-E2E-1 | pass | static-check | `verify.py workpad` → PASS；G0/G2 行可复算 |
| T-AS-E2E-2 | pass | static-check | `verify.py clarify` → PASS |
| T-AS-SCOPE | pass | static-check | QC V2；本轮无业务/主线实现 diff |
| T-AS-STOP | pass | static-check | design 停住路径已登记；本轮未触发 |
| T-AS-EVID | pass | static-check | `evidence/replay-commands.txt` 含命令+EXIT（25/25 EXIT:0） |
| T-AS-H1-1 | pass | static-check | `decision_ctl status` → ok；Phase3 前 H1 三项 APPROVED |
| T-AS-H1-2 | pass | static-check | 未批入口 FAIL 历史 + 批后 `flow_gate phase 3` PASS |
| T-AS-H1-3 | pass | static-check | `req_ctl status` → confirmed `fabc0d1ccc9ed2ea` |
| T-AS-HOST-1 | pass | static-check | `decision_ctl probe --host cursor` → level=H1 |
| T-AS-REUSE-1 | pass | static-check | `reuse-analysis.json` decision=REUSE；searches≥2 |
| T-PHASE3-H1 | pass | static-check | Phase3 三项 APPROVED 后 phase-3 PASS |
| T-AS-ARCHIVE | planned | static-check | 待 G5：`verify.py archive --change cursor-sdd-e2e-dogfood` |
