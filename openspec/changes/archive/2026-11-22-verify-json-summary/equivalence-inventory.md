# 等价类/组合清单：verify-json-summary

| 需求 | 等价类 | 代表输入 | 预期 | 备注 |
|------|--------|----------|------|------|
| VJ-R1-1 | 干净仓库 all --json | 无活动 change | 计数与人类输出一致，JSON 可解析 | 正样本 |
| VJ-R1-1 | 有活动 change all --json | verify-json-summary | 计数如实，JSON 可解析 | 正样本 |
| VJ-R1-2 | 指定 change | verify-json-summary | change_filter 正确 | 正样本 |
| VJ-R2-1 | 人类输出 | 不带 --json | 人类行 + 双结论 | 正样本 |
| VJ-R2-2 | 未知 change | does-not-exist | JSON 失败行 + exit 1 | 负样本 |
