# trusted-evidence-and-reuse-precision

## Requirement

### R1 可信查询证据

系统必须只接受由执行层写入、带不可预测查询标识、签名且与项目、工作区、代码指纹、查询策略与文本、工具、时间、结果哈希、责任专家以及 change/task 绑定的查询记录。分析文件中的字段齐全、`trust`、`source` 与 `executed` 标记不得单独构成信任。查询记录缺失、损坏、签名不符、来自其他项目/change/task、指纹陈旧、或两条记录实为同一策略/内容时，新增能力决策必须被拒绝。

### R2 可信历史兼容授权

系统必须只允许仓库级、按 change 标识、工作区、能力子集、来源、理由、批准人与有效期登记的授权来缩小强制能力。change 自身的配置只能请求兼容，不能授予兼容；指向任意已存在的归档、ADR 或测试证据不能单独授权；未登记、登记失效、绑定不匹配或登记不可验证时，强制能力必须全部保持启用。

### R3 可解释引用证据

系统必须区分方法/函数/类型声明、构造调用、方法调用、静态调用、类型引用、依赖注入、继承/接口实现与组件组合/委托。声明、局部同名变量、字符串、注释、未使用导入、测试名称或文档文本不得作为复用成功证据。对无法可靠判断的语法必须保守拒绝或要求人工复核，不得把含糊命中判为通过。

### R4 入口一致与行为不回退

系统必须在真实主流程入口（阶段门禁、候选应用、恢复与校验命令）一致使用上述校验与能力解析；不得因本次修复改变既有预算、审批、审计或隔离机制的行为。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|---|---|---|---|---|---|
| VM-R1-1 | 全字段伪造查询记录 | 单元测试 | 新增决策被拒并给出原因 | Phase 3 / testing-integration | fatal |
| VM-R1-2 | 未写入可信存储的伪造记录 | 单元测试 | 被拒 | Phase 3 / testing-integration | fatal |
| VM-R1-3 | 未知/随机查询标识 | 单元测试 | 被拒 | Phase 3 / testing-integration | fatal |
| VM-R1-4 | 篡改结果或哈希 | 单元测试 | 被拒 | Phase 3 / testing-integration | fatal |
| VM-R1-5 | 跨项目/change/task 借用 | 单元测试 | 被拒 | Phase 3 / testing-integration | fatal |
| VM-R1-6 | 旧指纹记录 | 单元测试 | 被拒 | Phase 3 / testing-integration | fatal |
| VM-R1-7 | 同一策略/内容伪装两次搜索 | 单元测试 | 被拒 | Phase 3 / testing-integration | fatal |
| VM-R1-8 | 存储缺失/损坏/记录被删 | 单元测试 | 被拒 | Phase 3 / testing-integration | fatal |
| VM-R1-9 | 真实两种策略/零候选 | 单元测试 | 通过且哈希可复算 | Phase 3 / testing-integration | fatal |
| VM-R2-1 | 自声明 legacy + 归档/ADR/证据 | 单元/集成测试 | 四项强制能力仍启用 | Phase 3 / testing-integration | fatal |
| VM-R2-2 | 复制他 change 字段/登记到别处 | 单元测试 | 被拒 | Phase 3 / testing-integration | fatal |
| VM-R2-3 | 伪造签名/批准人/过期/绑定不符 | 单元测试 | 被拒 | Phase 3 / testing-integration | fatal |
| VM-R2-4 | 登记缺失/损坏/密钥不可用 | 单元测试 | 强制能力全启用 | Phase 3 / testing-integration | fatal |
| VM-R2-5 | 合法登记 + 匹配能力子集 | 单元/集成测试 | 仅登记范围关闭，其余启用 | Phase 3 / testing-integration | fatal |
| VM-R2-6 | 普通当前 change | 单元测试 | 不受历史登记影响 | Phase 3 / testing-integration | fatal |
| VM-R3-1 | Java/Python/JS 同名声明 | 单元测试 | 不算复用 | Phase 3 / testing-integration | fatal |
| VM-R3-2 | 局部变量/未使用导入/注释/字符串/测试名 | 单元测试 | 不算复用 | Phase 3 / testing-integration | fatal |
| VM-R3-3 | 声明 + 本地调用、仅类型定义 | 单元测试 | 不算复用 | Phase 3 / testing-integration | fatal |
| VM-R3-4 | 构造/实例调用/注入/继承/组合/静态调用 | 单元测试 | 算复用并给出证据类型 | Phase 3 / testing-integration | fatal |
| VM-R4-1 | 真实入口拒绝伪造 NEW | 入口测试 | codebase-aware 与 reuse-first 均失败 | Phase 3 / testing-integration | fatal |
| VM-R4-2 | 能力解析由入口共用 | 入口测试 | 自声明/登记行为在所有入口一致 | Phase 3 / testing-integration | fatal |

## Definition of Done

- [x] 四项需求均有正向与反向样本，且反向样本在修复后真实被拒。
- [x] 查询证据由执行层签名记录支撑，分析 JSON 字段不再单独构成信任。
- [x] legacy 例外只对签名登记精确命中的 change/工作区/能力子集生效。
- [x] 同名声明、局部变量、导入、注释、字符串、测试文本不再算复用。
- [x] 三个真实入口（候选应用、codebase-aware、reuse-first）均使用可信校验。
- [x] 定向测试与可运行全量回归已执行并记录命令、退出码、计数。
- [x] 未评估项（已知环境失败、未安装运行时）如实登记，不写 PASS。
- [x] 规约集内无文件路径与代码片段。
- [x] 未记录密钥；HMAC 信任边界与剩余风险已如实登记。
- [x] 运行时副本同步条：本 change 非规则变更类，不适用；未改动规则文档/执行文档/词汇表/配置清单。
