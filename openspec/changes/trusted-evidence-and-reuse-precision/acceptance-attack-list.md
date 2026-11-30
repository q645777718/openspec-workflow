# Acceptance Attack List: trusted-evidence-and-reuse-precision

| 攻击 | 结论 | owner |
|------|------|-------|
| 手工构造两条全字段 `trust=tool`/`source=code_assets.record_search` 的查询记录 | 关闭：按 query_id 回读失败即拒绝 | testing-acceptance-adversary |
| 篡改存储中的结果或哈希后保留旧签名 | 关闭：签名与哈希复算均校验 | testing-acceptance-adversary |
| 借用其他项目/change/task 的真实记录 | 关闭：项目路径、指纹与 change/task 绑定校验 | testing-acceptance-adversary |
| 复制合法 legacy 登记到另一 change/工作区 | 关闭：change 名 + repo_root 绑定 + 签名 | testing-acceptance-adversary |
| 篡改登记签名/批准人/理由或使用过期条目 | 关闭：签名与有效期校验 | testing-acceptance-adversary |
| 删除 `.openspec.yaml` 或能力字段以关闭门禁 | 关闭：缺失/普通配置一律按强制能力 | testing-acceptance-adversary |
| 用同名方法声明冒充复用 | 关闭：声明识别优先，声明存在即拒绝 | testing-acceptance-adversary |
| 用注释/字符串/未使用导入/测试名冒充复用 | 关闭：去噪 + 强引用分类 | testing-acceptance-adversary |
| 用无法解析的语言/歧义语法逼出假阳性 | 关闭：保守拒绝并要求人工复核 | testing-acceptance-adversary |
| 同机同权限读取密钥并自行签名 | **残留风险**：无法密码学排除；密钥优先来自环境；如实登记移交 | engineering-software-architect |
