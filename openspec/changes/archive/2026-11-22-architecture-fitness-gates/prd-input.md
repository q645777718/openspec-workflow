# PRD Input: architecture-fitness-gates（Change B）

**来源**: 用户 `/sdd` 串行 A→B→C 定稿 brief；A 已归档；本轮启动 B。  
**决策口径**: 用户指示「进入 b，按照推荐开发」⇒ Phase 0 默认采纳主 Agent 推荐项，并在台账标注「用户接受推荐」。

## 目标
架构不只是 design 里的文字：高优先级 QAS 有可执行 fitness check；Seam 变更必须有 CodeGraph 或兜底工具的影响面证据；ADR 可解析且有一致性检查。

## 产物与模板
- 新增 `templates/architecture-fitness.md`（四节：架构约束 / QAS fitness / Seam 影响面 / ADR 一致性）
- 改 `templates/design.md` §2：高优 QAS fitness = 命令+阈值/断言，禁止「人工对照」
- 改 `templates/design.md` §4：Seams 指向 architecture-fitness 证据
- 改 `templates/review-report.md`：Architecture & Risk 轴必须引用 architecture-fitness；无则 N/A+理由

## 校验器
- 新增 `check_architecture_fitness`（存在性、命令/阈值/证据、Seam CodeGraph|兜底、N/A 理由、ADR 可解析+Consequences/Revisit）
- 保留 `check_architecture` 候选方案；新增「难回退决策必须有 ADR」advisory/strict
- 默认 advisory；`--strict` 升 FAIL（与 A 同模式）

## 接线
- SUBCOMMANDS / ALL_CHECKS / BUSINESS_SEGMENT + `architecture-fitness`
- WORKFLOW Phase 1 ①′、Phase 2 检查项、命令表
- AGENTS 结构影响面：CodeGraph 强制；不可用则通用命令兜底并记录
- config.yaml：G2 + `architecture-fitness.md`；G3 + `evidence/architecture/**`
- selftest 正负样本

## 硬约束（继承）
- Python 标准库 only
- 新语义门禁先 advisory
- 未授权不改用户作用域运行时副本
- WIP=1；完成后停下再开 C

## 验收
- Seam 无影响面证据：strict 阻断；非 strict ADVISORY
- CodeGraph 不可用但兜底有输出：允许通过
- 高优 QAS 只写「人工检查」：strict FAIL
