# Test Strategy: a09-audit-closure-and-review-delegation

**Change**: `a09-audit-closure-and-review-delegation`
**Owner**: `testing-integration`
**范围权威**: `acceptance-samples.md` / `equivalence-inventory.md` / `execution-contract.md`

## 1. 风险分层（高/中/低）与依据

| 风险项 | 层级 | 依据 |
|--------|------|------|
| decision store 迁移破坏哈希链/签名 | 高 | 审计证据完整性；错误迁移会让旧决策不可验证 |
| 无记忆子代理授权被冒充为全新会话 | 高 | 独立性声明若缺失会直接伪造 A09 |
| 归档校验入口误判 PASS | 中 | 只读复算；错误会误导验收 |
| 新增决策类型影响现有策略 | 中 | 矩阵/策略是共享入口 |

## 2. 每层对应的 L1/L2/L3

| 风险层级 | 主测层级 | 说明 |
|----------|----------|------|
| 高 | L3 | 真实 decision store 迁移 + `decision_ctl verify` + 归档 change 校验 |
| 中 | L2 | CLI/报告形状与决策矩阵集成 |
| 低 | L1 | 纯函数/字段校验 |

## 3. 功能测试范围

覆盖：`decision_ctl resign`、`decision_ctl verify` challenge 校验、`verify.py archive`、`verify.py reports` delegated 字段、独立审核决策类型。

## 4. 非功能测试范围：性能/安全/a11y/契约/故障注入

| 类别 | 是否适用 | 范围与方法 |
|------|----------|------------|
| 性能 | 否 | N/A：本地文件与 CLI，无性能预算 |
| 安全 | 是 | decision HMAC 签名、challenge 回显、未签名/篡改拒绝；`tests.test_unified_decision` |
| a11y | 否 | N/A：无 UI |
| 契约 | 是 | 决策矩阵/报告字段/verify 子命令命令表一致 |
| 故障注入 | 是 | 未签名 store、错误 challenge、归档哈希不符的负向测试 |

## 4′. 结构性风险 → 用例 → 断言（故障推导）

| 信号 | 用例 | 断言 |
|------|------|------|
| 多实例共享状态 | 迁移时事件链重算 | 迁移前后事件计数/头可复算 |
| 外部副作用/不可逆 | decision store 重签 | 迁移前哈希不符必须拒绝，不得静默覆盖 |
| 安全边界 | 未签名/错 challenge | 带 key 的 verify 必须 NE/FAIL |

## 5. 测试执行与证据

- 全量：`python3 -m unittest discover -s tests`
- 定向：`python3 -m unittest tests.test_unified_decision tests.test_flow_integration`
- 归档：`python3 scripts/verify.py archive --change 2026-12-01-trusted-evidence-and-reuse-precision`
