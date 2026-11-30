# ADR: 可信证据与历史兼容授权

- **Status**: Accepted (2026-11-30)
- **Change**: `trusted-evidence-and-reuse-precision`
- **Scope**: 局部实现决策（不改变流水线架构）

## Context

独立验收确认三条旁路：NEW 查询证据可整段伪造；change 可自声明 legacy 关闭强制能力；同名方法声明被判为复用。三者都让「已存在能力」在真实主流程中失效。

## Decision

1. **查询证据**：执行层 `record_search` 在项目内 `.flow/code-assets/` 写入带不可预测 `query_id` 的 HMAC 签名记录；校验按 id 回读并核对项目、工作区、指纹、策略、工具、时间、结果哈希与 change/task 绑定。分析 JSON 字段不构成信任。
2. **历史兼容**：仓库级 `openspec/legacy-registry.json` 按 change、工作区、能力子集、来源、理由、批准人与有效期登记并签名；`.openspec.yaml` 只能请求兼容，不能授权。
3. **引用判定**：Python 用 `ast`，其他语言用保守语法；先识别声明，再识别构造/调用/静态调用/继承/接口/注入/组合/委托；声明、弱引用或歧义一律拒绝或要求人工复核。

## Consequences

- 旧 NEW 分析无可信记录时会被拒；需重新执行真实搜索。
- 旧自声明 legacy 会失效；如需兼容，由维护者用 `legacy_ctl add` 精确登记。
- HMAC 只证明受控密钥签发与数据未篡改，不证明用户身份；同机同权限读取密钥的剩余风险如实登记，未消除。
- 证据存储只追加增长；超过阈值时再评估轮转。

## Revisit Triggers

- 出现跨机证据共享或密钥托管需求。
- 出现真实 legacy change 且现有登记格式不足。
- 接入正式语言解析器，可用解析器替换保守规则。
