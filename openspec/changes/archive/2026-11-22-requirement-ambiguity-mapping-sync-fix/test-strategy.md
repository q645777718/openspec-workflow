# Test Strategy: requirement-ambiguity-mapping-sync-fix

## 1. 范围

收口：INDEX/status/VM/DoD/selftest/QC/证据。

## 2. 层次

| 层 | 内容 |
|----|------|
| L1 | selftest 三新坏样本 |
| L2 | all --change |
| L3 | all --strict |

## 3. 样本

见 acceptance-samples。

## 4. 边界类

N/A: 文档收口；样本以量具变异为主。

## 5. 覆盖率 / 变异 / 属性 / CI / flaky

| 项 | 策略 |
|----|------|
| 覆盖率频率 | N/A: 量具仓 |
| 变异测试 | selftest 三新样本 |
| 属性测试 | N/A |
| CI 取证 | 命令+输出进 evidence |
| flaky | 无时间源 |
