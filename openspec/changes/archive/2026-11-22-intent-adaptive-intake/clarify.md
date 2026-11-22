# Clarify: intent-adaptive-intake

**Change**: `intent-adaptive-intake`
**Owner**: product-manager（本 change）
**状态**: dor-ready

> Phase 0 澄清工作纸。先定需求画像与 REQ 条目，再按适用性深挖覆盖网格；假设与决策账本须可追溯到回答与来源。

## 0. 需求画像

| 字段 | 值 |
|------|-----|
| 需求类型 | enhancement |
| 变更面 | API |
| 风险等级 | medium |
| 未知度 | low |
| 必答维度 | 功能范围与行为, 集成与外部依赖, 边界与失败处理, 约束与权衡, 完成信号, 占位符/模糊表述 |
| 可 N/A 维度及理由 | 交互与 UX 流程: 无终端用户 UI，纯规则集/CLI；领域与数据模型: 无业务持久化实体（条件维，本轮 N/A）；非功能质量属性: 无独立性能/SLO 目标，可观测性由命令输出覆盖；术语与一致性: 机制术语沿用词汇表，本轮不新增领域词为必答 |
| 本轮问题预算 | 5 |
| 停止条件 | 画像字段与 REQ 五条已编号且 DoR 全勾；或出现 ungrillable 体验题转 prototype/blocked |

## 0′. 方向锚

| 项 | 内容 | 来源（用户/假设） |
|----|------|-------------------|
| 谁 + 场景 | 流水线主 Agent / PM / 架构师在 Phase 0–3 写 clarify 与追溯；CI 跑 verify | 用户 |
| 成功标准（可度量） | `intake`/`trace` 可复跑；默认 advisory；`--strict` 缺口 FAIL；selftest 绿；命令表与 AGENTS 已接线 | 用户 |
| 非目标 | 不升 fatal gate-id；不做 B/C；不强制同步未授权运行时副本；无第三方依赖 | 用户 |
| 硬约束 | Python 标准库；WIP=1；G2/G3 trace 分文件；新语义先 advisory | 用户 |

## 1. 需求对象卡

| 字段 | 内容 |
|------|------|
| 角色 | 主 Agent、product-manager、质检/审查裁判、CI |
| 任务/旅程 | 填画像 → 编号 REQ → 写追溯 → verify intake/trace → selftest |
| 数据与实体 | 需求画像字段、REQ 行、追溯表、ADVISORY 行 |
| 接口/集成 | `verify.py intake` / `trace` / `all` / `selftest`；`--strict` |
| 质量属性 | 可复跑、默认不误伤旧 change、strict 可升严 |
| 约束 | 仅 stdlib；规则变更 DoD；串行派发 |
| 未知 | 运行时副本授权时机（降级路径已定） |

## 1′. 需求条目

| REQ-ID | 需求陈述 | 来源（用户/推断/假设） | 优先级 | 验收信号 | 状态 |
|--------|----------|------------------------|--------|----------|------|
| REQ-PROFILE | clarify 含需求画像合法枚举与适用性网格；类型/变更面驱动必答维度不得 Missing 无处置 | 用户 | P0 | `verify.py intake` 对合规 clarify PASS；缺处置 + `--strict` ⇒ FAIL | done |
| REQ-TRACE | 每条 REQ 可追溯至设计/任务/AS（G2）与测试/证据（G3）；无孤儿 AS | 用户 | P0 | `verify.py trace` 覆盖全部 REQ；G2/G3 分文件 | done |
| REQ-WIRE | intake/trace 接入 ALL_CHECKS、命令表、AGENTS advisory、config 产物集与 BUSINESS_SEGMENT | 用户 | P0 | `verify.py commands` 含 intake/trace；`all` 执行两项 | done |
| REQ-AT00 | 报告模板「返工模式」「被审产物集」可被 `_field` 解析；seed 进度计数为 1 | 用户 | P0 | selftest A-T00 段绿 | done |
| REQ-EXAMPLE | order-export 等样例与 selftest 夹具体现新模板形状 | 用户 | P1 | 样例含画像/追溯；selftest 好样本含 intake/trace | done |

## 2. 覆盖网格

> 状态 ∈ {Clear, Partial, Missing}。适用性 ∈ {必答, 条件, N/A}；N/A 必须在证据/处置给理由。

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | 画像/追溯/接线/A-T00/样例五条是否说清 | 必答 | Clear | REQ-PROFILE…EXAMPLE；proposal §1 |
| 2 | 领域与数据模型 | 是否引入业务持久化模型 | N/A | Clear | N/A: 规则集/CLI 量具，无 DDL/实体所有权 |
| 3 | 交互与 UX 流程 | 是否有终端用户交互 | N/A | Clear | N/A: 无 UI；交互面为 markdown 模板与 CLI |
| 4 | 非功能质量属性 | 是否有独立 SLO | 条件 | Clear | 可复跑/默认 advisory；无独立 perf 目标；QAS 见 design |
| 5 | 集成与外部依赖 | verify 与规则层/配置如何接线 | 必答 | Clear | REQ-WIRE；WORKFLOW 命令表；config G2/G3 |
| 6 | 边界与失败处理 | 缺画像/缺 REQ/缺追溯/strict vs soft | 必答 | Clear | Q1–Q2；B-IA-* 负样本 |
| 7 | 约束与权衡 | stdlib、advisory 默认、未授权副本 | 必答 | Clear | 方向锚硬约束；DoD 降级条 |
| 8 | 术语与一致性 | 机制术语是否新造 | 条件 | Clear | 沿用词汇表；advisory 门禁名 intake/trace |
| 9 | 完成信号 | selftest 绿 + 接线齐 + 证据 | 必答 | Clear | DoR + DoD + tasks 全勾 |
| 10 | 占位符/模糊表述 | 是否残留 TBD | 必答 | Clear | 全文无待补占位；证据与哈希以本机 verify 实跑为准 |

## 3. 问题卡

| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 | 默认假设（若用户不答） | 优先级 |
|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|------------------------|--------|
| Q1 | intake/trace 默认 fatal 还是 advisory？ | 门禁分级 | AGENTS / verify | 5 | 1 | 5 | advisory：旧 change 不误伤 | fatal：立刻阻断全仓旧产物 | advisory + `--strict` | 用户 | advisory | P0 |
| Q2 | G2 与 G3 是否共用同一 requirement-trace 文件？ | 防 drift | config / template | 5 | 1 | 5 | 分文件：Phase 3 更新不废 G2 | 同文件：G3 写证据废 G2 哈希 | 分文件 | 用户 | 分文件 | P0 |
| Q3 | 变更面取值用 API 还是 integration？ | 画像枚举 | clarify | 2 | 2 | 4 | API：强调 verify CLI 契约面 | integration：强调接线 | API（verify CLI） | 用户 | API | P1 |
| Q4 | 未授权运行时副本如何处置？ | DoD | spec DoD | 4 | 1 | 4 | 降级 advisory + 死文档声明 | 阻断直至授权 | 降级 advisory | 用户 | 降级 | P0 |
| Q5 | A-T00 是否单独成票？ | 票序 | contract | 3 | 1 | 3 | 独立 T00 先脚手架 | 并入 T01 | 独立 T00 | 用户 | 独立 T00 | P1 |

## 4. 假设

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 标准库足够实现 intake/trace 解析 | 既有 verify.py | 需新依赖，违反硬约束 | py_compile + selftest | backend | validated | 2026-12-01 |
| A2 | 活动 change 的 clarify 可被 markdown 表解析 | 模板约定 | intake 假绿/假红 | selftest 夹具 | backend | validated | 2026-12-01 |
| A3 | baseline-hash 在产物冻结后由主 Agent 用 verify.aggregate 写入 | 台账纪律 | 未冻结即写 pass ⇒ 假门禁 | 冻结后复算；workpad 检查 PASS | orchestrator | validated | 2026-11-22 |

## 5. 决策账本

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |
|----|------|------|------|----------|------|
| D1 | 新检查分级 | advisory + `--strict` | 用户 Q1 | spec / design / test | decided |
| D2 | trace 落点 | G2 根文件 / G3 evidence 副本 | 用户 Q2 | design / contract / AS | decided |
| D3 | 变更面 | API | 用户 Q3 | design / AS | decided |
| D4 | 运行时副本 | 未授权 → advisory 降级 | 用户 Q4 | spec / ops | decided |
| D5 | A-T00 | 独立 T00 | 用户 Q5 | contract | decided |

## 6. DoR

- [x] 网格无未处置 Missing
- [x] 高影响问题已关闭
- [x] 假设有影响与验证
- [x] 验收可测
- [x] 非目标明确
- [x] 决策账本可追溯
- [x] 需求画像已定
- [x] REQ 条目已编号
