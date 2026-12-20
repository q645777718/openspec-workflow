# Test Strategy: clarify-dispatch-parity

## 1. 范围

专项单测覆盖集合/单票/PASS；`clarify_parity_accept.py` 覆盖公共入口与正式成功链。

## 2. 层级

| 层 | 内容 |
|----|------|
| L1 | `tests/test_clarify_dispatch_parity.py`（20） |
| L2 | `scripts/clarify_parity_accept.py` 子进程正式入口 |
| L3 | 真实宿主弹窗 / 账单 — 未测 |

## 3. 维度

normal / exception / boundary；extreme N/A；distributed N/A: 无分布式场景。

## 4′. 故障推导表

> fault-derivation N/A: 本 change 无拓扑性跨服务故障面；失败模式由门禁 rc 与标记覆写直接可观察，七信号表不适用。触发条件：引入跨进程/异步拓扑时强制填表。

## 非功能测试范围

| 类别 | 适用 | 状态 | 方法 / 证据 |
|---|---|---|---|
| 回归（存量用例） | 是 | 已执行 | `python3 -m pytest -q tests/` → 见 `evidence/test-results.md`（若本 change 未产出该文件，以 CI 全量结果为准） |
| 性能 | 否 | N/A | 本变更为门禁/派发逻辑，无热路径；无性能 QAS 需要验证 |
| 并发 | 否 | N/A | 无并发写入路径；锁语义由既有单元测试覆盖 |
| 安全/权限 | 否 | N/A | 不涉及鉴权与外部输入边界 |
| 可观测性 | 否 | N/A | 无新增指标/日志契约 |
