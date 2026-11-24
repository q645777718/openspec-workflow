# Coverage Matrix: verify-summary-not-evaluated

**Change**: `verify-summary-not-evaluated`
**Owner**: testing-integration
**落点提示**: G3 证据副本见 `evidence/coverage-matrix.md`。

| 需求 ID | 等价类 | 边界/负样本 | 测试 ID | 层级 | 证据（命令+输出） | 状态 |
|---------|--------|-------------|---------|------|-------------------|------|
| REQ-TRI | EQ-TRI | 负：空组/全 SKIP 被判未评估而非 pass | T-TRI-01 | L1 | `python3 scripts/verify.py selftest` → 「分组三态」断言行 PASS | passing |
| REQ-NEV | EQ-NEV | 负：空业务组输出含 NOT EVALUATED 且不含该组 pass | T-NEV-01 | L1 | `python3 scripts/verify.py all` → 「业务门禁通过」: NOT EVALUATED | passing |
| REQ-EXIT | EQ-EXIT | 负：FAIL 与未评估并存 ⇒ 退出 1 | T-EXIT-01 | L1 | `python3 scripts/verify.py selftest` → 业务 FAIL 夹具断言 PASS | passing |
| REQ-JSON | EQ-JSON | 负：JSON 与文本返回码分叉（0 行差异） | T-JSON-01 | L1 | `python3 scripts/verify.py all --json` → overall=not_evaluated | passing |
| REQ-SELF | EQ-SELF | 负：删掉三态断言后 selftest 仍绿 | T-SELF-01 | L1 | `python3 scripts/mutation-verify-summary.py` → MUTATION CAUGHT | passing |
| REQ-DOC | EQ-DOC | 负：四份文档缺 NOT EVALUATED | T-DOC-01 | L1 | `rg -n "NOT EVALUATED" AGENTS.md WORKFLOW.md docs/glossary.md README.md` → 四份命中 | passing |
| REQ-COPY | EQ-COPY | 负：副本 revision 落后于规则集 | T-COPY-01 | L1 | `python3 scripts/verify.py revision` / `copies` → 均 PASS | passing |
| REQ-GUARD | EQ-GUARD | 负：命令表新增子命令破坏 42/42 | T-GUARD-01 | L1 | `python3 scripts/verify.py commands` → 42/42 | passing |
