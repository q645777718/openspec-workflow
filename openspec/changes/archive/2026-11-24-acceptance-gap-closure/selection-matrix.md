# Selection Matrix: acceptance-gap-closure

**Change**: `acceptance-gap-closure`
**Owner**: `engineering-software-architect`
**决策对象**: Java 集成证据的运行时依赖（嵌入式 broker vs 容器化 broker vs Python 扩充）

## 0. 选型顺序（四步闸）

| 步 | 动作 | 退出条件 | 本次证据（命令 / 路径 / 链接） | 缺口与去向 |
|----|------|----------|--------------------------------|------------|
| ① | 明确决定因素：每条约束能回答「什么情况下该方案一定不合格」 | 硬约束可判定不合格 | 硬约束：离线可跑（`curl -sS --max-time 15 -o /dev/null -w '%{http_code}' https://repo.maven.apache.org/maven2/` → `200`）；无 Docker daemon（`docker info` → `failed to connect ... docker.sock`）；证据必须可复跑 | 无 |
| ② | 查本地实现：依赖版本 / ADR / 同类模块 / 部署配置 / 实际调用 / 既有测试；至少「沿用现状」与「最小扩展」两候选 | 本地基线判定完成 | `ls ~/.m2/repository/org/springframework/boot/spring-boot` → 3.3.5；`.../spring-kafka-test` → 3.2.4；`.../org/apache/kafka/kafka_2.13` → 3.7.1；`.../com/h2database/h2` → 2.2.224；仓库 `git ls-files '*.java'` → 0 | 无（本地即可判定） |
| ③ | 有缺口再外查：仅当 ② 不满足硬约束、本仓无可比实现、或结论取决于外部版本行为 | 未触发：写理由；触发：每项含「改变哪个选择」 | 未触发: 本地依赖与版本兼容性可判定（Spring Boot 3.3.5 管理 spring-kafka 3.2.x 与 H2 2.2.224） | 无 |
| ④ | 最小实验定案：只验证最可能推翻推荐的假设；记录结果、接受的代价、改选条件 | 假设已验证或 Kill 非空 | `mvn -B -Dtest=WalkingSkeletonTest test`（W0；见 `evidence/java/`）；结果：嵌入式 broker + 文件 H2 端到端通过 | 若 A2 被证伪 ⇒ 候选 D（本地 KRaft 进程） |

## 1. 评价标准

| 标准 | 来源（QAS/约束） | 权重 | 硬/软 | 说明 |
|------|------------------|------|-------|------|
| 离线可复跑 | 硬约束 | 5 | 硬 | 无 Docker、无外网即可跑 |
| 真实 Kafka 语义 | REQ-4 | 5 | 硬 | 至少一次投递/分区/重投 |
| 依赖体积与启动时间 | 开发效率 | 3 | 软 | 单测总时长 |
| 可维护性 | 长期 | 3 | 软 | 脚本与配置复杂度 |

## 2. 候选

| 候选 | 做法 | 优点 | 失败模式 | 运维成本 | 迁移成本 | 可逆性 |
|------|------|------|----------|----------|----------|--------|
| A | Spring Boot + `spring-kafka-test` 嵌入式 broker + 文件 H2 | 离线、无容器、真实 Kafka 协议 | JDK 21 需 add-opens；broker 版本绑定 | 低 | 低 | 可逆 |
| B | Testcontainers Kafka + Postgres | 贴近生产 | 需 Docker daemon（当前不可用） | 中 | 中 | 可逆 |
| C | 沿用现状：扩充 Python 样例 | 最轻 | 无真实 Kafka 语义 | 低 | 高 | 不可逆（证据失效） |
| D | 本地 KRaft 独立进程 + H2 | 真实 broker 且不依赖 Docker | 启停与端口管理 | 中 | 中 | 可逆 |

## 3. 加权评分

| 标准 | 权重 | A | B | C | D |
|------|------|---|---|---|---|
| 离线可复跑 | 5 | 5 | 1 | 5 | 4 |
| 真实 Kafka 语义 | 5 | 5 | 5 | 1 | 5 |
| 依赖体积与启动时间 | 3 | 4 | 2 | 5 | 3 |
| 可维护性 | 3 | 4 | 3 | 4 | 3 |
| **加权分** | — | **74** | 45 | 57 | 63 |

## 4. 敏感性

A 与 D 的胜负取决于「离线可复跑」权重；即使该权重降到 3，A 仍胜（A=64 > D=55）。不敏感。

## 5. Kill criteria

- 方案 B：Docker daemon 不可用 ⇒ 淘汰。
- 方案 C：不满足「真实 Kafka 语义」硬约束 ⇒ 淘汰。

## 6. Spike（目标/方法/结果/结论）

- **目标**: 验证嵌入式 broker + 文件 H2 在本机 JDK 21 可端到端跑通。
- **方法**: W0 集成测试（生产者 → broker → listener → service → H2 → 断言）。
- **结果**: 见 `evidence/java/w0.txt`（`Tests run: 1, Failures: 0`）。
- **结论**: 推进方案 A。

## 7. ADR（链接/决策/Consequences/Revisit Triggers）

- **链接**: `docs/adr/0007-java-slice-embedded-kafka-h2.md`
- **决策**: 选 A：Spring Boot 3.3.5 + 嵌入式 Kafka（spring-kafka-test 3.2.4）+ 文件型 H2。
- **Consequences**: 接受 JDK 21 add-opens 配置与 broker 版本绑定；不用 Docker。
- **Revisit Triggers**: 提供可用容器运行时，或需要生产同构 Kafka 版本。
