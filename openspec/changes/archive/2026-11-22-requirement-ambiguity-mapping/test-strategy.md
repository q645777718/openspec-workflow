# Test Strategy: requirement-ambiguity-mapping

**Change**: `requirement-ambiguity-mapping`

## 1. 范围

量具：ambiguity-scan / clarify 扩展；接线；本 change 自证。

## 2. 层次

| 层 | 内容 |
|----|------|
| L1 | selftest 变异（删 §2′、来源=猜测、缺召回计数） |
| L2 | 对本 change 跑 ambiguity-scan/clarify/commands |
| L3 | verify.py all / --strict |

## 3. 样本

见 acceptance-samples（G-/B-）。

## 4. 边界类

缺节、越域来源、Agent 推断未处置、召回缺项、P0 缺例子。

## 5. 覆盖率 / 变异 / 属性 / CI / flaky

| 项 | 策略 |
|----|------|
| 覆盖率频率 | 每次 selftest；无行覆盖率工具 ⇒ N/A: 量具仓 |
| 变异测试 | selftest 三坏样本即变异 | 
| 属性测试 | N/A: 表形状非生成属性 |
| CI 取证 | 命令 + 输出进 evidence/ |
| flaky | 纯文件解析，无时间源 |

本地/PR：`python3 scripts/verify.py selftest` 与 `all --change requirement-ambiguity-mapping`；产物写入 evidence/。
