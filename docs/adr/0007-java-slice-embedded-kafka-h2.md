# ADR-0001: Java 集成证据采用嵌入式 Kafka + 文件型 H2

## Status

已接受
**日期**: 2026-11-24
**关联**: `acceptance-gap-closure` / `selection-matrix.md` / `design.md` §3

## 背景

仓库零 Java 代码，验收要求真实 Java 集成证据。环境：Java 21、Maven 3.9.9、Docker CLI 存在但 daemon 未运行；`~/.m2` 已缓存 Spring Boot 3.3.5、spring-kafka 3.2.4、spring-kafka-test 3.2.4、kafka_2.13 3.7.1、H2 2.2.224、JUnit 5.10.5。

## 决策

在 `examples/java-order-service/` 新建 Spring Boot 3.3.5 切片，使用 `spring-kafka-test` 的嵌入式 broker（真实 Kafka 协议、无容器）与文件型 H2（跨 context 重启持久化）。

## 候选与理由

- A（采纳）：嵌入式 broker + 文件 H2。离线可跑、真实 Kafka 语义、无 Docker。
- B（否决）：Testcontainers。依赖不可用的 Docker daemon，复跑不稳定。
- C（否决）：Python 模拟。无真实 Kafka 语义，正是要消除的伪证据。
- D（备选）：本地 KRaft 独立进程。若 A2 被证伪则启用。

## Consequences

- 接受 JDK 21 需要 surefire `--add-opens` 配置。
- broker 版本与 `spring-kafka-test` 绑定，升级需同步。
- 切片为本仓新建，不代表生产仓库；报告须显式声明。
- 不引入 Docker 依赖，CI 可在无容器环境复跑。

## Revisit Triggers

- 环境提供可用容器运行时，或需要与生产 Kafka 版本同构时，重新评估候选 B。
- 嵌入式 broker 出现无法用配置解决的 flaky 时，切换到候选 D。

## 后果

见 Consequences；违反将导致 REQ-3/REQ-4 证据不可复跑。

## 复评触发

见 Revisit Triggers。
