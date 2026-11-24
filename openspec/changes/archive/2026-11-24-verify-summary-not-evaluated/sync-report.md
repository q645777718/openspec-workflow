# Sync Report — verify-summary-not-evaluated

| 项 | 结果 |
|----|------|
| 共享规约 | 更新 2 个 capability：`verify-honesty`（分组三态 + R8，sha12=`990be581ce7e`）/ `verify-json-summary`（overall/segments + 退出码 0/1/2，sha12=`e584c9f28adc`）；均为 `status=synced` |
| INDEX | 同步记录新增本 change 行；#17 `verify-honesty` 更新来源与指纹；新增 #24 `verify-json-summary`（补此前未登记） |
| progress | 新增 `verify-summary-not-evaluated` 归档行（G2/G3/G4/G5） |
| 冲突 | 无 |
| 规则层同步 | `AGENTS.md` 分组三态引用词汇表；`WORKFLOW.md` 命令表与汇总三态说明；`docs/glossary.md` 新增「分组三态」「NOT EVALUATED」；`README.md` 最近变更与自检说明 |
| 运行时副本 | `runtime-skills/sdd/SKILL.md` + `runtime-skills/workflow-conductor/SKILL.md` 派生标记 → `0f40d84ceb43`；用户作用域三处副本已同步且逐字节一致 |
| 上游技能 | 未改 `.opencode/skills/**` 任何字节 |
