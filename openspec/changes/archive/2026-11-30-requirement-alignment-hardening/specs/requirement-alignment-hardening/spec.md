# Spec: requirement-alignment-hardening

## Requirement

### R1 SDD 入口访谈
正常入口进入需求访谈；未确认不得进入设计。

### R2 项目知识驱动
访谈前使用项目画像/已有能力/CodeGraph 结果。

### R3 意图与方案分离
区分业务目标、技术方案、明确约束、事实与推断。

### R4 隐含需求与联动
主动发现隐含需求、业务边界与跨能力联动。

### R5 问题分类
问题先分 A（证据可解）/B（专家自主）/C（用户澄清）/D（人工决策）。

### R6 访谈状态机
支持暂停、恢复、问题去重与已回答复用。

### R7 来源与假设台账
每条需求记录来源类型、证据、版本与哈希；推断不得标为用户确认。

### R8 独立需求对抗
独立角色输出 findings；阻塞项必须回流。findings 必须落入 requirements store
（含 role / independent / severity / resolution），并由基线哈希覆盖；只写在独立报告里不算。

### R9 宿主人工交互
核心决策经宿主原生交互；缺环境标 NOT_EVALUATED。

### R10 共同理解确认
生成可读摘要并由真实用户确认；版本/哈希匹配。

### R11 G0 强制
入口拒绝缺失基线、未关阻塞项、伪造确认与哈希漂移。

### R12 需求变更失效
变更触发影响分析并使旧确认/设计/任务/测试失效。

### R13 上下文继承
已确认需求/决策按角色传给下游；私有会话不泄漏。

### R14 绕过防护
拒绝伪造确认、跳阶段、直接 Worker、恢复入口绕过。基线哈希必须由仓库外 HMAC
密钥签名；无密钥、签名不符、或篡改后重算明文哈希，均不得判 `pass`。

### R15 需求到代码闭环
真实项目完成访谈→确认→设计→复用→开发→测试→知识更新。由可复跑的新链脚本执行；确认环节的真实宿主弹窗证据仍归 R9。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|---|---|---|---|---|---|
| V1-R1-1 | 入口访谈 | 临时 change 入口 | 未确认进设计被拒 | Phase 1 / orchestrator | fatal |
| V1-R2-1 | 项目知识 | 查询记录 | 访谈产物引用证据 | Phase 0 / PM | fatal |
| V1-R3-1 | 意图分离 | 正反样本 | 方案不当目标 | Phase 0 / PM | fatal |
| V1-R4-1 | 隐含/联动 | 跨能力表 | 有 WHEN→THEN 或合法 N/A | Phase 0 / PM | fatal |
| V1-R5-1 | 分类 | ledger | A 类未直接问用户 | Phase 0 / PM | fatal |
| V1-R6-1 | 状态恢复 | 中断恢复 | 已答不复问 | Phase 3 / backend | fatal |
| V1-R7-1 | 来源台账 | ledger 校验 | 来源/版本/哈希齐 | Phase 0 / PM | fatal |
| V1-R8-1 | 独立对抗 | 独立记录 + store 导入 | findings 全量入 store 且被基线哈希覆盖 | Phase 1 / adversary | fatal |
| V1-R9-1 | 宿主交互 | H 等级证据 | 真实 response 或 NE | Phase 0 / testing | fatal |
| V1-R10-1 | 共同理解 | 摘要+确认 | L3 hash-bound | Phase 0 / PM | fatal |
| V1-R11-1 | G0 | 四入口负样本 | 缺失/伪造被拒 | Phase 1 / orchestrator | fatal |
| V1-R12-1 | 变更失效 | 版本变化 | 旧确认失效 | Phase 1 / architect | fatal |
| V1-R13-1 | 上下文继承 | context 测试 | 需求知识到达下游 | Phase 3 / backend | fatal |
| V1-R14-1 | 绕过攻击 | 伪造/篡改/重算明文哈希 | 全部拒绝；无外部密钥不得 pass | Phase 1 / orchestrator | fatal |
| V1-R15-1 | E2E | 新链脚本执行（红→绿） | 访谈→签名基线→设计→开发→测试→知识更新 | Phase 3/5 / testing | fatal |

## Definition of Done

- [x] 需求基线由真实用户确认，来源可追溯。
- [x] 访谈状态可暂停/恢复，问题去重。
- [x] A/B/C/D 分类写入台账。
- [x] 独立对抗 findings 与阻塞项回流，且全量 findings 进入基线哈希。
- [x] G0 入口拒绝缺失/伪造/漂移。
- [x] 需求变更使旧确认/设计/任务/测试失效。
- [x] 需求知识按角色继承且私有会话隔离。
- [ ] 12 场景与 A/B 记录（12 场景测试已跑；A/B 未跑，不等于 RA15 未闭合）。
- [x] 新基线由外部 HMAC 密钥签名、无密钥不得判 pass（归档 v3 历史基线保持原样、只读）。
- [x] 新增可复跑的 RA 全链 E2E（访谈→签名基线→设计→开发→测试→知识更新）。
- [x] 运行时副本已同步，且其派生标记的 revision 已更新。
