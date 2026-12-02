# 决策触发点矩阵（20 类）

> 机器可读唯一落点：`templates/decision-matrix.json`。本表为可读副本，由脚本从该文件生成。

| 决策类型 | 标题 | 阶段 | 专家角色 | 默认等级 | 升级触发 | 为何需要人 |
|----------|------|------|----------|----------|----------|------------|
| implementation_detail | 普通代码实现细节 | 3,4 | engineering-frontend-developer,engineering-backend-architect | L1 | irreversible,security,data_loss | — |
| requirement_ambiguity | 需求意图歧义或冲突 | 0,1 | product-manager,engineering-software-architect | L2 | conflict,scope_change,acceptance_change | 专家无法从代码/文档确认用户真实意图；猜测会把错误对象实现到底。 |
| requirement_scope | 业务边界与需求范围确认 | 0 | product-manager | L3 | scope_change,cross_capability | 范围是验收的根；扩大或偷减范围必须由用户拍板。 |
| acceptance_criteria_change | 核心验收标准确认或变更 | 0,1,2 | product-manager,testing-acceptance-author,project-manager-senior | L3 | acceptance_change,risk_high | 验收标准变更会改变全部下游门禁的判定基准。 |
| architecture_selection | 架构调研与重大架构选型 | 1 | engineering-software-architect | L2 | irreversible,cost_over_budget,cross_capability | 选型依赖成本、团队约束与长期维护取舍，专家不能替用户承担。 |
| technology_route | 核心中间件与技术路线选择 | 1 | engineering-software-architect | L3 | irreversible,security,cost_over_budget | 技术路线一旦落地，迁移成本与锁定风险由用户承担。 |
| design_tradeoff | 详细设计中的重大取舍 | 1 | engineering-software-architect | L2 | irreversible,data_loss,risk_high | 取舍影响可测试性、演进成本与失败模式，需用户确认可接受。 |
| sdd_engineering_decision | SDD 核心工程决策 | 1,2 | engineering-software-architect,project-manager-senior | L2 | scope_change,risk_high | 核心工程决策改变任务拆分与门禁覆盖。 |
| plan_scope_change | 任务范围或执行计划重大变更 | 1,2,3 | engineering-software-architect,engineering-frontend-developer,engineering-backend-architect | L2 | scope_change,acceptance_change | 计划变更会改变交付边界与验收对象。 |
| expert_conflict | 多 Agent 专家意见冲突 | 2,4 | project-manager-senior,engineering-code-reviewer | L2 | conflict,risk_high,security | 专家冲突无法由其中一方裁决，否则等于裁判兼运动员。 |
| design_impl_deviation | 设计与代码实现重大偏离 | 3,4 | engineering-frontend-developer,engineering-backend-architect,engineering-code-reviewer | L2 | scope_change,irreversible,risk_high | 偏离规约的取舍需要用户确认是回写规约还是修正实现。 |
| data_consistency_risk | 数据一致性或兼容性重大风险 | 1,3 | engineering-software-architect,engineering-backend-architect | L3 | data_loss,irreversible,production | 数据损坏与不可逆迁移的风险必须由用户显式接受。 |
| test_strategy_change | 重要测试策略变更 | 1,3 | testing-acceptance-author,testing-integration | L2 | acceptance_change,risk_high | 测试策略变更会改变可证伪证据与验收覆盖。 |
| high_risk_defect | 高风险缺陷处置 | 3 | testing-reality-checker,testing-integration | L2 | production,security,data_loss,risk_high | 修/不修/绕过属于风险接受，专家不得自行豁免。 |
| risk_acceptance | 风险接受与豁免 | 0,1,2,3,4,5 | product-manager,project-manager-senior,engineering-code-reviewer | L3 | risk_high,security,data_loss | 风险豁免等于用户承担后果，必须显式授权。 |
| unrecoverable_failure | 不可自动恢复的故障 | 3 | testing-reality-checker,integration-diagnosis | L2 | production,data_loss,irreversible | 需要人决定回滚、重跑还是缩小范围。 |
| rollback_or_rerun | 回滚或重大重跑决策 | 3,5 | agents-orchestrator,release-verification | L3 | irreversible,production,cost_over_budget | 回滚与重跑可能造成不可逆的副作用与成本。 |
| budget_increase | 成本预算提升 | 3 | agents-orchestrator | L3 | cost_over_budget | 预算由用户出资，专家不得自行提高。 |
| privilege_escalation | 越权操作授权 | 0,1,2,3,4,5 | agents-orchestrator | L3 | privilege,security | 越权访问/写入必须由用户显式授予。 |
| release_irreversible | 正式发布与不可逆操作 | 5 | release-verification,engineering-technical-writer | L3 | production,irreversible | 发布与不可逆操作无法由专家单方面决定。 |

## 阶段强制要求（矩阵声明）

- Phase 0: requirement_scope, acceptance_criteria_change, risk_acceptance
- Phase 1: technology_route, data_consistency_risk, acceptance_criteria_change
- Phase 2: acceptance_criteria_change, sdd_engineering_decision
- Phase 3: privilege_escalation, budget_increase, rollback_or_rerun
- Phase 4: （无强制项）
- Phase 5: release_irreversible, rollback_or_rerun

> 注：`phase_requirements` 是「该阶段可能的强制类型」清单；实际执行按 change 的 `applicable_types` 与任务 `decision_types` 判定，避免对普通实现无意义弹窗（L1 不打扰）。
