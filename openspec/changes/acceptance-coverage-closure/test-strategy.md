# Test Strategy: acceptance-coverage-closure

## 1. 范围

控制面：标准×证据闭包、正式入口、缺项返工。

## 2. 层次

| 层 | 内容 | 命令 |
|----|------|------|
| L1 单元 | S1–S7 行为 | `python3 -m unittest tests.test_acceptance_coverage_closure` |
| L2 入口 | accept-coverage / acceptance_ctl | `python3 scripts/acceptance_closure_accept.py` |
| L3 接线 | verify acceptance-closure / commands | `python3 scripts/verify.py acceptance-closure` |

## 3. 可证伪

- 缺第三项仍全过 → 失败
- 仅 library 满足 CLI → 失败
- 仅 rc≠0 满足边界拒绝 → 失败

## 4′. 故障推导信号

| 信号 | 是否触发 | 证据/理由 |
|------|----------|-----------|
| 假完成 | 是 | S1 动机 |
| 入口错配 | 是 | S2 |
| 负例误判 | 是 | S3 |
| 链路断裂 | 是 | S4 |
| 返工膨胀 | 是 | S5 |
| 范围混淆 | 是 | S6 |
| 入口旁路 | 是 | S7 |

## 4″. 反向验证

| 项 | 结论 |
|----|------|
| 缺证据不得全过 | 抓住 |
| 库测≠CLI | 抓住 |
| rc≠0≠边界冲突 | 抓住 |
