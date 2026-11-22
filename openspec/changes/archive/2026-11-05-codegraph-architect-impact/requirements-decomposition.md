# 需求拆解文档: codegraph-architect-impact

**需求源模式**: B（会话归档：`prd-input.md`）  
**知识库索引**: `CONTEXT.md` + `openspec/specs/` + `docs/adr/` + `docs/glossary.md` + `AGENTS.md` / `WORKFLOW.md` + 会话调研结论

> Phase 0 出口强制产物。缺本文件不得进入 Phase 1。

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 |
|----|--------|------|--------|
| BP1 | 结构影响面证据义务 | 命中强制触发时，Phase 1 / 架构体检加深须用 CodeGraph 产出可复跑影响面证据，并写入 design（及 proposal 引用） | P0 |
| BP2 | 触发谓词 | 三触发：Seam/模块边界/公共接口；跨 seam/新基础设施/跨进程；架构体检加深 brief。否则 N/A + 理由 | P0 |
| BP3 | 迁移契约 | 本仓 ensure 脚本钉死 semver + openspec-init 默认生成目标项目 MCP 模板；目标仓 `codegraph init`；不 vendor 引擎源码 | P0 |
| BP4 | 索引新鲜度 | init 全量一次；日常增量 auto-sync；禁止 Phase 1 默认全量 `index`；explore 前可用 status/sync | P0 |
| BP5 | 不可用出口 | 分级：preflight/blocked / CLI 降级 / 拒装则假设+遗留风险；禁止静默跳过或伪造成已评估 | P0 |
| BP6 | G2 advisory 核对 | 质检检查证据节存在或合法 N/A/blocked/降级声明；不新造 fatal 门禁 id | P1 |
| BP7 | 专家与配置挂载 | architect 边界 + config.skills（design/independent）+ AGENTS 决策 + WORKFLOW 步骤 + 模板证据节 | P0 |
| BP8 | 规则变更副本同步 | 本 change 为规则变更类；DoD 含运行时副本同步（未授权则降级声明） | P1 |

## 2. 接口清单

| 接口 | 生产者 | 消费者 | 备注 |
|------|--------|--------|------|
| CodeGraph MCP `codegraph_explore`（及 CLI 等价） | 钉死版本的 CodeGraph 运行时 | `engineering-software-architect`（及架构体检加深 brief） | 优先 MCP；CLI 降级 |
| `scripts/ensure-codegraph`（名称以实现为准） | 本仓库 / openspec-init | 人/主 Agent bootstrap | 钉死 `@colbymchenry/codegraph@<semver>` |
| 项目级 `.cursor/mcp.json` 模板 | openspec-init / 模板 | Cursor | `--path ${workspaceFolder}` |
| design「结构影响面证据」节 | architect | G2 质检、后续实现/审查读者 | 路径可进 design；禁进 specs |
| workpad 进度/风险记录 | 派发专家 / 主 Agent | 下游阶段 | 图谱非状态源 |

## 3. 业务约束

- specs **禁止**文件路径与代码片段（既有硬边界不变）
- 图谱 **不是** workpad 状态源
- 不引入第二套图谱产品；不改 Phase 3/4 主路径
- 索引对象 = **目标业务仓**；规则仓自身纯文档 change 通常 N/A
- 钉版本在 Phase 3 实现时锁定 npm 稳定 semver，禁止以 `@latest` 为唯一口径
- G2 对证据为 **advisory**（必须记录，不因缺图单独 fatal）

## 4. 风险点

| 风险 | 影响 | 缓解 |
|------|------|------|
| 同事/CI 未 bootstrap | 架构票 blocked 或无证据 | ensure 脚本 + init 默认接线 + 三段式 brief |
| MCP 与 CLI 版本漂移 | 证据不可复现 | 同一钉死 semver；mcp 模板指向同一入口 |
| 脏工作区索引滞后 | 影响面过期 | status/sync；禁止默认全量 index |
| 证据堆路径进 specs | 违反 SPEC 边界 | 模板与专家边界明示；G2 既有「spec 无路径」fatal |
| 用户拒装图谱 | 架构决策缺结构证据 | 显式假设 + 遗留风险；禁止伪造成已评估 |

## 5. Non-Goals

- 不 vendor CodeGraph 引擎源码；不以全局安装为唯一故事
- 不新造 fatal 门禁 id；不改 Phase 3/4 主路径
- 不把图谱当状态源；不提交全量 `.codegraph` 图库为源真相
- 不把 explore dump 当完成；不引入 Graphify 等第二套产品作为本 change 交付
