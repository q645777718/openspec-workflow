# Clarify: approval-gate-bootstrap

## 0. 需求画像

| 字段 | 值 |
|------|-----|
| 需求类型 | enhancement |
| 变更面 | API, integration, auth |
| 风险等级 | high |
| 未知度 | medium |
| 必答维度 | 功能范围与行为, 边界与失败处理, 约束与权衡, 完成信号, 占位符/模糊表述 |
| 可 N/A 维度及理由 | 交互与 UX 流程: 弹窗由宿主提供，无自研 UI |
| 本轮问题预算 | 3 |
| 停止条件 | 审批通道三态、身份策略、首次启动 smoke 决策明确 |

## 0′. 方向锚

| 项 | 内容 | 来源（用户/假设） |
|----|------|-------------------|
| 谁 + 场景 | 项目负责人第一次在 ZCode/Cursor/Claude Code/Codex 上跑 `/sdd` | 用户 |
| 成功标准（可度量） | 首次启动写出 READY profile；支持弹窗的宿主完成人工确认；不支持的宿主 fallback/blocked | 用户 |
| 非目标 | 不实现原生 OIDC/GitHub 服务端；不自动批准 | 用户 |
| 硬约束 | PENDING 不得当 READY；reviewer≠runner；密钥不落盘 | 用户 |

## 0″. 意图理解卡

| 项 | 内容 | 来源/状态 | 证据 / 去向 |
|----|------|-----------|-------------|
| INT-1 用户目标 / 业务结果 | 首次 `/sdd` 自动建立可核对的审批通道 | 用户确认 | proposal.md |
| INT-2 用户 / 角色 | 项目负责人；reviewer 独立于 runner | 用户确认 | profile/identity |
| INT-3 核心流程 | host 探测 → profile → 弹窗/回退 → 后续 gate | 用户确认 | WORKFLOW |
| 明确约束 | 不伪造、不自动批准、无通道 BLOCKED | 用户确认 | AGENTS |
| 非目标 | 不实现原生 OIDC/GitHub 服务端 | 用户确认 | proposal |
| 已确认事实 | 当前宿主 ZCode；AskUserQuestion 可用；gate 代码已存在 | 仓库事实 | gate/host.json |
| Agent 推断 | Cursor/Claude/Codex 弹窗能力未知 | Agent 推断 | 一律 fallback |
| 待确认假设 | 负责人愿意确认通道与身份 | 假设 | assumptions A1 |
| 未决决策 | 无（已核对：Q1–Q3 已关闭） | N/A | open-questions.md |
| 风险 | 权限/身份/安全高；无迁移/并发 | risk-profile | risk-profile |
| 验收条件 | profile READY；fallback/blocked 明确；身份失败关闭 | 用户确认 | spec |
| 测试维度 | normal/exception/boundary/extreme/distributed：宿主矩阵、弹窗 smoke、身份、重放；distributed N/A: 串行门禁 | 用户确认 | test-strategy.md |
| 风险档位与证据 | high | risk-profile | risk-profile |

## 1. 需求条目

| REQ-ID | 需求陈述 | 来源 | 优先级 | 验收信号 | 状态 |
|---|---|---|---|---|---|
| REQ-1 | 首次启动 bootstrap 并写 profile | 用户 | P0 | profile PENDING | open |
| REQ-2 | 支持宿主弹窗确认 + smoke | 用户 | P0 | popup_verified | open |
| REQ-3 | 非支持宿主 fallback/blocked | 用户 | P0 | 不声称弹窗 | open |
| REQ-4 | 身份验证失败关闭 | 用户 | P0 | identity 测试 | open |
| REQ-5 | 后续 gate 读取 profile | 用户 | P1 | profile READY 才能 gate | open |

## 2. 覆盖网格

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | 首次启动行为是否说清 | 必答 | Clear | proposal/design |
| 2 | 领域与数据模型 | profile 字段是否说清 | 条件 | Clear | templates/approval-profile.json |
| 3 | 交互与 UX 流程 | 弹窗交互 | N/A | Clear | N/A: 弹窗由宿主提供 |
| 4 | 非功能质量属性 | 启动开销/可运维 | 条件 | Clear | 一次性 startup，无预算 |
| 5 | 集成与外部依赖 | 宿主/验证器 | 条件 | Clear | design §2 |
| 6 | 边界与失败处理 | PENDING/blocked/重放 | 必答 | Clear | spec R3/R4 |
| 7 | 约束与权衡 | 默认身份 none | 必答 | Clear | 接受：D3 |
| 8 | 术语与一致性 | 词汇表新增术语 | 条件 | Clear | glossary |
| 9 | 完成信号 | 何谓 READY | 必答 | Clear | spec DoD |
| 10 | 占位符/模糊表述 | 无占位 | 必答 | Clear | 本文件 |

## 2′. 歧义扫描

| # | 歧义类 | 候选缺口 | 为何两者都合理 | 变成例子（WHEN…THEN…） | 处置 |
|---|--------|----------|----------------|------------------------|------|
| 1 | 术语 | “弹窗”指宿主 UI 还是 gate-request | 不同宿主能力不同 | WHEN 宿主无提问工具 THEN 不声称弹窗 | 接受：D2 |
| 2 | 角色 | reviewer 是姓名还是平台账号 | 自述 vs 认证 | WHEN 无 token THEN identity_verified=false | 接受：D3 |
| 3 | 失败语义 | 缺 profile 是 fallback 还是 blocked | 安全 vs 可用 | WHEN gate 缺 READY profile THEN 停止 | 接受：R5 |
| 4 | 边界 | host 在 request/confirm 之间变化 | 环境可变 | WHEN 宿主变化 THEN block/force | 接受：R5 |

## 2″. 示例映射

| 需求片段 | WHEN…THEN… 示例 | 处置 |
|---|---|---|
| 首次启动 | WHEN 首次 /sdd THEN 写 PENDING profile | REQ-1 |
| 弹窗确认 | WHEN 宿主支持提问 THEN 弹窗确认并 smoke | REQ-2 |
| 非支持宿主 | WHEN Cursor/CI THEN fallback/blocked | REQ-3 |

## 3. 问题卡

| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 | 默认假设（若用户不答） | 优先级 |
|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|------------------------|--------|
| Q1 | 首次启动是否强制人工确认 | 启动流程 | design | 5 | 2 | 10 | 强制确认，安全 | 自动继续，风险高 | 强制确认 | 用户明确 | 强制确认 | P0 |
| Q2 | 非支持宿主如何处理 | 通道策略 | design | 5 | 2 | 10 | fallback，可用 | blocked，最安全但不可用 | fallback | 用户明确 | fallback | P0 |
| Q3 | 身份默认策略 | 身份验证 | spec | 4 | 2 | 8 | none，试点可用 | 强制 token，门槛高 | none（强身份 opt-in） | 用户明确 | none | P0 |

## 4. 假设

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 负责人愿意首次确认通道 | 用户要求 | 无法 READY | bootstrap confirm | product-manager | open | 2026-12-01 |
| A2 | 非 ZCode 无通用提问工具 | 未验证 | 误判弹窗 | host 探测/人工复核 | architect | validated | 2026-12-01 |
| A3 | 旧试点结论不改写 | 范围约束 | 结论漂移 | 报告核对 | PM | validated | 2026-12-01 |

## 5. 决策账本

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |
|----|------|------|------|----------|------|
| D1 | 首次启动 bootstrap | 强制 | 用户 | design/spec | decided |
| 接受：D2 | 通道三态 | host-popup/fallback/blocked | 用户 | design | decided |
| 接受：D3 | 身份默认 | none；强身份 opt-in | 用户 | spec | decided |
| D4 | PENDING 不得 READY | 强制 | 用户 | spec/tests | decided |

## 6. DoR

- [x] 网格无未处置 Missing
- [x] 高影响问题已关闭
- [x] 假设有影响与验证
- [x] 验收可测
- [x] 非目标明确
- [x] 决策账本可追溯
- [x] 需求画像已定
- [x] REQ 条目已编号

## 7. 问题召回双统计

| 来源 | 问题数 | 处置 |
|---|---|---|
| 本轮访谈 | 3 | Q1–Q3 已关闭 |
| Agent 自查 | 4 | 歧义扫描 4 行已处置 |
