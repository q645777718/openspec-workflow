# Test Strategy: test-effectiveness-and-readability

**Change**: `test-effectiveness-and-readability`
**Owner**: testing-integration

## 1. 风险分层

| 风险项 | 层级 | 依据 |
|--------|------|------|
| 假绿（占位证据） | 高 | 历史 B 教训类比 |
| 接线遗漏 | 中 | 判据不可达 |

## 2. 每层对应的 L1/L2/L3

| 风险层级 | 主测层级 | 说明 |
|----------|----------|------|
| 高 | L1 | selftest 夹具 |
| 中 | L1 | commands / 接线 rg |

## 3. 功能测试范围

量具 selftest；本仓以 verify 自证为主。

## 4. 非功能

| 类别 | 是否适用 | 范围与方法 |
|------|----------|------------|
| 性能 | 否 | N/A |
| 安全 | 否 | N/A: 无新攻击面 |
| a11y | 否 | N/A |
| 契约 | 是 | verify 子命令契约 |
| 故障注入 | 否 | N/A |

## 5. 覆盖率 / 变异 / 属性 / CI / flaky

### 5.1 覆盖率门槛
无硬门槛：本 change 为规则集量具；以 selftest 行覆盖正负样本代替行覆盖率。频率：每次收口。

### 5.2 变异测试
N/A: 无业务运行时变异工具；负样本由 selftest 手写突变代替。

### 5.3 属性测试
N/A: 无属性测试框架；表解析边界由固定夹具覆盖。

### 5.4 CI
本地/PR：`python3 scripts/verify.py selftest` 与 `all --change test-effectiveness-and-readability`；产物写入 evidence/。

### 5.5 flaky 策略
禁止静默重试掩盖失败；selftest 必须确定性。

## 6. flaky 策略（摘要指针）

见 §5.5。

## 7. 测试数据策略

tempfile 夹具；不依赖网络。
