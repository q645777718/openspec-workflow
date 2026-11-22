# 需求拆解文档: human-readable-spec-layer

**需求源模式**: B（会话归档：`prd-input.md`）  
**知识库索引**: `CONTEXT.md` + `openspec/specs/` + `docs/glossary.md` + `AGENTS.md` / `WORKFLOW.md`

> Phase 0 出口强制产物。缺本文件（或等价成文拆解）不得进入 Phase 1。

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 |
|----|--------|------|--------|
| BP1 | 人读 brief | 每个新 change 在 Phase 1 产出 `human-brief.md`：问题→决策→不做→验收一句话→任务依赖概览，格式上人可基本扫读 | P0 |
| BP2 | 模板扫读节 | `proposal` / `design` / `tasks` 模板增加轻量开头扫读节（摘要/决策表/不做），源头不至于完全不可读 | P0 |
| BP3 | G2 形状门禁 | 新 change：`human-brief` 存在 + 必填节齐 → **fatal**；文笔质量不 fatal（最多 advisory） | P0 |
| BP4 | 规则落点 | WORKFLOW Phase 1/2、AGENTS 路由/分级、`verify.py` 形状核对；不新增斜杠技能 | P0 |

## 2. 跨能力业务交互（强制）

| ID | WHEN（源事件/条件） | THEN（目标动作） | 源能力 | 目标能力 | 失败策略 | 证据/备注 |
|----|---------------------|------------------|--------|----------|----------|----------|
| IX1 | Phase 1 设计/规约同轮出口 | 必须同时产出合格形状的 `human-brief.md` | 设计与规约 | 人读层 | 缺 brief 或缺必填节 → 不得宣称 Phase 1 齐套，G2 形状 FAIL | 架构师主写 |
| IX2 | Phase 2 方案质检执行 | 对 `human-brief` 做形状核对（fatal）；可读性文笔最多记 advisory | 方案质检 | 人读层 | 形状失败 → G2 return；文笔差不单独阻断 | verify + QC 清单 |
| IX3 | 作者撰写 Agent 向规约（`writing-for-agents`） | 不得省略或替代人读层；两层并存、权威仍在 spec/tasks | Agent 文档纪律 | 人读层 | 仅有 Agent 密文无 brief → G2 FAIL | 双受众 |

- [ ] 无跨能力联动 —— （不适用：上表已填）

## 3. 接口清单

| 接口 | 生产者 | 消费者 | 备注 |
|------|--------|--------|------|
| `human-brief.md` | `engineering-software-architect`（Phase 1） | 人类审阅者；Phase 2 QC；Phase 5 归档可见 | 派生人读视图，非行为权威 |
| 模板扫读节 | 规则集模板维护 | Phase 1 作者填写 | proposal/design/tasks |
| `verify.py` 子命令/扩展 | 本 change 实现 | Phase 2 / 本地复跑 | 形状核对 |

## 4. 业务约束

- 仅规则生效后的**新 change**；旧归档不追溯
- Markdown only
- 不新增斜杠技能；技能口径 32 不变（除非另 change）
- 不削弱既有 G2 fatal 七项+完备度项；本项为**增列**形状核对
- `human-brief` **不得**含文件路径与代码片段（与规约纪律一致）或按模板显式允许的极短命令名——Phase 1 设计时钉死（推荐：与 spec 相同禁路径）

## 5. 风险点

| 风险 | 影响 | 缓解 |
|------|------|------|
| brief 变成第二份墙文 | 痛点复现 | 模板强制短节 + Glance 上限（如摘要 ≤5 行）进形状核对 |
| 与 writing-for-agents 冲突 | 作者不知写哪层 | AGENTS/WORKFLOW 显式双受众；brief ≠ 权威 |
| 形状核对过严误伤 | 合法 brief 被挡 | 必填节枚举清晰；文笔不进 fatal |

## 6. Non-Goals

- HTML / spec-to-readable-html
- 追溯归档
- 替换 spec/tasks 权威
- 改写 writing-for-agents 为人读技能
- 主观「写得好不好」作为 fatal
