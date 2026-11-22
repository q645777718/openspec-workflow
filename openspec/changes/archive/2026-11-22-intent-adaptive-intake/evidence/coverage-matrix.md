# Coverage Matrix: intent-adaptive-intake

**Change**: `intent-adaptive-intake`
**Owner**: testing-integration

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| REQ-PROFILE | 合规画像 | 正：本 change clarify | T-INTAKE-01 | L1 | `python3 scripts/verify.py intake --change intent-adaptive-intake` → PASS（见 evidence/verify-runs.txt） | passing |
| REQ-PROFILE | 缺处置 | 负：Missing 无处置 + `--strict` ⇒ FAIL | T-INTAKE-02 | L1 | `python3 scripts/verify.py selftest` → 抓住「类型必答维度 Missing…intake strict FAIL」 | passing |
| REQ-TRACE | G2/G3 全覆盖 | 正：双文件齐 | T-TRACE-01 | L1 | `python3 scripts/verify.py trace --change intent-adaptive-intake` → PASS | passing |
| REQ-TRACE | 缺 REQ 行 | 负：strict FAIL | T-TRACE-02 | L1 | selftest `_trace_drop_req` → 抓住「trace 缺 REQ 行」 | passing |
| REQ-WIRE | 命令表 | 正：含 intake/trace | T-WIRE-01 | L2 | `python3 scripts/verify.py commands` → 子命令 35 / 命令表 35 | passing |
| REQ-WIRE | soft 不误伤 | 负：命令表删 intake 行 ⇒ commands FAIL | T-WIRE-02 | L2 | selftest「从命令表删去一行」同类；本仓 commands 正样本含 intake/trace | passing |
| REQ-AT00 | 字段解析 | 正：返工模式可解析 | T-AT00-01 | L1 | selftest「模板报告字段可解析」+「seed 进度计数为 1」 | passing |
| REQ-AT00 | 误匹配 | 负：原被审产物集不得命中 | T-AT00-02 | L1 | selftest「删掉报告的被审产物集字段 → reports FAIL」 | passing |
| REQ-EXAMPLE | 好样本 | 正：selftest 绿 | T-EX-01 | L3 | `python3 scripts/verify.py selftest` → exit 0 | passing |
| REQ-EXAMPLE | 坏样本漏检 | 负：缺 strict 负样本则 selftest 失败 | T-EX-02 | L3 | selftest 含 intake/trace strict 负样本断言 | passing |
