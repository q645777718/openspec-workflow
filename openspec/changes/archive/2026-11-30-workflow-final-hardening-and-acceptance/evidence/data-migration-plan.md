# 数据迁移计划

| 数据 | 变更 | 兼容 | 回滚 |
|------|------|------|------|
| cost-ledger.json | 新增 committed_keys/priced/cost_source/zero_calls | 读取时缺失字段自动补齐；旧 entries 按 key 重建 keyset | 删除新增字段即可回旧读法 |
| run.json | 新文件 | 旧 run 无该文件 ⇒ verify 判 NOT_STARTED（不回填） | 删除文件 |
| evidence.json | 无结构变更 | 兼容 | — |
