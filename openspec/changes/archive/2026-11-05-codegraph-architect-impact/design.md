# Design: codegraph-architect-impact

**Change**: `codegraph-architect-impact`  
**范围权威**: `proposal.md` + Phase 0 workpad + `requirements-decomposition.md`  
**前置假设**: npm 可拉取钉死版本的 `@colbymchenry/codegraph`；Cursor 可读项目级 MCP；用户稍后授权运行时副本同步（未授权则 DoD 降级）

> 用户授权「一路执行」：S1–S5 按 Phase 0 已确认范围视为 human-ok；带 stale 不得进 G2。

## 0. 填写顺序

| 步 | 填充章节 | 人工确认焦点 | 状态 |
|----|----------|--------------|------|
| S1 | §1 + Non-Goals | 范围 | **human-ok**（全流程授权） |
| S2 | §4 Seams + §7 | 边界 | **human-ok** |
| S3 | §2 QAS + §3 + §5 | 难回退 | **human-ok** |
| S4 | §6 + §10 + §12 + §14 | 闭环 | **human-ok** |
| S5 | AS + contract + spec | 可测性 | **human-ok** |

## 1. Architecture Overview

本 change 改 **openspec-workflow 规则集 + 工具链契约**，不是业务应用。主 Agent 在 Phase 1 / 架构体检加深前，按三触发决定是否要求 architect 通过 CodeGraph（钉死版本 CLI/MCP）产出结构影响面证据，写入 design 固定节。

```text
[三触发?] --否--> [N/A + 理由]
    |
   是
    v
[ensure / status] --缺--> [blocked 三段式]
    |
   ok
    v
[codegraph explore] --> [design 证据节] --> [proposal 引用]
    |
    +--> [G2 advisory 核对节存在或合法出口]
```

**本 change 自身的结构影响面证据**：本仓为规则/文档为主，无业务代码 seam 强制 → **N/A + 理由**（三触发不命中产品代码边界；交付的是规程本身）。W0 验证工具链可跑通即可。

## 2. Architecture Drivers / Quality Attribute Scenarios

| QAS | 刺激 | 期望响应 | 度量 | 架构机制 | fitness check |
|-----|------|----------|------|----------|---------------|
| QAS-1 证据可复跑 | 命中三触发的架构 change | design 含命令+输出摘要或合法 blocked/降级 | 证据节字段齐全 | 结构影响面证据纪律 | 检索 design 模板节；场景走读 |
| QAS-2 可迁移 | 新机器 clone | ensure 钉版本 + mcp 模板 + init 可复述 | 脚本与 pin 文件存在；mcp 含钉死版本 | CodeGraph 迁移契约 | `ensure-codegraph.sh --check`；模板检索 |
| QAS-3 索引增量默认 | 日常改代码 | 不默认全量 index | WORKFLOW 禁默认全量句 | CodeGraph 索引同步 | 检索 WORKFLOW 增量/禁止句 |
| QAS-4 静默跳过不可 | 拒装或未 init | blocked 或显式风险，不得伪造成已评估 | 台账有出口记录 | 分级不可用出口 | 场景剧本；G2 advisory |

## 3. Candidate Options and Trade-offs

见 `proposal.md` §3；采纳 A。

## 4. Seams

| Seam | 位置 | Interface 要点 | 删除测试 |
|------|------|----------------|----------|
| S-TriggerPolicy | AGENTS/WORKFLOW 三触发 ↔ architect 派发 | 三触发定义；N/A 理由；不可用分级出口 | 删除后影响面义务不可审计 |
| S-EvidenceShape | design/proposal 模板证据节 ↔ G2 advisory | 触发?/查询/命令/摘要/设计含义；路径禁进 specs | 删除节后 G2 无法核对「有栏」 |
| S-ToolChain | ensure 脚本 + pin + mcp 模板 ↔ 运行时 CodeGraph | 钉死 semver；`--check`；init/sync 纪律 | 删除后迁移契约不可复述 |
| S-SkillBridge | `codegraph-impact` 技能 ↔ agent 行为 | 何时调用、CLI/MCP 优先序、禁 grep 替代结构问 | 删除后 preflight/挂载断裂 |

## 5. Decision Records

| 决策 | 候选 | 裁决 | 理由 | ADR |
|------|------|------|------|-----|
| D1 打包形态 | A/B/C/D | A 钉版本 bootstrap | Phase 0 | — |
| D2 挂载点 | 双挂载 vs 仅体检 | Phase 1 + 架构体检 | Phase 0 | — |
| D3 G2 分级 | advisory vs fatal | advisory | 对抗 #3；不可复算不设 fatal | — |
| D4 技能形态 | 薄技能进清单 vs 仅外部 | 薄技能 `codegraph-impact` 进清单并改计数 | 可 preflight；不 vendor 上游 skill 正文 | — |

## 6. Failure Modes and Blast Radius

| 失败模式 | 触发条件 | 影响范围 | 检测信号 | 缓解 / 补偿 |
|----------|----------|----------|----------|-------------|
| 未 bootstrap | CLI 缺失 | 架构票 blocked | ensure --check FAIL | 三段式装 ensure |
| 未 init | 无 `.codegraph` | blocked | codegraph status | 人跑 init |
| MCP 挂 | Cursor MCP error | CLI 降级 | 台账记降级 | CLI explore |
| 拒装 | 用户拒绝 | 无结构证据 | 遗留风险 | 禁止伪造成已评估 |
| 默认全量 index | 规程误写 | 耗时/噪音 | 文档检索 | 明确禁止句 |
| 路径进 specs | 违反 SPEC | G2 fatal（既有） | verify/specs 纪律 | 模板明示 |
| 副本未同步 | 规则已改 | 运行时死文档 | verify revision | DoD；未授权降级 |

### 结构影响面证据（CodeGraph）

| 字段 | 值 |
|------|-----|
| 触发？ | **N/A** — 本 change 交付规则/工具链，不修改目标业务仓的 Seam/公共接口实现；三触发不命中产品代码 |
| 查询 | — |
| 命令 | — |
| 摘要 | — |
| 对设计的含义 | W0 验证 ensure/init/explore 可运行即可，不替代产品架构影响面评估 |

## 7. API / Contract Changes

**跨端契约适用？** 否。N/A：无 FE·BE/HTTP·MQ 对外接口；契约面为规则文档、模板、CLI 脚本与 MCP JSON 模板。

## 8. Data Model Changes

**持久化适用？** 否。N/A：无数据库；`.codegraph/` 为本地可再生索引，不入库为源真相。

## 9. Migration Strategy

1. 合并规则与模板 → ensure + pin + mcp 模板入仓  
2. 更新技能计数与 config  
3. 授权后同步运行时副本 revision  
4. 目标项目：openspec-init/文档指引 → ensure → init  

## 10. Walking Skeleton / Viability Spike (W0)

| 字段 | 值 |
|------|-----|
| 待验证假设 | 钉死版本可安装；`ensure --check` 可判定；本仓可 init 并 explore |
| 最薄路径 | pin 文件 → ensure --check → codegraph init（本仓或 fixture）→ explore 一句 → 输出入 evidence |
| 退出判据 | 命令+输出；失败回改脚本/文档 |
| 失败路由 | Phase 1 改 S-ToolChain |
| 票号 | W0 |

## 11. Evolution / Revisit Triggers

| 决策 | 复评触发条件 | 复评动作 |
|------|--------------|----------|
| D3 advisory | 「证据节缺失」反复漏检 | 考虑校验器机判节存在 → 可晋升 fatal |
| D1 npm pin | 官方发布破坏性变更 | 升 pin；更新 ensure |
| 第二图谱 | 文档/PDF 入图成为刚需 | 另开 change 评估 Graphify |

## 12. Landing Order

1. W0 工具链骨架  
2. 规则/WORKFLOW/AGENTS/glossary 对齐  
3. 模板 + architect 边界 + 薄技能 + config  
4. G2 advisory 句 + 场景  
5. 副本同步或降级声明  
6. 闭环门闩  

## 13. 质量属性覆盖自查

- [x] QAS 有 fitness
- [x] 双候选与否决
- [x] 失败模式
- [x] W0 有
- [x] §0 human-ok
- [x] §14 有

## 14. 主路径逻辑流（逐步）

1. 派发 Phase 1 / 体检加深前：判三触发  
2. 否 → N/A；是 → ensure/status  
3. 缺工具/索引 → blocked；MCP 挂 → CLI  
4. explore → 填证据节 → 翻译模块级影响  
5. G2 advisory 核对节或合法出口  
