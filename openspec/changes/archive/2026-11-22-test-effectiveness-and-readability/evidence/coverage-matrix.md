# Coverage Matrix: test-effectiveness-and-readability

**Change**: `test-effectiveness-and-readability`
**Owner**: testing-integration

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| REQ-RESULTS | 合规汇总+明细 | 负：passing 无匹配 ID | T-TE-01 | L1 | `python3 scripts/verify.py selftest` → 抓住 passing 无匹配 | passing |
| REQ-STRATEGY | §5 五小节 | 负：删节 | CHK-TE-02 | L1 | `rg -n "### 5\\." templates/test-strategy.md` → 命中 5.1–5.5 | wired |
| REQ-EVIDENCE | 占位拒绝 + 类型纪律 | 负：passing+（示例）；static-check 冒充 | T-TE-03 | L1 | `python3 scripts/verify.py selftest` → 抓住占位与 static-check 冒充 | passing |
| REQ-METRICS | 五行齐全或 N/A | 负：缺 lint；代理 wc/rg/-V | T-TE-04 | L1 | `python3 scripts/verify.py selftest` → 抓住缺 lint 与代理指标 | passing |
| REQ-REVIEW | 审查节 | 负：缺节 | CHK-TE-05 | L1 | `rg -n "代码质量度量" templates/review-report.md` → 命中 | wired |
| REQ-WIRE | 命令表 | 负：删命令表行 | T-TE-06 | L1 | `python3 scripts/verify.py commands` → PASS 差集空 | passing |
