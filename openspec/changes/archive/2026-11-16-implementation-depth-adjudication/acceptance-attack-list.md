# 缺口攻击清单: implementation-depth-adjudication

**作者角色**: `testing-acceptance-adversary`（与样本作者分离）

| ID | 描述 | 严重度 | 依据 | 建议关闭 | 关闭状态 |
|----|------|--------|------|----------|----------|
| A1 | 只交 design 散文「要做深」却无 `constituent-depth.md` | high | E1；对外契约/产物完整性 | 补表或合法整表 N/A | 已关闭：本 change 有表 |
| A2 | 删掉种子「身份/立场」行装看不见 | high | E2；Q11 | 恢复种子行并 N/A | 已关闭：模板禁删行 + verify |
| A3 | 标 deep 但不写 VM 映射 | high | E4；对外可证伪 | 补映射 | 已关闭：IDA-R2 + verify |
| A4 | shallow 只写理由无 upgrade | high | E5 | 补 upgrade: | 已关闭：IDA-R2 + verify |
| A5 | deep 证据栏填 `TODO` | high | E6 | 换可复跑落点 | 已关闭：占位拒绝 |
| A6 | 用 DEEPENING HTML 报告冒充构成深度表 | low | E8 | 文档声明正交 | 已关闭：IX4/Non-Goals；推迟机械=下次改正交句时 |
| A7 | 整表 N/A 不写触发条件 | high | E7 | 补触发 | 已关闭：verify 三件套 |
