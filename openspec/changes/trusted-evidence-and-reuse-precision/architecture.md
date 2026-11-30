# Architecture: trusted-evidence-and-reuse-precision

**Change**: `trusted-evidence-and-reuse-precision`
**Owner**: `engineering-software-architect`
**范围权威**: `proposal.md` / `design.md` / `docs/adr/`

## 1. Context / Container（C4）

```text
[复用分析执行层] → [签名查询证据存储]
        ↓
[候选应用 / codebase-aware / reuse-first] → [可信校验] → 通过/拒绝
[change 配置] → [能力策略] ← [仓库级签名 legacy 登记] → [阶段门禁/决策门禁]
[候选文本] → [引用证据解析] → [复用校验]
```

## 2. 关键路径时序

```text
设计：需求 → 两种独立搜索 → 写签名记录 → 分析 JSON 引用 query_id
实现：候选文本 → 引用证据 → 复用校验；候选应用 → 回读记录 → 允许/拒绝
门禁：Phase 1/2/3/4/5 → 能力策略（含登记）→ 强制能力启用/登记范围例外
校验：verify reuse-first → 回读记录 → PASS/FAIL
```

失败路径：存储不可用/记录被删 ⇒ NEW 拒绝；登记不可验证 ⇒ 强制能力全启用；语法歧义 ⇒ 拒绝/人工复核。

## 3. 数据所有权与一致性边界

| 数据 | 写权威 | 一致性 |
|------|--------|--------|
| 签名查询记录 | 复用分析执行层（`record_search`） | 追加 + 文件锁；按 query_id 回读 |
| legacy 登记 | 仓库维护者（`legacy_ctl add`） | 原子写 + HMAC 签名 |
| 能力解析结果 | `capabilities.resolve` | 只读派生，不持久化 |
| 引用证据 | `_reference_evidence` | 纯函数 |

## 4. 失败模式与降级

| 失败 | 降级 |
|------|------|
| 证据存储缺失/损坏 | NEW 拒绝（fail closed） |
| 证据密钥不可用 | 签名无法验证 ⇒ 拒绝 |
| legacy 登记缺失/损坏/密钥不可用 | 强制能力全部启用 |
| 不支持语言/歧义语法 | 保守拒绝或要求人工复核 |

## 5. 安全与可观测

- HMAC-SHA256 只证明受控密钥签发与数据未被篡改，不证明用户身份。
- 查询记录绑定项目、工作区、指纹、change/task、结果哈希；拒绝原因逐项可读。
- 剩余风险：同机同权限可读取本地密钥/登记；环境变量优先，未消除，移交归档。

## 6. 演进触发

出现跨机证据共享、密钥托管或正式语言解析器需求时重新评估。
