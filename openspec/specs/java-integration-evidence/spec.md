---
capability: java-integration-evidence
change: acceptance-gap-closure
status: synced
---

# Capability: java-integration-evidence（Java 集成证据）

## Purpose

用真实 Java 代码与真实构建命令证明「CodeGraph 结构证据 → 编码决策 → 实现 → 测试」的闭环，并用确定性故障用例覆盖异步事件/共享状态/多实例场景；不得以其他语言的参考实现冒充。

## Requirements

### R1 真实 Java 切片与构建

证据 SHALL 来自真实 Java 源码与项目构建命令（Maven/Gradle），MUST 记录构建与测试命令及实际输出；MUST NOT 以 Python 或文档形状替代 Java 集成证据。

#### Scenario: 以 Python 冒充

- **WHEN** 声称 Java 集成通过但证据命令是 Python unittest
- **THEN** 不满足 R1

### R2 CodeGraph 结构取证

SHALL 通过 CodeGraph 定位入口、调用链、状态/数据写入点与邻近测试，并保存实际命令输出；MUST 对账 impact 集合与实现 diff 集合：impact 中的文件必须是本次实际改动的文件；本次实际改动的既有文件必须出现在 impact 中；新增文件须分类列出。

#### Scenario: 既有文件被改但 impact 未列出

- **WHEN** 实现改动了某个既有文件，而 impact 集合未包含它
- **THEN** 对账判 FAIL 并列出该文件

#### Scenario: impact 含未改动文件

- **WHEN** impact 集合包含本次未改动的文件
- **THEN** 对账判 FAIL 并指出多余项

### R3 分布式故障确定性

对存在异步事件/共享状态/多实例的切片 SHALL 提供至少一个乱序或重复投递案例，以及一个重启/部分失败/恢复案例；断言 MUST 针对最终业务状态与副作用次数，MUST NOT 只断言 handler 返回值；MUST NOT 以 sleep 猜时序。

#### Scenario: 只断言返回值

- **WHEN** 用例只断言消费方法返回成功
- **THEN** 不满足 R3

### R4 变异验证

SHALL 对关键守卫（幂等单元级、幂等集成级、版本单调、事务）做四条定向变异，MUST 证明对应测试变红，并在恢复后复绿。

#### Scenario: 变异未被抓住

- **WHEN** 移除版本守卫后乱序用例仍绿
- **THEN** 不满足 R4

### R5 分布式特征判定

SHALL 记录所选切片是否具有分布式特征的判定依据；若无，MUST 记录 N/A 理由并另选有特征的切片；MUST NOT 为填模板虚构分布式要求。

#### Scenario: 无特征仍套模板

- **WHEN** 切片为纯同步计算却声称分布式故障已验证
- **THEN** 不满足 R5

## Acceptance Criteria

- **AC1**：`mvn -B test` 真实执行，输出 `Tests run` 与 `Failures: 0`。
- **AC2**：CodeGraph 原始输出与 impact↔diff 对账入证据。
- **AC3**：重复、乱序、重启/回滚、多实例用例均可稳定复现。
- **AC4**：四条变异均被抓。
- **AC5**：分布式特征判定表存在。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|-----------|--------|----------|----------|-----------------|------|
| JIE-R1-1 | 真实 Java 构建与测试 | 命令执行 | Maven 输出绿 | Phase 3 / 测试一体化 | fatal |
| JIE-R2-1 | CodeGraph 取证与影响面对账 | 命令执行 | 原始输出存在；对账列出差异 | Phase 3 / 测试一体化 | fatal |
| JIE-R3-1 | 分布式故障确定性 | 命令执行 | 最终状态与副作用计数断言；无 sleep | Phase 3 / 测试一体化 | fatal |
| JIE-R4-1 | 定向变异 | 命令执行 | 变异后红、恢复后绿 | Phase 3 / 测试一体化 | fatal |
| JIE-R5-1 | 分布式特征判定 | 审阅 + 命令 | 判定表或 N/A 理由存在 | Phase 3 / 测试一体化 | fatal |

## Definition of Done

- [ ] R1–R5 均有实现落点；Validation Matrix 每条 Requirement ≥1 行
- [ ] Java 构建/测试/故障/变异证据入仓
- [ ] CodeGraph 版本与原始输出可复核
- [ ] 明确声明切片为本仓新建、非生产仓库
- [ ] 未以 Python 冒充 Java 证据
- [ ] 未扩大 Non-Goals

## R↔V

| Requirement | Validation |
|-------------|------------|
| R1 真实 Java 切片与构建 | JIE-R1-1 |
| R2 CodeGraph 结构取证 | JIE-R2-1 |
| R3 分布式故障确定性 | JIE-R3-1 |
| R4 变异验证 | JIE-R4-1 |
| R5 分布式特征判定 | JIE-R5-1 |
