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
