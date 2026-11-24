# PRD 输入 · topology-fault-derivation

## 源材料（编号化）

| ID | 条目 | 处置 |
|----|------|------|
| C-01 | test-strategy §4′ 七信号表 | 本 change 交付 |
| C-02 | §4″ 反向验证（结论=抓住） | 本 change 交付 |
| C-03 | verify `fault-derivation` advisory | 本 change 交付 |
| C-04 | AGENTS advisory 扩列 + Phase 3 fatal #6 | 本 change 交付 |
| C-05 | WORKFLOW 命令表 + Phase 3 检查项 | 本 change 交付 |
| C-06 | glossary 三术语 | 本 change 交付 |
| C-07 | selftest 三负样本 | 本 change 交付 |
| C-08 | Temporal | 显式范围外（第 1 次） |

## 跨能力业务交互

| WHEN | THEN | Policy |
|------|------|--------|
| Phase 1 写出含并发/跨进程路径的 test-strategy | Phase 2/3 可跑 fault-derivation | ADVISORY；G3 形状 #6 |
| selftest 注入缺行/flaky 断言/未抓住 | strict 下 FAIL | Maker≠Checker |
