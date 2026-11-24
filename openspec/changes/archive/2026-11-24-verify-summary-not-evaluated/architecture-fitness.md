# architecture-fitness · verify-summary-not-evaluated

## 1. 架构约束

| ID | 约束 | 说明 | 可执行核对命令 | 频率 |
|----|------|------|----------------|------|
| AC1 | 仅标准库 | 不引入第三方运行依赖 | `python3 -m py_compile scripts/verify.py` | 每次 G2/G3 |
| AC2 | 命令表不变 | 不新增子命令 | `python3 scripts/verify.py commands` | 每次 G3 |
| AC3 | 单一判定源 | 文本与 JSON 共用 `exit_code` | `python3 scripts/verify.py selftest` | 每次 G3 |

## 2. QAS fitness

| QAS | 可执行 fitness | 通过断言 | 证据指针 |
|-----|----------------|----------|----------|
| QAS-TRI | `python3 scripts/verify.py selftest` | 输出含「分组三态」断言行且退出 0 | evidence/test-results.md |
| QAS-EXIT | `python3 scripts/verify.py selftest` | 业务 FAIL 夹具退出 1；全空夹具退出 2 | evidence/test-results.md |
| QAS-JSON | `python3 scripts/verify.py all --json` | overall 与 segments 与文本一致 | evidence/verify-all.txt |
| QAS-GUARD | `python3 scripts/verify.py commands` | 42/42 且退出 0 | evidence/test-results.md |

## 3. Seam 影响面

| Seam | 是否触发 | 命令 | 输出摘要 | N/A 理由 |
|------|----------|------|----------|----------|
| S-1 | N/A | — | — | 理由：单文件汇总函数，无跨 seam/跨进程/新基础设施 |

## 4. ADR 一致性

| 引用 ADR | 可解析 | Consequences | Revisit Triggers | 备注 |
|----------|--------|--------------|------------------|------|
| N/A | N/A | — | — | 理由：本决策可逆且局部，无难回退全局决策 |
