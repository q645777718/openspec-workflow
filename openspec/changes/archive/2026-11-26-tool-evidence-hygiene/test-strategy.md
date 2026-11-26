# Test Strategy: tool-evidence-hygiene

**Change**: `tool-evidence-hygiene`
**Owner**: `testing-integration`
**范围权威**: `acceptance-samples.md` / `equivalence-inventory.md`

> fault-derivation N/A: 纯规则文档，无多实例共享状态 / 跨进程 / 消息消费确认 / DB 写入+外部副作用 / 定时器与重试等结构信号。

> 测试策略。层级用语与流水线 L1/L2/L3 一致；证据须可复跑。

## 1. 风险分层（高/中/低）与依据

| 风险项 | 层级 | 依据 |
|--------|------|------|
| 锚点缺失导致规则未注入 | 中 | 规则构建器按标题解析，标题漂移会静默漏注入 |
| 副本未同步导致运行时不生效 | 中 | 派生副本位于用户作用域，需显式同步 |
| 规则文本体量影响阶段包预算 | 低 | `measure` 记录各 phase reduction_pct |

## 2. 每层对应的 L1/L2/L3

| 风险层级 | 主测层级 | 说明 |
|----------|----------|------|
| 中 | L1 | 规则装配层校验（规则包校验器） |
| 低 | L1 | 体量度量与副本字节比较 |

## 3. 功能测试范围

覆盖 REQ-1 的 AS-TEH-1..6：三落点、职责切分、core 挂载、副本同步、门禁不变、Aborted 纪律。不测运行时代码（本 change 无）。

## 4. 非功能测试范围：性能/安全/a11y/契约/故障注入

| 类别 | 是否适用 | 状态 | 范围与方法 |
|------|----------|------|------------|
| 性能 | 否 | N/A | 无运行时性能路径；规则文本体量由 measure 记录 |
| 安全 | 否 | N/A | 无数据/权限面；不涉及密钥或输入解析 |
| a11y | 否 | N/A | 无用户界面，无障碍标准不适用 |
| 契约 | 是 | 已执行 | `python3 scripts/rules_pack.py verify` 校验三锚点契约 |
| 故障注入 | 是 | 已执行 | `python3 scripts/rules_pack.py verify`（删除锚点变红样本见 acceptance-samples） |

## 5. 覆盖率 / 变异 / 属性 / CI / flaky

### 5.1 覆盖率门槛
无硬门槛 + 理由：本 change 为文档/配置，无业务代码覆盖率语义。

### 5.2 变异测试
N/A：无业务代码；可证伪样本以「删除锚点 / 篡改标记」承担。

### 5.3 属性测试
N/A：无业务代码。

### 5.4 CI
`python3 scripts/verify.py all --change tool-evidence-hygiene` + `python3 scripts/rules_pack.py verify`；输出入 workpad。

### 5.5 flaky 策略
不适用：校验器为确定性脚本，无重试。

## 6. flaky 策略（摘要指针）

见 §5.5。

## 7. 测试数据策略

使用仓库内规则文档与配置作为唯一输入；无脱敏数据，无生命周期管理。
