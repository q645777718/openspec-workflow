# Acceptance Attack List: acceptance-coverage-closure

| ID | 攻击 | 期望防御 | 结论 | owner | 严重度 |
|----|------|----------|------|-------|--------|
| ATK-1 | 删证据行缩小分母 | 分母以标准台账为准 | closed：S1 | testing-acceptance-adversary | high |
| ATK-2 | 库测冒充 CLI | entry_mismatch | closed：S2 | testing-acceptance-adversary | high |
| ATK-3 | 仅 rc≠0 冒充边界拒绝 | not_evaluated | closed：S3 | testing-acceptance-adversary | high |
| ATK-4 | 碎片成功拼接连续路径 | fragmented 拒绝 | closed：S4 | testing-acceptance-adversary | high |
| ATK-5 | 重复检查刷多张补验票 | 幂等 ticket id | closed：S5 | testing-acceptance-adversary | medium |
| ATK-6 | 按题目硬编码订单重试 | 库存同步样例同行为 | closed：S6 | testing-acceptance-adversary | medium |

活库勾选：上述攻击均已在 S1–S6 对抗样本中关闭。
