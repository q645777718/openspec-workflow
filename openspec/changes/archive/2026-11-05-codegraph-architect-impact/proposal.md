# Proposal: codegraph-architect-impact

**Change**: `codegraph-architect-impact`  
**范围权威**: Phase 0 对齐记录（workpad Q1–Q9）+ `requirements-decomposition.md` + `prd-input.md`  
**前置**: 无阻塞依赖 change；目标环境可取得 Node/npx（对抗 #1）

## 1. Problem Statement

流水线已要求在提案 Impact Analysis、设计 Blast Radius 等栏填写影响面，但 Phase 1 / 架构体检**没有强制、也没有可复跑工具义务**用结构图支撑这些栏 → 「有栏无证据」。仅依赖本机全局安装 CodeGraph 则迁移性差。

## 2. Proposed Solution

1. 规则层：AGENTS（决策）+ WORKFLOW（步骤）规定三触发下必须产出**结构影响面证据**；架构体检加深 brief 前同样强制。  
2. 产物形状：design / proposal 模板增加证据节；architect 职责边界强制评估。  
3. 迁移契约：本仓 `ensure-codegraph` 钉死 semver + MCP 模板；CURSOR/README 说明 openspec-init 默认接线；目标仓 `codegraph init`；索引可再生、日常增量 sync。  
4. 挂载：本仓自建薄技能 `codegraph-impact`（教 agent 何时/如何调 CLI/MCP）；计入技能清单；`config.skills.design` 与 `independent` 引用。  
5. G2：advisory 核对证据节或合法 N/A/blocked/降级声明。  
6. 规则变更类 DoD：运行时副本同步（未授权则降级声明）。

## 3. Alternative Approaches Considered

| 候选 | 驱动因素 | 优点 | 代价 | 可逆性 | 结论 / 否决理由 | 改选触发条件 |
|------|----------|------|------|--------|-----------------|--------------|
| A 钉版本 bootstrap + 规则义务 + 薄技能 | 迁移可复述、不 vendor | 与 Phase 0 一致 | 首次 bootstrap 成本 | 高 | **采纳** | 见 Non-Goals 改选 |
| B 仅全局 CLI | 实现快 | 零仓内脚本 | 迁移差 | 高 | **否决**（Phase 0） | 接受单机工具链 |
| C vendor 引擎源码 | 离线 | clone 即有码 | 体积/分叉 | 低 | **否决** | 强制离线交付 change |
| D 第二套图谱（Graphify 等） | 可视化 | 文档入图 | 双索引 | 中 | **否决**（V1） | 另开 change |

## 4. Impact Analysis

| 影响面 | 说明 |
|--------|------|
| 模块 / 服务 | 规则集文档、模板、专家边界、config、薄技能、ensure 脚本、MCP 模板；无业务运行时 |
| 上游 / 下游 | Phase 1 architect、架构体检加深、G2 advisory；下游实现仍读 design |
| 数据 / 契约 | 无 DB；台账可记降级/风险；specs 仍禁路径 |
| 运维 / 部署 | clone 后 ensure + init；副本 revision 同步 |
| 风险 | 见 requirements-decomposition §4 |

## 5. Source Items

- `X1`：会话调研 + Phase 0 决策（workpad）
- `X2`：`prd-input.md` / `requirements-decomposition.md` BP1–BP8

## 6. Explicit Non-Goals

- 不 vendor CodeGraph 引擎源码；不以全局安装为唯一故事
- 不新造 fatal 门禁 id；G2 对证据仅 advisory
- 不改 Phase 3/4 主路径；不把图谱当 workpad 状态源
- 不提交全量 `.codegraph` 图库为源真相；不把 explore dump 当完成
- 不引入第二套图谱产品作为本 change 交付
- 不做「是否应触发」的 fatal 机判（仅规程 + advisory）

## 7. 需求对抗清单（Phase 0 出口 · 已确认）

| # | 维度 | 问题 | 处置 |
|---|------|------|------|
| 1 | 隐含假设 | 需 Node/npx bootstrap | 接受假设；无 Node → blocked |
| 2 | 边界 | 纯规则措辞是否建图 | N/A（三触发外） |
| 3 | 可测验收 | V1 不做 fatal 机判证据 | 接受假设；G2 advisory |
| 4 | 歧义 | 公共接口含纯私有 helper？ | 否；仅 seam/模块边界/对外公共接口 |
| 5 | NFR | 大仓 init 慢 | blocked 等人；禁默认全量 index |
