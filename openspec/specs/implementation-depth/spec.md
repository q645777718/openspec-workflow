---
capability: implementation-depth
change: implementation-depth-adjudication
status: synced
---

# 规约：implementation-depth（构成深度裁决）

> 只描述行为与契约，不出现文件路径与代码片段。资产用角色名。术语见词汇表。
> 与 `DEEPENING`（模块接口加深）正交；与 `acceptance-coverage-completeness`（样本完备）正交。

## Requirements

### R1 构成深度表强制或合法整表 N/A

活动 change 在进入方案质检前**必须**具备合格构成深度表，或合法整表 N/A（理由 + 触发条件；适用范围仅：纯文档/措辞/词汇表同步，或仅改门禁接线且不引入新可执行行为/产物语义）。**禁止**静默缺表。

### R2 层取值与种子纪律

构成深度表**必须**含规则集模板定义的种子层行（不得删行）；每层深度取值域为 `deep` / `shallow` / `N/A`；`shallow` **必须**含升级触发；种子不适用**必须** `N/A` + 理由。允许在种子之后增列自定义层。

### R3 deep 映射验收

每条 `deep` 层**必须**映射至少一条 Validation Matrix 行标识或 Definition of Done 条目；缺映射 ⇒ 构成深度不成立。

### R4 空心形状核对

对每条 `deep` 层**必须**声明证据落点；校验器**必须**拒绝以纯占位词作为唯一证据。本 capability **不**要求全仓语义读码或语法树空心扫描。

### R5 Phase 2 接线

门禁质检清单**必须**增列构成深度相关 fatal 项（表或合法 N/A；种子与取值纪律；deep 映射；shallow 升级触发）。定义细节见本规约；清单正文落执行文档/规则文档接线，不在此复制操作步骤。

### R6 Phase 3 出口接线

阶段三出口**必须**对 `deep` 层证据落点执行形状核对（可复跑校验器）；失败不得宣称该阶段通过。

### R7 对抗漏层通道

验收对抗者**必须**可将漏层/错标 shallow 写入缺口攻击清单；关闭纪律沿用验收完备度（高严重须补表或回写上游）。

### R8 与模块加深正交

**禁止**要求用模块加深报告替代构成深度表；**禁止**把模块加深裁决并入本表的 fatal 成立条件。允许表内可选链接行指向设计中的加深讨论。

### R9 规则变更运行时副本

若本 capability 所在 change 改动规则层，Definition of Done **必须**含「运行时副本已同步，且其派生标记的 revision 已更新」条（未授权则按规则层降级为 advisory 并登记遗留风险）。

## Acceptance Criteria

- **AC1**：缺表且非合法整表 N/A ⇒ 质检不得通过。
- **AC2**：删种子行或 shallow 无升级触发或 deep 无映射 ⇒ 质检不得通过。
- **AC3**：deep 唯一证据为占位词 ⇒ 形状核对失败。
- **AC4**：校验器子命令已接进命令表与阶段检查项。
- **AC5**：词汇表含构成深度相关机制术语且各含反例。
- **AC6**：Non-Goals 成立（无新阶段、无新专家、无 AST 强制、不追溯、不与模块加深合并 fatal）。

## Test Strategy

1. 机械：活动 change 表形状 / 整表 N/A 三件套 / 种子行 / deep·shallow 字段。
2. 接线：命令表 ↔ 子命令；Phase 2/3 检查项关键词。
3. 双向样本见下。

### 双向样本（good / bad）

- **G-IDA-R1-1**：有合格表或合法整表 N/A → 通过。
- **B-IDA-R1-1**：缺表且未整表 N/A → 不通过。
- **G-IDA-R2-1**：种子齐；shallow 含 upgrade → 通过。
- **B-IDA-R2-1**：删一种子行或 shallow 无 upgrade → 不通过。
- **G-IDA-R3-1**：deep 行含 VM 或 DoD 映射 → 通过。
- **B-IDA-R3-1**：deep 无映射 → 不通过。
- **G-IDA-R4-1**：deep 证据为非占位落点 → 通过。
- **B-IDA-R4-1**：证据仅为 TODO/TBD/占位 → 不通过。
- **G-IDA-R5-1**：Phase 2/规则文档含构成深度 fatal 关键词 → 通过。
- **B-IDA-R5-1**：删去构成深度表核对项 → 不通过。
- **G-IDA-R6-1**：命令表含 constituent-depth 子命令行 → 通过。
- **B-IDA-R6-1**：有子命令无命令表行（或相反）→ 不通过。
- **G-IDA-R9-1**：至少一份 DoD 含运行时副本同步与 revision 更新条 → 通过。
- **B-IDA-R9-1**：规则变更类规约 DoD 删去该条 → 不通过。

**既有缺口登记**：无（本 capability 新建）。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|----------|--------|----------|----------|-----------------|------|
| IDA-R1-1 | 表或合法整表 N/A | 校验器 | 差集/条件满足 | Phase 2 | fatal |
| IDA-R2-1 | 种子与 shallow 纪律 | 校验器 | 种子在；shallow 有 upgrade | Phase 2 | fatal |
| IDA-R3-1 | deep 映射 | 校验器 | 每 deep 有映射 | Phase 2 | fatal |
| IDA-R4-1 | 证据形状 | 校验器 | 非纯占位 | Phase 3 | fatal |
| IDA-R5-1 | Phase 2 接线 | 文档/校验器 | 关键词存在 | Phase 2 | fatal |
| IDA-R6-1 | 命令表接线 | commands 核对 | 子命令↔表行 | Phase 3 | fatal |
| IDA-R7-1 | 对抗通道声明 | 文档核对 | 攻击清单可含深度类 | Phase 2 | advisory |
| IDA-R8-1 | 正交声明 | 文档核对 | 禁止替代句存在 | Phase 2 | advisory |
| IDA-R9-1 | 规则变更 DoD 含运行时副本同步条 | 文档核对 | 至少一份 DoD 含副本 revision 条 | Phase 2 | fatal |

## Definition of Done

- [x] 全部 fatal（IDA-R1-1…R6-1）通过
- [x] advisory（R7/R8）已记录结论
- [x] 双向样本可复造
- [x] 运行时副本已同步，且其派生标记的 revision 已更新
- [x] IDA-R9-1 覆盖（本条即运行时副本同步义务）
