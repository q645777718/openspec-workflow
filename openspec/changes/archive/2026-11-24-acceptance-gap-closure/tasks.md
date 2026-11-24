# Tasks: acceptance-gap-closure

## 0. 扫读摘要

| 字段 | 内容 |
|------|------|
| 本轮要交付 | 三项验收缺口的可复跑证据与三态报告 |
| 票数 / 主路径 | 10 票 + W0；主路径 W0 → T01 → T02 → T03 → T10 |
| 明确不做 | HTTP/BFF/副本/断连的真实验证（标 planned/N/A） |

## 任务清单

- [x] W0 Walking Skeleton（L3）
- [x] T01 Java 契约与持久化（幂等 + 版本守卫）
- [x] T02 Java 消费者与仓储读回
- [x] T03 分布式故障用例
- [x] T04 Java 定向变异
- [x] T05 CodeGraph 取证与影响面对账
- [x] T06 意图盲测资产与 runner
- [x] T07 已知漏问反例与复测
- [x] T08 声明对账、活文档修正与归档勘误
- [x] T09 100k 基准与性能用例
- [ ] T10 校验器增强、自证与最终运行

## Blocking edges

```text
W0 → T01 → T02 → T03 → T04
              → T05
W0 → T06 → T07
W0 → T08
W0 → T09
T01, T03, T04, T05, T06, T07, T08, T09 → T10
```
