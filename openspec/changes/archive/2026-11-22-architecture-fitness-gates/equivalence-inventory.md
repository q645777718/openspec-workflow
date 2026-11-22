# 等价类/组合清单：architecture-fitness-gates

| ID | 需求 | 等价类 | 代表输入 | 预期 | 样本 |
|----|------|--------|----------|------|------|
| INV-1 | AF-R1-1 | 合规命令+频率 | 本 change architecture-fitness §2 | architecture-fitness PASS | G-AF-R1-1 |
| INV-2 | AF-R1-1 | 人工对照 | 高优行「人工检查/人工对照」 | soft: ADVISORY+PASS；strict: FAIL | B-AF-R1-1 |
| INV-3 | AF-R1-1 | 缺频率 | 有命令无频率/断言 | soft ADVISORY / strict FAIL | B-AF-R1-1 |
| INV-4 | AF-R2-1 | 真实兜底有输出 | `verify.py architecture` / `rg` + evidence/architecture/*.txt | PASS | G-AF-R2-1 |
| INV-5 | AF-R2-1 | Seam 双无 | 无 CodeGraph 且无兜底输出 | soft ADVISORY / strict FAIL | B-AF-R2-1 |
| INV-6 | AF-R2-1 | 非法整表 N/A | 有触发却整表 N/A | soft ADVISORY / strict FAIL | B-AF-R2-1 |
| INV-7 | AF-R3-1 | ADR 节齐全 | 引用 ADR-0005/0006 | PASS | G-AF-R3-1 |
| INV-8 | AF-R3-1 | 缺 Revisit / 难回退无 ADR | 夹具去节或设计声明难回退无 ADR | soft ADVISORY / strict FAIL | B-AF-R3-1 |
| INV-9 | AF-R4-1 | 命令表含名 | commands 输出 | 差集空 | G-AF-R4-1 |
| INV-10 | AF-R4-1 | soft 不误伤 | 非 strict + 缺口 | PASS+ADVISORY | G-AF-R4-1 |
| INV-11 | AF-R4-1 | 未注册检查 | 夹具去掉注册（selftest） | selftest 红 | B-AF-R4-1 |
| INV-12 | AF-R5-1 | 四节模板存在 | templates/architecture-fitness.md | 可审阅/自证 | G-AF-R5-1 |
| INV-13 | AF-R5-1 | 审查轴纪律缺失 | 模板去掉引用/N/A 要求（夹具） | 质检/selftest 不成立 | B-AF-R5-1 |

## 活库探针勾选

| 探针 | 本 change | 备注 |
|------|-----------|------|
| 空与缺失 | 勾选（规程 N/A + B 种红） | 见 AS 边界表 |
| 非法与畸形 | 勾选 | 人工对照、非法整表 N/A |
| 失败注入 | 勾选 | strict 夹具 |
| 默认不误伤 | 勾选 | soft |
