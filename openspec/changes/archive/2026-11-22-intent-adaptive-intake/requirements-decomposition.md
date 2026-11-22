# 需求拆解：intent-adaptive-intake

**需求源模式**: B（`prd-input.md` · 本会话）  
**知识库**: `AGENTS.md` 门禁分级 · `WORKFLOW.md` 命令表 · `openspec/config.yaml` · `scripts/verify.py` · `templates/clarify.md`  
**状态**: G0 共同理解成立（用户定稿三 change 串行；本拆解仅 Change A）

## 1. 业务点拆解

| ID | 业务点 | 说明 | 优先级 | REQ |
|----|--------|------|--------|-----|
| BP1 | 需求画像 | clarify §0 字段与合法枚举；网格适用性 | P0 | REQ-PROFILE |
| BP2 | REQ 编号条目 | §1′ 至少一行；来源/验收信号合法 | P0 | REQ-PROFILE |
| BP3 | 类型驱动必答维 | surfaces/type → 维度不得 Missing 无处置 | P0 | REQ-PROFILE |
| BP4 | G2 追溯 | requirement-trace：设计/任务/AS | P0 | REQ-TRACE |
| BP5 | G3 追溯 | evidence/requirement-trace：测试/证据 | P0 | REQ-TRACE |
| BP6 | 校验接线 | intake/trace 入 ALL_CHECKS/命令表/AGENTS/config | P0 | REQ-WIRE |
| BP7 | advisory/`--strict` | 默认不误伤；strict 升 FAIL | P0 | REQ-WIRE |
| BP8 | A-T00 | 报告字段可解析 + seed 进度=1 | P0 | REQ-AT00 |
| BP9 | 样例与自证 | order-export + selftest | P1 | REQ-EXAMPLE |

## 2. 跨能力业务交互

| ID | WHEN | THEN | 源能力 | 目标能力 | 失败策略 | 关联 REQ |
|----|------|------|--------|----------|----------|----------|
| IX1 | Phase 0 写出 clarify 需求画像与 REQ | intake 能机械核对枚举与必答维 | 需求对齐 | 校验摄入 | advisory / `--strict` FAIL | REQ-PROFILE |
| IX2 | Phase 1/2 声明 REQ 并写 AS 映射 | G2 trace 覆盖全部 REQ 且 AS 非孤儿 | 规约设计 | 追溯核对 | advisory / strict | REQ-TRACE |
| IX3 | Phase 3 更新测试与证据 | 只改 evidence/requirement-trace，不改 G2 根文件 | 实现取证 | G3 核验绑定 | drift 防护（分文件） | REQ-TRACE |
| IX4 | 主 Agent / CI 查命令表跑校验 | `intake`/`trace` 可达且属 BUSINESS_SEGMENT | 判据可达性 | 业务门禁结论 | 缺入口=接线缺陷 | REQ-WIRE |
| IX5 | selftest 跑量具 | A-T00 与 soft/strict intake 夹具成立 | 量具自证 | 报告/进度脚手架 | selftest 红 | REQ-AT00 |

- [ ] 无跨能力联动 —— **不适用**（上表 IX1–IX5 已成文）

**需求对抗探针**：画像 / 追溯 / 接线 三能力并列是否缺 WHEN→THEN？→ IX1–IX5 关闭。

## 3. 接口清单

| 接口 | 生产者 | 消费者 | 备注 |
|------|--------|--------|------|
| `verify.py intake` | 校验器 | 主 Agent / CI / Phase 2 检查项 | advisory |
| `verify.py trace` | 校验器 | 同上 | G2/G3 双路径 |
| `clarify.md` §0/§1′/§2 | product-manager | intake | 模板形状 |
| `requirement-trace.md` | 架构师 / 实现者 | trace / G2·G3 | 分文件 |
| AGENTS advisory 表 | 规则文档 | 路由决策 | intake/trace 两类 |
| WORKFLOW 命令表 | 执行文档 | 判据可达性 | 两行 |

## 4. 业务约束

- 规则变更类：DoD 含运行时副本同步条；未授权 ⇒ advisory 降级 + 死文档风险
- 不削弱 G2 fatal / Maker≠Checker / 可证伪
- WIP=1；B/C 不得并行开做
- 仅 Python stdlib

## 5. 风险点

| 风险 | 影响 | 缓解 |
|------|------|------|
| 旧 change 缺画像 | 噪声/误伤 | 默认 advisory |
| 同文件 G2/G3 | drift | 分文件 + config 注释 |
| 命令表漏接 | 判据不可达 | commands 检查 + T03 |
| 假 pass / 未复算哈希 | 门禁不成立 | 冻结产物后复算；FAIL≠0 不得写 pass |

## 6. Non-Goals

1. 不升 intake/trace 为 fatal gate-id  
2. 不实现 Change B/C  
3. 不引入第三方依赖  
4. 未授权不同步运行时副本  
5. 不重钉与本能力无关的其它检查语义  

## 7. 业务落地映射

| ID | 业务结果 | 方案机制 | VM/样本映射 |
|----|----------|----------|-------------|
| BL1 | 画像与 REQ 可核对 | check_intake + 模板 | G-IA-R1-1 / B-IA-R1-1 |
| BL2 | REQ 全链路可追溯 | check_trace + 双落点 | G-IA-R2-1 / B-IA-R2-1 |
| BL3 | 接线可发现可执行 | 命令表 + ALL_CHECKS + AGENTS | G-IA-R3-1 / B-IA-R3-1 |
| BL4 | 报告字段脚手架稳 | A-T00 selftest | G-IA-R4-1 / B-IA-R4-1 |
| BL5 | 样例可复制 | order-export + 好样本夹具 | G-IA-R5-1 |

## 8. 需求对抗清单（≥5）

| ID | 对抗问题 | 处置 |
|----|----------|------|
| AA1 | 默认 advisory 是否等于「永不执行」？ | **改需求澄清**：必须执行并记录；仅不阻断；命令表+Phase 检查项双入口 |
| AA2 | brownfield 是否额外必答维？ | **接受**：CC_SURFACE_DIM_REQ["brownfield"] 扩展约束与完成信号 |
| AA3 | 孤儿 AS 是否应 fatal？ | **接受假设**：走 trace advisory；`--strict` 升 FAIL |
| AA4 | 无 clarify 时 SKIP 是否假绿？ | **接受**：环境类 SKIP 保留；汇总不计通过（既有三分计） |
| AA5 | 是否应用构成深度整表 N/A？ | **否**：引入可执行检查语义 ⇒ 逐层填表（见 constituent-depth） |
| AA6 | 三 change 是否可并行？ | **入 Non-Goals**：WIP=1 串行 |

## 9. Phase 0 决策摘要

| ID | 结论 | 标注 |
|----|------|------|
| Q1 | advisory + `--strict` | **用户明确选择** |
| Q2 | G2/G3 分文件 | **用户明确选择** |
| Q3 | 变更面=API | **用户明确选择** |
| Q4 | 副本未授权降级 | **用户明确选择** |
| Q5 | 独立 T00 | **用户明确选择** |
