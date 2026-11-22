# 缺口攻击清单：verify-json-summary

| # | 攻击 | 严重度 | 结果 | 处置 |
|---|------|--------|------|------|
| A1 | 只测 JSON 解析，不测计数一致 | 高 | 覆盖 | T-JSON-02 对照人类输出 |
| A2 | 不测未知 change | 高 | 覆盖 | T-ERR-01 失败行 + exit 1 |
| A3 | 破坏人类输出 | 中 | 覆盖 | T-COMPAT-01 |
| A4 | 把 `selftest --json` 当目标 | 低 | 非目标 | 明确 Non-Goal |
