# Coverage Matrix: evidence-based-selection-order-redo

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| REQ-SO | §0 四行齐 | 负：删 §0 ⇒ selection-order FAIL | T-SO-01 | L1 | `python3 scripts/verify.py selftest` → 抓住删 §0；见 evidence/selection/selftest-catch.txt | passing |
| REQ-EXT | ③ 未触发有理由 | 负：③ 外链无「改变」⇒ FAIL | T-EXT-01 | L1 | `python3 scripts/verify.py selftest` → 抓住外查无改变；见 evidence/selection/selftest-catch.txt | passing |
| REQ-LOCAL | 含最小扩展 | 负：候选仅 Kafka/Redis ⇒ selection FAIL | T-LOC-01 | L1 | `python3 scripts/verify.py selftest` → 抓住纯外部候选；见 evidence/selection/selftest-catch.txt | passing |
| REQ-SPIKE | Spike 已验证 | 负：未验证且 Kill=无 ⇒ FAIL（机判） | T-SPK-01 | L1 | `python3 scripts/verify.py selection-order --change evidence-based-selection-order-redo --strict` → PASS；见 evidence/selection/selection-order-out.txt | passing |
| REQ-WIRE | 命令表 41 | 负：删命令表行 ⇒ commands FAIL | T-WIRE-01 | L1 | `python3 scripts/verify.py commands` → 子命令 41/命令表 41；见 evidence/selection/commands-out.txt | passing |
| REQ-NA | N/A 含沿用 | 负：N/A 无沿用句 ⇒ FAIL | T-NA-01 | L1 | `python3 scripts/verify.py selection-order --change evidence-based-selection-order-redo --strict` → PASS（本 change 非 N/A 路径）；见 evidence/selection/selection-order-out.txt | passing |
