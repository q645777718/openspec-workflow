# Assumptions: codebase-aware-workflow-orchestration

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 冻结六阶段的职责优先于指令 §十七 的 Phase 2/4 表述；指令活动映射到现有阶段 | AGENTS.md 阶段权威 + 指令“不得重定义六阶段” | 若以指令为准则需重定义阶段与门禁 | Q1 用户裁决 | product-manager | open | 本 change |
| A2 | 允许在目标仓自动 `codegraph init` 写索引，前提是用户显式授权并落盘 | 指令 §6.2 要求自动加载 | 不允许则保持 blocked 并记录降级 | Q2 用户裁决 | engineering-software-architect | open | 本 change |
| A3 | CB01–CB15 与原始 CodeGraph 指令正文可取得，且与既有冻结契约一致 | 指令引用其存在 | 缺原文则范围闭包与验收均不成立 | 已取得全文并落盘（evidence/source/codegraph-directive.md） | product-manager | validated | 本 change |
| A4 | 真实宿主验收只对实际安装的宿主执行，其余标 NOT_EVALUATED | 本机仅 ZCode | 伪造会违反证据诚实 | Q4 用户列出环境 | testing-integration | open | 本 change |
| A5 | 需求基线可复用现有 Decision Store（L3、hash-bound、要求 response 证据） | decision/gate.py 已实现 hash/trust/identity 校验 | 需另建存储与校验 | Phase 1 设计评审 | engineering-software-architect | open | 本 change |
| A6 | 新增判据先以 advisory 落地，积累正反样本后再升 fatal | 既有 ADVISORY_CHECKS 机制 | 过早 fatal 会阻断存量 change | 负样本 + QC 评审 | project-manager-senior | open | 本 change |
| A7 | 新 G0 强制只作用于新 change；存量 3 个活动 change 记录 grandfather 例外 | 不推倒重来 | 存量 change 会被误判 drift | Q5 用户裁决 | agents-orchestrator | open | 本 change |
| A8 | `--codegraph` 可选开关可改为默认开启，但必须保留显式降级出口 | 指令 §6.2 与 AGENTS.md 降级条款 | 无降级会静默失败 | 负样本 | engineering-software-architect | open | 本 change |
| A9 | 目标项目无 git 时 worktree 隔离不适用，需显式 N/A | 现有 Worktree 依赖 git | 无 git 项目无法隔离 | 设计评审 | engineering-backend-architect | open | 本 change |
| A10 | 现有 token/字符预算近似可用于访谈与项目知识注入 | context_governance budgets | 预算失真 | 预算测试 | engineering-backend-architect | open | 本 change |
| A11 | 三个存量活动 change 不回炉重跑（除非其产物被本 change 改动） | 不推倒重来 | 重复劳动/状态混乱 | restore/reconcile 测试 | agents-orchestrator | open | 本 change |
| A12 | 需求对抗仍由独立 subagent 执行，Maker≠Checker 不变 | AGENTS.md 铁律 2 | 自查自签 | 独立执行证据 | project-manager-senior | open | 本 change |
