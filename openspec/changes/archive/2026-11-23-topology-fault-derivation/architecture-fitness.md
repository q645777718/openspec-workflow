# architecture-fitness · topology-fault-derivation

## 1. 架构约束

| ID | 约束 | 说明 | 可执行核对命令 | 频率 |
|----|------|------|----------------|------|
| AC1 | 仅标准库 | 不引入第三方运行依赖 | `python3 scripts/verify.py commands` | 每次 G2/G3 |
| AC2 | 单一权威落点 | 表体只在测试策略，样本与契约只放指针 | `python3 scripts/verify.py human-brief` | 每次 G2 |

## 2. QAS fitness

| QAS | 可执行 fitness | 通过断言 | 证据指针 |
|-----|----------------|----------|----------|
| QAS-FD-1 | `python3 scripts/verify.py fault-derivation --change topology-fault-derivation --strict` | FAIL=0 | evidence/fault/fault-derivation-out.txt |
| QAS-FD-2 | `python3 scripts/verify.py selftest` | 三负样本均抓住 | evidence/fault/selftest-catch.txt |

## 3. Seam 影响面

| Seam | 是否触发 | 命令 | 输出摘要 | N/A 理由 |
|------|----------|------|----------|----------|
| S-1 | N/A | — | — | 理由：无 seam / 公共 API / 跨进程变更，未触发 CodeGraph 强制三条件 |

## 4. ADR 一致性

| 引用 ADR | 可解析 | Consequences | Revisit Triggers | 备注 |
|----------|--------|--------------|------------------|------|
| N/A | N/A | — | — | 理由：ADR-0001 位于 change 目录，且本 change 无难回退架构决策 |
