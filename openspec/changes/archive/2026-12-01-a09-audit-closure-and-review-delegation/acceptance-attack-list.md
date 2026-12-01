# Acceptance Attack List: a09-audit-closure-and-review-delegation

**产出者**: testing-acceptance-adversary

| 攻击 ID | 描述 | 严重度 | 依据 | 关闭动作 |
|---------|------|--------|------|----------|
| ATK-1 | 用静态 claims 冒充身份 | high | A-1 | identity verifier 必须检查 OS 用户 |
| ATK-2 | 改旧归档 evidence 冒充对账 | high | A09-5 | overlay 哈希 + 旧文件不改 |
| ATK-3 | delegated 报告缺 decision | high | A09-4 | verify reports 拒绝 |
| ATK-4 | 归档哈希被改写 | high | A09-3 | verify archive FAIL |
