# 安全分析（trusted-evidence-and-reuse-precision）

## 1. 威胁模型

| 威胁 | 攻击面 | 本次处置 | 剩余风险 |
|------|--------|----------|----------|
| 伪造查询证据 | 分析 JSON 由 Agent/用户可写 | 只信执行层签名记录；按 query_id 回读；字段/哈希/指纹/绑定全核对 | 同机同权限可读取密钥并自行签名（未消除） |
| 篡改真实记录 | 证据存储文件可写 | HMAC 校验 + 结果哈希复算 | 同上 |
| 跨项目/change/task 借用 | 复制记录到另一分析 | 目标路径、指纹、change/task 绑定 | 复制整个项目（含密钥/存储）等同克隆，按同一身份处理 |
| 自声明 legacy 关闭门禁 | `.openspec.yaml` 由 change 作者可写 | 只认仓库级签名登记；按 change/工作区/能力子集授权 | 同机可复制登记与密钥（未消除） |
| 复制登记到另一工作区 | 复制 registry + key | 条目绑定 `repo_root`；绑定不符即拒绝 | 复制整个仓库目录等同克隆 |
| 声明冒充复用 | 候选文本 | 声明识别优先；弱引用/歧义拒绝 | 极端语法可能误拒（fail closed，可人工复核） |

## 2. 信任边界（如实声明）

- HMAC-SHA256 只证明「持有控制器密钥的一方签发了该记录/登记」以及「内容未被修改」。
- 它**不**证明用户身份，也**不**能排除同机同权限者读取本地密钥后自行签名。
- 密钥优先来自 `OPENSPEC_CODE_ASSETS_HMAC_KEY` / `OPENSPEC_LEGACY_HMAC_KEY`（或 `_FILE`）；未提供时使用项目 `.flow/` 下 0600 本地密钥，属可运营但不是密码学隔离。
- 该剩余风险作为遗留风险移交归档，不在本 change 内宣称消除。

## 3. 拒绝行为核对

| 场景 | 期望 | 测试 |
|------|------|------|
| 全字段伪造 | 拒绝 | TrustedSearchEvidenceTests.test_full_forged_trust_tool_is_rejected |
| 存储缺失/损坏 | 拒绝 | ...test_missing_store_is_rejected / ...test_corrupt_store_is_rejected |
| 签名被篡改 | 拒绝 | ...test_tampered_store_signature_is_rejected |
| 旧指纹 | 拒绝 | ...test_stale_fingerprint_is_rejected |
| 自声明 legacy | 强制能力全启用 | LegacyRegistryTests.test_self_declared_adr_source_rejected |
| 伪造/过期登记 | 强制能力全启用 | ...test_forged_signature_rejected / ...test_expired_registry_entry_rejected |

## 4. 结论

在可复跑证据范围内，三项缺陷的攻击面均已关闭；同机同权限密钥读取为已登记剩余风险。
