# 验收样本集 · topology-fault-derivation

> 本文件为唯一表体；`acceptance-samples/samples.md` 与 `adversary.md` 只放指针，不再定义第二套 ID。

## 等价类

| EQ | 描述 | 样本 |
|----|------|------|
| EQ-OK | 七信号齐 + 标准表头 | G-FD-R1-1 |
| EQ-MISS | 删已触发信号行 | B-FD-R1-1 |
| EQ-FLAKY | 断言含线程刚好醒来 | B-FD-R2-1 |
| EQ-NOT-CAUGHT | 反向结论未抓住 | B-FD-R3-1 |
| EQ-WIRE | 命令表漏行 | B-FD-R4-1 |
| EQ-REV | 运行时副本 revision 不一致 | B-FD-R4-3 |

## 双向样本（按 VM ID 成对）

| VM ID | 类型 | ID | 步骤 | 期望 |
|-------|------|----|------|------|
| FD-R1-1 | G- | G-FD-R1-1 | 完整 test-strategy 标准表头 + `python3 scripts/verify.py fault-derivation --change topology-fault-derivation --strict` | PASS |
| FD-R1-1 | B- | B-FD-R1-1 | 删已触发 S1 行；`--strict` | FAIL |
| FD-R2-1 | G- | G-FD-R2-1 | 可观察断言（截止后状态=expired 且通知数=1） | PASS |
| FD-R2-1 | B- | B-FD-R2-1 | 断言写「线程刚好醒来后方法返回成功」；`--strict` | FAIL |
| FD-R3-1 | G- | G-FD-R3-1 | 反向验证结论=抓住 | PASS |
| FD-R3-1 | B- | B-FD-R3-1 | 反向验证结论=未抓住；`--strict` | FAIL |
| FD-R4-1 | G- | G-FD-R4-1 | `python3 scripts/verify.py commands` | 42/42 PASS |
| FD-R4-1 | B- | B-FD-R4-1 | 自测删命令表一行 | commands FAIL |
| FD-R4-2 | G- | G-FD-R4-2 | 缺表且非 strict | PASS + 警告 |
| FD-R4-2 | B- | B-FD-R4-2 | 同一缺口 strict | FAIL |
| FD-R4-3 | G- | G-FD-R4-3 | `python3 scripts/verify.py revision` | PASS（副本 = 规则集） |
| FD-R4-3 | B- | B-FD-R4-3 | 自测篡改副本派生标记 | revision FAIL |

## 边界类

| 边界 | 覆盖 |
|------|------|
| 未触发须写理由 | S2、S3、S5–S7 |
| 零触发 + §4″ N/A | 本 change 未采用（S1、S4 触发） |
| 标准表头（带分隔行） | G-FD-R1-1 覆盖，防止表头被当数据行 |

## 可证伪证据

- `evidence/fault/selftest-catch.txt`：三条 fault-derivation 负样本 + commands / revision 负样本的抓住输出。
- `evidence/fault/fault-derivation-out.txt`：本 change 的 `--strict` 结果。

## 既有缺口登记

无。FD-R1-1…FD-R4-3 均为新增或本次修改的验证项，已在上表成对给样；`commands` / `revision` 的既有自测负样本继续有效。触发条件 = 下次修改这些验证项时重跑成对样本。

## AS 索引

| AS-id | 陈述 |
|-------|------|
| AS-FD-1 | 好样本 fault-derivation 形状通过；坏样本被抓住 |
| AS-FD-2 | 反向验证必须是「抓住」 |
| AS-FD-3 | 命令表与 revision 接线绿 |

## 指针

表体权威 = `test-strategy.md` 的七信号与反向验证节；本文件只承载样本 ID 与期望。
