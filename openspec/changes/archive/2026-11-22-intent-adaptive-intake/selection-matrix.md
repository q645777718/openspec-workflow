# Selection Matrix: intent-adaptive-intake

> N/A: 无架构选型；沿用既有 verify.py 标准库实现

本 change 不引入新存储/消息/RPC 候选；实现路径唯一（扩展既有校验器与模板）。无 A/B 候选需 ADR 拍板。

| 候选 | 结论 |
|------|------|
| 扩展 `scripts/verify.py` + 模板 | 唯一路径（采纳） |
| 独立新校验脚本 | 否决（分裂命令表与自证） |
| 引入第三方解析库 | 否决（硬约束：stdlib） |
