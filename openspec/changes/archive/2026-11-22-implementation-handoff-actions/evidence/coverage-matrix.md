# Coverage Matrix

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| REQ-H1 | 三块齐备 | 正：契约含改前/改中/改后 | IT-1 | L1 | `python3 scripts/verify.py implement-trace --change implementation-handoff-actions --strict` → PASS；见 evidence/handoff/implement-trace.txt | passing |
| REQ-H1 | 缺改前块 | 负：删改前块 ⇒ implement-trace FAIL | IT-1N | L1 | `python3 scripts/verify.py selftest` → 抓住「删改前块」；evidence/handoff/selftest-catch.txt | passing |
| REQ-H2 | 复用无行号 | 负：复用无 path:line ⇒ FAIL | IT-2N | L1 | `python3 scripts/verify.py selftest` → 抓住「复用无 path:line」；evidence/handoff/selftest-catch.txt | passing |
| REQ-H2 | 缺维护任务 | 负：改后无维护任务 ⇒ FAIL | IT-2N2 | L1 | `python3 scripts/verify.py selftest` → 抓住「改后缺维护任务」；evidence/handoff/selftest-catch.txt | passing |
| REQ-H3 | 技能未改 | 正：implement 技能无 diff | IT-3 | L1 | `git status --short .opencode/skills/implement` → 空；evidence/handoff/skills-untouched.txt | passing |
| REQ-H3 | 误改技能 | 负：若改 implement 技能字节 ⇒ skills 基线 FAIL（本 change 未执行破坏，planned） | IT-3N | L1 | N/A planned：基线守卫；`python3 scripts/verify.py skills` | planned |
