# Coverage Matrix: requirement-ambiguity-mapping

**Change**: `requirement-ambiguity-mapping`
**Owner**: testing-integration

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| REQ-SCAN | 适用强制正 | 负：删 §2′ ⇒ ambiguity-scan FAIL | T-AM-01 | L1 | `python3 scripts/verify.py selftest` → 抓住删 §2′ | passing |
| REQ-SCAN | ≥4 行 ≥2 类 | 负：4 行同类凑数 | T-AM-02 | L2 | `python3 scripts/verify.py ambiguity-scan --strict --change requirement-ambiguity-mapping` → PASS | passing |
| REQ-EXMAP | P0 有 WHEN/THEN | 负：P0 无例子 | T-AM-03 | L2 | `python3 scripts/verify.py ambiguity-scan --change requirement-ambiguity-mapping` → PASS | passing |
| REQ-SRC | 来源四枚举 | 负：来源=猜测 | T-AM-04 | L1 | `python3 scripts/verify.py selftest` → 抓住来源=猜测 | passing |
| REQ-RECALL | 双计数齐全 | 负：缺加戏行 | T-AM-05 | L1 | `python3 scripts/verify.py selftest` → 抓住 §7 少计数 | passing |
| REQ-WIRE | 命令表含名 | 负：删命令表行 | T-AM-06 | L1 | `python3 scripts/verify.py commands` → PASS 差集空 | passing |
| REQ-XREF | 提案引用摘要 | 负：复制全表冒充引用 | T-AM-07 | L1 | `rg -n "见 clarify §2′" templates/proposal.md` → 命中 | passing |
