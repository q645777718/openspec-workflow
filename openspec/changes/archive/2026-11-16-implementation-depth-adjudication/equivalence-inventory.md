# 等价类/组合清单: implementation-depth-adjudication

| 行 ID | 维度 | 分区 | 备注 |
|-------|------|------|------|
| E1 | 表存在性 | 有表 / 整表 N/A 合法 / 缺表且非 N/A | G2 |
| E2 | 种子层 | 六种子齐 / 删行 / 种子 N/A+理由 | G2 |
| E3 | 深度取值 | deep / shallow / N/A / 非法值 | G2 |
| E4 | deep 映射 | 有 VM·DoD / 无映射 | G2 |
| E5 | shallow upgrade | 有 upgrade: / 缺 | G2 |
| E6 | deep 证据 | 非空路径或命令 / 纯占位词 | G3 形状 |
| E7 | 整表 N/A | 三件套齐 / 缺理由或触发 | G2 |
| E8 | 与 DEEPENING | 正交声明存在 | advisory/文档 |

### 活库勾选

| 活库条 | 处置 |
|--------|------|
| N/A | 理由：规则集示范活库无「构成深度漏层」历史条；本 change 首建类主题，触发=下次同类漏测写入活库 |
