# 等价类/组合清单：intent-adaptive-intake

| ID | 需求 | 等价类 | 代表输入 | 预期 | 样本 |
|----|------|--------|----------|------|------|
| INV-1 | IA-R1-1 | 合规画像+REQ | 本 change clarify | intake PASS | G-IA-R1-1 |
| INV-2 | IA-R1-1 | 缺必答处置 | 类型/面要求维 Missing 无「问题/假设/N/A」 | soft: ADVISORY+PASS；strict: FAIL | B-IA-R1-1 |
| INV-3 | IA-R1-1 | 非法枚举 | 需求类型不在集合 | soft ADVISORY / strict FAIL | B-IA-R1-1 |
| INV-4 | IA-R2-1 | G2 全列 | requirement-trace 设计/任务/AS 齐 | PASS | G-IA-R2-1 |
| INV-5 | IA-R2-1 | G3 全列 | evidence 副本测试/证据齐 | PASS | G-IA-R2-1 |
| INV-6 | IA-R2-1 | 缺 REQ 行 | clarify 有 REQ、trace 无 | strict FAIL | B-IA-R2-1 |
| INV-7 | IA-R3-1 | 命令表含名 | commands 输出 | 差集空 | G-IA-R3-1 |
| INV-8 | IA-R3-1 | soft 不误伤 | 非 strict + 缺口 | PASS+ADVISORY | G-IA-R3-1 |
| INV-9 | IA-R3-1 | 未注册检查 | 夹具去掉注册（selftest） | selftest 红 | B-IA-R3-1 |
| INV-10 | IA-R4-1 | 字段可解析 | qc/review 模板 | selftest ✅ | G-IA-R4-1 |
| INV-11 | IA-R4-1 | 进度计数 | seed 夹具 | 「进度 1 条」 | G-IA-R4-1 |
| INV-12 | IA-R5-1 | 样例形状 | order-export clarify/trace | 含画像与追溯 | G-IA-R5-1 |
| INV-13 | IA-R5-1 | 好样本自证 | selftest good | intake/trace PASS | G-IA-R5-1 |

## 活库探针勾选

| 探针 | 本 change | 备注 |
|------|-----------|------|
| 空与缺失 | 勾选（规程 N/A + B 种红） | 见 AS 边界表 |
| 非法与畸形 | 勾选 | 非法枚举 |
| 失败注入 | 勾选 | strict 夹具 |
| 默认不误伤 | 勾选 | soft |
