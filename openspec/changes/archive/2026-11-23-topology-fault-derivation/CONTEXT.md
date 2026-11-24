# CONTEXT offer · topology-fault-derivation

## 领域术语（本 change 引入或钉死）

| 术语 | 定义 | 落点 |
|------|------|------|
| 拓扑故障推导 | 按并发/跨进程等拓扑信号，把故障面写成可测条目的过程 | docs/glossary.md；templates/test-strategy.md §4′ |
| 故障信号（S1–S7） | 七类触发条件枚举：时间边界、跨节点乱序、重复投递与并发、部分成功后崩溃/重放、极端负载与恢复、依赖变慢或断连、多实例共享状态 | 同上 |
| 反向校验 | 对已声明信号，用「故意破坏」证明检测网能抓住 | templates/test-strategy.md §4″ |

## 非本 change

机制术语仍只查 `docs/glossary.md`；不把 workpad/reconcile 等写入本文件。
