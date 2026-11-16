# 需求拆解：implementation-depth-adjudication

**需求源模式**: B（本会话归档 → `prd-input.md`）  
**知识库**: `CONTEXT.md` · `docs/glossary.md` · `acceptance-coverage-completeness` · `gate-quality` · `test-quality` · DEEPENING（codebase-design）  
**状态**: Phase 0 对齐完成待用户确认共同理解

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 |
|----|--------|------|--------|
| BP1 | 构成深度表 | Phase 1 架构师主笔 `constituent-depth.md`；design 固定节摘要+链接（权威=独立文件） | P0 · G2 |
| BP2 | 深度取值 | 每层 `deep \| shallow \| N/A+触发`；`shallow` 必须含 `upgrade:`；缺则 G2 不通过 | P0 · G2 |
| BP3 | 种子层 | 模板种子层（对外契约、领域/业务逻辑、持久化、身份/立场（LLM 角色时）、可观测/运维、评价/样本）；可增列；种子不适用须逐行 N/A+理由，不得删行装看不见 | P0 · G2 |
| BP4 | deep↔验收 | 每条 `deep` 映射 ≥1 个 VM 行 ID 或 DoD 条 | P0 · G2 fatal |
| BP5 | G3 空心形状 | `deep` 行声明证据落点；`verify.py` 形状核对（存在/非空/禁纯占位）；不做全仓语义 AST 扫 | P0 · G3 |
| BP6 | 整表 N/A | 仅纯文档/措辞/词汇表同步，或仅改门禁接线且不引入新可执行行为/产物语义；须理由+触发条件 | P0 |
| BP7 | 对抗漏层 | 并入 `acceptance-attack-list`；关闭纪律沿用完备度 | P0 · G2 |
| BP8 | 与 DEEPENING 正交 | 架构加深不并进本表 fatal；可选链接行 | P0 · Non-Goal 联动 |

## 2. 跨能力业务交互

| ID | WHEN | THEN | 源能力 | 目标能力 | 失败策略 |
|----|------|------|--------|----------|----------|
| IX1 | 活动 change 未整表 N/A，且缺合格构成深度表 | G2 不得 pass | 构成深度裁决 | 门禁质检（G2） | fatal 阻断 |
| IX2 | 某构成层标 `deep` | G2 要求 VM/DoD 映射；G3 要求证据落点形状核对通过 | 构成深度裁决 | G2 + G3 | fatal 阻断 |
| IX3 | 对抗者提出漏层/错标 shallow 且标 high | 须补表或回写上游后才能关攻击项 | 验收完备度（对抗） | 构成深度表 / 规约 | 沿用完备度关闭 |
| IX4 | 构成深度表 vs DEEPENING | **刻意不联动**（正交） | 构成深度裁决 | 架构加深 | 写入 Non-Goals |

> 需求对抗探针：是否存在两能力并列却无 WHEN→THEN？→ 上表已覆盖；禁止用「接口清单有两行」冒充。

## 3. 接口 / 产物清单（规则层）

| 产物 | 产出者 | 消费者 | 门禁 |
|------|--------|--------|------|
| `constituent-depth.md` | `engineering-software-architect` | G2、G3、对抗、实现 | G2 fatal（或合法整表 N/A） |
| design 深度摘要节 | 同上 | 人读 | 须链接权威文件 |
| 验收攻击清单（增深度类） | `testing-acceptance-adversary` | 架构师关闭、G2 | 既有完备度 fatal |
| `verify.py` 深度/空心子命令 | 本 change 实现 | G2/G3 机械入口 | 可复跑 |

## 4. 业务约束

- 不新增流水线阶段（仍 6）
- 不新增专家；不换 Spec Kit / 蜂群底座
- 不装人设 prompt 库作为门禁
- 不对历史 change 追溯强制
- 与 `DEEPENING` / `acceptance-coverage-completeness` / `test-quality` **正交分轴**

## 5. 风险点

| 风险 | 缓解 |
|------|------|
| 整表 N/A 被滥用 | 适用条件写死 + 理由 + 触发条件；G2 形状核对 |
| 种子层删行装看不见 | 禁止删种子行；不适用必须 N/A+理由 |
| 空心检测误报 | V1 仅证据落点形状，不做 AST |
| 与 DEEPENING 混名 | Q6 正交 + IX4 刻意不联动 |
| 表变成形式主义 | deep 强制 VM/DoD；shallow 强制 upgrade |

## 6. Non-Goals

① 不新增阶段 ② 不换 Spec Kit/蜂群底座 ③ 不装人设库当门禁 ④ 不追溯历史 change ⑤ 不做全仓语义/AST 空心扫 ⑥ 不把 DEEPENING 并进本表 fatal ⑦ 不新增专家

## 7. 决策标注摘要

| Q | 选择 | 类型 |
|---|------|------|
| Q1 V1 范围 | A 表+G2+G3 形状 | 用户明确选择 |
| Q2 主笔 | A 架构师；对抗可攻 | 用户明确选择 |
| Q3 落点 | C 独立文件权威 + design 链接 | 用户明确选择 |
| Q4 层枚举 | A 种子+可增列 | 用户明确选择 |
| Q5 整表 N/A | A 有条件合法出口 | 用户明确选择 |
| Q6 vs DEEPENING | A 正交 | 用户明确选择 |
| Q7 G3 空心 | A 证据形状核对 | 用户明确选择 |
| Q8 shallow | A 必须 upgrade: | 用户明确选择 |
| Q9 对抗通道 | A 并入攻击清单 | 用户明确选择 |
| Q10 deep↔VM | A 强制映射 | 用户明确选择 |
| Q11 种子权威 | A 模板种子+N/A 纪律 | 用户明确选择 |
| Q12 跨能力 IX | A 四条全采纳 | 用户明确选择 |
