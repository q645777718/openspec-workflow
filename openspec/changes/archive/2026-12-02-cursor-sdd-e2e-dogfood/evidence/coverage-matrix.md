# Coverage Matrix: cursor-sdd-e2e-dogfood

> 测试 ID 与 `evidence/test-results.md` 明细一致；证据均为仓库内命令 + 实际输出（见 `replay-commands.txt`）。

| 验证项 | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令 + 输出） | 状态 |
|--------|--------|-------------|---------|------|---------------------|------|
| V1-R1-1 | 台账门禁行形状 | 负：缺门禁行或 verified≠true → workpad FAIL | T-AS-E2E-1 | L1 | `python3 scripts/verify.py workpad --change cursor-sdd-e2e-dogfood` → PASS（G0/G2；写 G3 后复算） | passing |
| V1-R1-2 | 归档可读 | 负：无归档却宣称完成 → archive FAIL | T-AS-ARCHIVE | L1 | G5 跑 `python3 scripts/verify.py archive --change cursor-sdd-e2e-dogfood`；现 planned | planned |
| V2-R2-1 | 无业务/主线 diff | 负：出现业务功能 diff → QC return | T-AS-SCOPE | L1 | `qc-report.md` V2 pass；误触 `.opencode/agents/product-manager.md` 已 `git checkout` 回滚 | passing |
| V2-R2-2 | 洞则停住 | 负：失败后继续宣称通过 → 审查不通过 | T-AS-STOP | L1 | `rg -n 停住 openspec/changes/cursor-sdd-e2e-dogfood/design.md` → 命中失败模式行；本轮未触发停住 | passing |
| V3-R3-1 | 证据命令+输出 | 负：只有结论无输出 → 证据形状失败 | T-AS-EVID | L1 | `evidence/replay-commands.txt` + `test-results.md` 含命令与 EXIT | passing |
| V4-R4-1 | 未批阻断 | 负：未批却 PASS → 门禁纪律失败 | T-AS-H1-2 | L1 | 历史 phase 入口 NEEDS_DECISION；批后 `flow_gate phase 3` PASS | passing |
| V4-R4-2 | H1 真实答复 | 负：无答复或执行者自填 → 绑定失败 | T-AS-H1-1 | L1 | `decision_ctl status` APPROVED=10；含 Phase3 H1 三项 | passing |
| V5-R5-1 | 宿主 H1 诚实 | 负：叙述弹窗但探测非弹窗 → 诚实性失败 | T-AS-HOST-1 | L1 | `decision_ctl probe --host cursor` → level=H1 | passing |
