# PRD 输入归档（需求源模式 B）

**Change**: `codegraph-architect-impact`  
**日期**: 2026-11-05  
**来源**: 本轮会话（调研 CodeGraph 技能 → SDD 可行性 → 接入形态/迁移性/增量更新对齐）

## 问题

流水线已要求在 `proposal` Impact Analysis、`design` Blast Radius 等栏填写影响面，但 Phase 1 / 架构体检**没有强制、也没有工具**用可复跑的调用/依赖图支撑这些栏 → 「有栏无证据」。

## 期望结果

架构师在做架构改动（及架构体检加深）时，能基于 CodeGraph 看清修改某点的影响面，并把可复跑证据写入设计产物；换机器/同事 clone 后按仓库契约可复现（非依赖某人本机全局安装）。

## 已对齐方向（会话结论，待 Phase 0 决策标注）

1. 引擎：上游 colbymchenry/CodeGraph（不引入第二套图谱产品）。
2. 挂载：Phase 1 + 架构体检独立流程；G2 对证据节做 advisory 核对。
3. 迁移：仓内钉死版本 + clone 后 bootstrap + 本地可再生 `.codegraph/`；不 vendor MCP/CLI 源码；不把全量图库当 git 源真相。
4. 同步：`init` 全量一次；日常增改代码为 watcher 增量 sync；全量 `index` 仅损坏/漂移/CI 干净基线。
5. 写入：路径/符号可进 design/workpad；specs 仍禁止文件路径与代码片段。
6. 触发：架构触及 / 跨 seam / 体检加深强制；纯措辞微调可 N/A + 理由。

## 明确不做（会话倾向）

- 不新造 fatal 门禁 id；不改 Phase 3/4 主路径。
- 不以「本机已全局安装」为唯一故事。
- 不把 explore 原始 dump 当完成——须翻译进设计决策。
