# Coverage Matrix: verify-json-summary

**Change**: `verify-json-summary`
**Owner**: testing-integration

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| REQ-JSON | 有效 JSON | 正：`all --json` 可被 json.load 解析 | T-JSON-01 | L1 | `python3 scripts/verify.py all --json --change verify-json-summary` → exit=0；`json.load` 成功；keys 含 change_filter/pass/fail/skip/rows | passing |
| REQ-JSON | 计数一致 | 正：JSON 计数与人类输出一致 | T-JSON-02 | L1 | JSON：`29 0 1`；人类：`PASS=29 FAIL=0 SKIP=1` | passing |
| REQ-EXIT | 退出码 | 正：成功 0；未知 change 1 | T-EXIT-01 | L1 | 成功命令 exit=0；`--change does-not-exist` exit=1 | passing |
| REQ-COMPAT | 人类输出 | 正：不带 --json 时仍有计数与双结论 | T-COMPAT-01 | L1 | `python3 scripts/verify.py all` → `OpenSpec 产物齐全: pass`、`业务门禁通过: pass` | passing |
| REQ-ERR | 未知 change | 负：`--json --change does-not-exist` 输出失败行并退出 1 | T-ERR-01 | L1 | exit=1；fail=1；FAIL 行 check=`change-filter` | passing |
| REQ-ERR | 单检查 JSON | 正：`revision --json` 可解析 | T-JSON-03 | L1 | `python3 scripts/verify.py revision --json` → exit=0；`1 0 0`；check=`revision` | passing |
| REQ-PRESENCE | 阶段产物存在性 | 负：去掉 coverage 后 presence FAIL；恢复后 PASS | T-PRES-01 | L1 | 移除 coverage-matrix.md → exit=1 且 FAIL 行含 `缺 coverage-matrix.md`；恢复 → exit=0 PASS=1 | passing |
