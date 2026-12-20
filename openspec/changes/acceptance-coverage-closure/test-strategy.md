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

## 非功能测试范围

| 类别 | 适用 | 状态 | 方法 / 证据 |
|---|---|---|---|
| 回归（存量用例） | 是 | 已执行 | `python3 -m pytest -q tests/` → 见 `evidence/test-results.md`（若本 change 未产出该文件，以 CI 全量结果为准） |
| 性能 | 否 | N/A | 本变更为门禁/派发逻辑，无热路径；无性能 QAS 需要验证 |
| 并发 | 否 | N/A | 无并发写入路径；锁语义由既有单元测试覆盖 |
| 安全/权限 | 否 | N/A | 不涉及鉴权与外部输入边界 |
| 可观测性 | 否 | N/A | 无新增指标/日志契约 |
