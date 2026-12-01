# Design: trusted-evidence-and-reuse-precision

**Change**: `trusted-evidence-and-reuse-precision`
**范围权威**: `proposal.md` + 用户三项缺陷指令 + 归档独立验收报告 F2/F3/F4
**前置假设**: 当前仓库无真实 legacy change；单进程 CLI；标准库可用

## 0′. 扫读摘要

| 字段 | 内容（各 ≤ 2 行） |
|------|-------------------|
| 架构一句话 | 复用分析执行层写签名查询记录 → 候选应用/门禁回读校验 → 能力策略读签名登记 → 引用证据区分声明与真实引用 |
| 关键 seam | 查询证据存储；能力授权登记；引用证据解析 |
| 难回退决策 | 把“信任”从可编辑 JSON 字段迁移到执行层签名记录/登记（旧分析 fail closed） |
| 人读 brief | 见 `human-brief.md` |
| 构成深度 | 权威见 `constituent-depth.md`（本设计仅摘要+链接；与 DEEPENING 正交） |
| 业务落地 | 权威见 `requirements-decomposition.md` §7；§3′ 给出机制支撑；**禁止**用构成深度表冒充 |

## 0. 设计会话

| 步 | 填充章节 | 人工确认焦点 | 状态 |
|----|----------|--------------|------|
| S1 | §1 Overview + Non-Goals | 范围遗漏或越界 | human-ok |
| S2 | §4 Seams + §7 API/Contract | 边界与兼容性 | human-ok |
| S3 | §2 QAS + §3 候选 + §5 决策 | 难回退是否够硬 | human-ok |
| S4 | §6 失败模式 + §10 W0 + §12 落地顺序 + §14 逻辑流 | 逻辑断层与闭环 | human-ok |
| S5 | 转入 acceptance-samples + execution-contract | 可测性与票粒度 | human-ok |

## 1. Architecture Overview

```text
[复用分析 analyze] → record_search → [.flow/code-assets 签名记录]
                                   ↘ [分析 JSON 仅作引用]
[候选应用 / codebase-aware / verify] → verify_search_evidence → 回读签名记录 → 通过/拒绝
[能力策略 resolve] → [openspec/legacy-registry.json 签名登记] → 能力子集 → [阶段门禁]
[候选文本] → reference evidence (AST/保守语法) → kinds/declarations → 通过/拒绝/人工复核
```

## 2. Architecture Drivers / Quality Attribute Scenarios

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|---------------|
| QAS-1 不可伪造 | 手工构造全字段查询 JSON | 拒绝并说明原因 | 反向样本 100% 拒绝 | 执行层签名记录 + query_id 回读 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.TrustedSearchEvidenceTests` |
| QAS-2 授权可审计 | change 自声明 legacy | 强制能力保持启用 | 反向样本 100% 拒绝 | 仓库级签名登记 + 工作区/能力绑定 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.LegacyRegistryTests` |
| QAS-3 语义精确 | 同名方法声明 | 不算复用 | 反向样本 100% 拒绝 | AST/保守声明识别 + 强引用分类 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.ReferenceEvidenceTests` |
| QAS-4 入口一致 | 从 Phase/Worker/Resume/verify 触发 | 同一拒绝语义 | 入口测试通过 | 共用 `verify_search_evidence` / `capabilities.resolve` | `python3 -m unittest tests.test_trusted_evidence_and_legacy.EntryPointTests` |

## 3. Candidate Options and Trade-offs

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 | 证据来源 | 本地满足硬约束? |
|------|----------|------|------|--------|-----------------|--------------|----------|------------------|
| A 现有模块 + 签名存储/登记 | 最小修复、保留契约 | 可控、可回归 | 需管理密钥 | 高 | 采纳 | 出现无法闭环入口 | 本地 | 是 |
| B 独立证据服务 | 集中治理 | 统一 | 新增基础设施/迁移 | 中 | 否决：违反最小修复 | 跨机共享成为真实需求 | 本地 | 否 |
| C 仅加强字段/正则 | 最低成本 | 快 | 无法阻止整段伪造 | 高 | 否决：缺陷仍可复现 | 不适用 | 本地 | 否 |

## 3′. 机制如何支撑（业务落地支撑）

| 映射行 ID | 支撑说明（机制 → 可观察结果） |
|-----------|------------------------------|
| BL1 | 签名记录只由执行层写入；校验按 query_id 回读并核对指纹/绑定/哈希 ⇒ 手工 JSON 无法通过 |
| BL2 | 能力例外只在签名登记命名该 change、工作区与能力子集时生效 ⇒ 自声明只能“请求”，不能授权 |
| BL3 | 声明识别先于调用识别；存在同名声明或仅弱类型引用 ⇒ 拒绝 ⇒ 同名方法声明不再算复用 |
| BL4 | 三个真实入口共用同一校验函数/能力解析 ⇒ 绕过底层函数不能进入 Worker 或后续阶段 |

## 4. Seams

| Seam | 位置 | Interface 要点 | 删除测试 | 影响面证据（→ architecture-fitness） | 下游实现票 |
|------|------|----------------|----------|--------------------------------------|-------------|
| S1 查询证据 | 复用分析执行层 ↔ 候选应用/门禁 | 写入：query_id/签名/绑定；读取：按 id 回放；错误：缺失/损坏/不符 | 删除 S1 ⇒ NEW 无法被证明，反向样本应失败 | AF-1 | T01 |
| S2 能力授权 | 能力策略 ↔ 阶段门禁/决策门禁 | 输入：change/工作区/能力；输出：enabled/source/mandatory；错误：未登记 ⇒ 全启用 | 删除 S2 ⇒ 自声明 legacy 关闭门禁 | AF-2 | T02 |
| S3 引用证据 | 复用校验 ↔ 候选应用 | 输入：符号+候选文本；输出：kinds/declarations/ambiguous；错误：无法判定 ⇒ 拒绝/复核 | 删除 S3 ⇒ 同名声明通过 | AF-3 | T03 |

## 5. Decision Records

| 决策 | 候选 | 裁决 | 理由 | ADR |
|------|------|------|------|-----|
| D1 信任来源 | 分析 JSON / 执行层签名记录 | 执行层签名记录 | JSON 可编辑，字段齐全不构成信任 | 本 change design（局部决策） |
| D2 legacy 授权 | change 自声明 / 仓库级签名登记 | 仓库级签名登记 | 防自我授权，可按能力子集与工作区绑定 | 本 change design（局部决策） |
| D3 引用判定 | 全文命中 / 可解释引用证据 | 可解释引用证据 | 声明/字符串/注释不是复用 | 本 change design（局部决策） |

## 6. Failure Modes and Blast Radius

| 失败模式 | 触发条件 | 影响范围 | 检测信号 | 缓解 / 补偿 |
|----------|----------|----------|----------|-------------|
| 证据存储缺失/损坏 | 被删除或写坏 | NEW 全部拒绝 | 错误含 “store is missing/corrupt” | 重新执行真实搜索 |
| 密钥不可用 | `.flow` 被清理且无环境变量 | 签名无法验证 ⇒ 拒绝 | 错误含 “key unavailable” | 通过环境变量提供受控密钥 |
| 登记缺失/过期/绑定不符 | 未登记或复制到别处 | 强制能力保持启用 | `legacy_ctl verify` 报告问题 | 由维护者重新登记 |
| 旧指纹 | 源码变化 | 旧查询不能支撑 NEW | 错误含 “fingerprint is stale” | 重新执行查询 |
| 无法判定的语法 | 不支持语言/歧义 | 保守拒绝 | 结果含 ambiguous/人工复核 | 人工复核或补解析器 |

### 结构影响面证据（CodeGraph）

| 字段 | 值 |
|------|-----|
| 触发？ | 是（跨模块接线：code_assets / capabilities / flow_gate / workflow_ctl / verify） |
| 查询 | `verify_applied`、`record_search`、`capabilities.resolve`、`is_current_profile` 的调用点 |
| 命令 | `rg` 调用点核对（CodeGraph 本机未授权，按兜底命令执行，见 `architecture-fitness.md` §3） |
| 摘要 | 调用点：workflow_ctl 候选应用、flow_gate codebase-aware/requirement/decision、verify reuse-first、tests |
| 对设计的含义 | S1/S2 必须在这四个入口共用，不能只修底层函数 |

## 7. API / Contract Changes

| 契约 | 变更 | 兼容性 | 验证 |
|------|------|--------|------|
| `record_search` 返回记录 | 新增 `query_id` 签名、`fingerprint_root`、可选 change/task | 向后兼容（新增字段） | 单元/集成 |
| `verify_applied(NEW)` | 由“字段齐全”改为“回读签名记录” | 破坏性（旧分析拒绝） | 反向样本 |
| `capabilities.resolve` | legacy 由登记授权；新增 `_legacy_caps` | 破坏性（自声明不再生效） | 反向样本 |
| `legacy_ctl` | 新增运维命令 | 新增 | 命令实测 |

**跨端契约适用？** 否（N/A 理由：无 FE/BE、HTTP/MQ/事件跨端契约；仅为仓库内 Python 模块契约）。

## 8. Data Model Changes

新增本地文件：项目 `.flow/code-assets/search-evidence.jsonl`（逐行签名记录）与 `evidence.key`；仓库 `openspec/legacy-registry.json`（条目数组，含签名）。不修改既有持久化结构，不删除数据。

**持久化适用？** 是（新增只追加证据文件；无 DDL）。

## 9. Migration Strategy

- 旧 NEW 分析：无可信记录 ⇒ 拒绝；重新执行 `analyze` 生成记录即可。
- 旧自声明 legacy：全部强制能力启用；如需兼容，由维护者用 `legacy_ctl add` 精确登记。
- 无数据破坏；回滚只需恢复旧代码，新增文件可保留（旧代码忽略）。

## 10. Walking Skeleton / Viability Spike (W0)

| 字段 | 值 |
|------|-----|
| 待验证假设 | 执行层写入 + 回读校验能阻止手工 JSON，同时真实查询可通过 |
| 最薄路径 | `record_search` → 分析 JSON 引用 → `verify_applied(NEW)` |
| 退出判据 | 正向样本 ok=true；全字段伪造 ok=false（命令+输出见 evidence/test-results.md） |
| 失败路由 | 回 §4 S1 或 §5 D1 调整信任边界 |
| 票号 | T01（已作为首个实现切片） |

## 11. Evolution / Revisit Triggers

| 决策 | 复评触发条件 | 复评动作 |
|------|--------------|----------|
| D1 | 需要跨机共享证据或密钥托管 | 评估独立证据服务/签名基础设施 |
| D2 | 出现真实 legacy change | 由维护者登记；若机制不足再扩展登记格式 |
| D3 | 接入正式语言解析器 | 用解析器替换保守规则，保留 fail closed |

## 12. Landing Order

1. T01 查询证据存储与校验
2. T02 legacy 登记与能力解析
3. T03 引用证据
4. T04 入口接线与回归
5. T05/T06 证据、独立质检与审查

## 13. 质量属性覆盖自查

- [x] 每个高优先级 QAS 有机制与 fitness check
- [x] 每个难回退决策至少两个候选
- [x] 每个候选有可逆性与改选触发
- [x] 失败模式覆盖缺失/损坏/过期/旧指纹/歧义
- [x] 跨 seam change 有 W0
- [x] §0 S1–S5 无 stale
- [x] §14 主路径逻辑流已填

## 14. 主路径逻辑流（逐步）

| 步 | 输入 | 处理 / 不变量 | 输出 | 失败分支 |
|----|------|----------------|------|----------|
| 1 | 需求文本 + 项目 | 执行两种以上独立搜索；写入签名记录 | 分析 JSON + 证据存储 | 存储不可用 ⇒ NEW 拒绝 |
| 2 | 候选文本 + 分析 | 回读记录；核对 id/项目/指纹/哈希/change/task | 通过/拒绝 | 任一不符 ⇒ 拒绝候选 |
| 3 | change 配置 | 能力解析：登记匹配才允许例外 | enabled/source | 未登记/失效 ⇒ 全启用 |
| 4 | 候选文本 + 候选符号 | 识别声明/构造/调用/注入/继承/组合 | kinds/declarations | 声明/弱引用/歧义 ⇒ 拒绝 |

## 15. 设计期探针（可选）

| probe | 命令 | 预期 | 失败路由 |
|-------|------|------|----------|
| 伪造 NEW | `python3 -m unittest tests.test_trusted_evidence_and_legacy.TrustedSearchEvidenceTests` | 反向样本全拒绝 | 回 §5 D1 |
| 自声明 legacy | `python3 -m unittest tests.test_trusted_evidence_and_legacy.LegacyRegistryTests` | 全部强制能力启用 | 回 §5 D2 |
| 同名声明 | `python3 -m unittest tests.test_trusted_evidence_and_legacy.ReferenceEvidenceTests` | 声明样本拒绝 | 回 §5 D3 |
