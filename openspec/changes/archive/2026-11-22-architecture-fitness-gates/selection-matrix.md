# Selection Matrix: architecture-fitness-gates

> N/A: 无独立架构运行时选型；沿用既有校验器标准库实现（扩展 `verify.py` + 模板）

本 change 不引入新存储/消息/RPC/编排运行时候选；实现路径唯一（在既有量具内增加 `architecture-fitness`）。design §3 的 A/B/C 为规程取舍对照，不构成需本表加权的基础设施选型。

| 候选 | 结论 |
|------|------|
| 扩展既有校验器 + 模板 | 唯一路径（采纳） |
| 独立 fitness 脚本 | 否决（分裂命令表与自证） |
| 新增 fatal gate-id | 否决（D2：先 advisory） |
