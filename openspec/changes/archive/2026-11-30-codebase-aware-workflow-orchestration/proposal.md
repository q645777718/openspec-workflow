# Proposal: codebase-aware-workflow-orchestration

## 问题

现有六阶段流水线擅长校验「已声明的东西是否合规」，但对「该声明而没声明」是盲的：
项目认知缺失、CodeGraph 非默认参与、需求访谈无状态机、G0 在 Phase 1 入口不生效。
实证见 `evidence/audit-baseline.md` §3/§9。

## 源材料与范围闭包

三部分源材料共同构成执行契约：

1. 用户 2026-11-30 综合指令（二十任务/十二场景/RA01–RA15）
2. Cline Runtime 交接包（A01–A12 / D01–D12，外部 zip）
3. 《OpenSpec Workflow 工程改造指令：项目认知、CodeGraph 自动加载与代码复用优先》（14 任务 + CB01–CB15 条款）

三者均已取得；CB 条款正文见 `evidence/source/codegraph-directive.md`。

| 源材料 | 位置 | SHA256 | 状态 |
|---|---|---|---|
| 综合指令（RA/20 任务/12 场景） | 会话粘贴 → `evidence/source` 未复制 | — | 已编号化 |
| Cline 交接包（A01–A12/D01–D12） | 外部 `/Users/mjl/Downloads/zcode-openspec-cline-handoff.zip` | `538c65ae…41ddcc` | 已核验，未应用 patch |
| CodeGraph 指令 + CB01–CB15 | `evidence/source/codegraph-directive.md` | `fd670581…59cd` | 已落盘，14 任务 + 15 CB |

### 1.0 源材料条目清单（唯一左集合）

- `T01`：审计已有实现并建立统一差距矩阵
- `T02`：项目认知及 CodeGraph 工程改造
- `T03`：需求意图识别及主动缺口发现
- `T04`：多轮需求访谈状态机
- `T05`：需求证据及假设治理
- `T06`：独立需求对抗及质量评审
- `T07`：需求共同理解及最终用户确认
- `T08`：强化 G0 需求就绪门禁
- `T09`：需求变更与重新对齐机制
- `T10`：全宿主统一人工交互集成
- `T11`：专家上下文与需求结构化继承
- `T12`：代码复用与架构感知闭环
- `T13`：六阶段主流程统一接线
- `T14`：效率、并发与故障恢复治理
- `T15`：新增需求访谈真实验收场景
- `T16`：新增需求对齐验收编号
- `T17`：A/B 对照及实际效果验证
- `T18`：工程产物及证据治理
- `T19`：程序化门禁五项闭环
- `T20`：无开发上下文继承的独立验收
- `A01`：RA01 验收条款
- `A02`：RA02 验收条款
- `A03`：RA03 验收条款
- `A04`：RA04 验收条款
- `A05`：RA05 验收条款
- `A06`：RA06 验收条款
- `A07`：RA07 验收条款
- `A08`：RA08 验收条款
- `A09`：RA09 验收条款
- `A10`：RA10 验收条款
- `A11`：RA11 验收条款
- `A12`：RA12 验收条款
- `A13`：RA13 验收条款
- `A14`：RA14 验收条款
- `A15`：RA15 验收条款
- `C01`：场景1
- `C02`：场景2
- `C03`：场景3
- `C04`：场景4
- `C05`：场景5
- `C06`：场景6
- `C07`：场景7
- `C08`：场景8
- `C09`：场景9
- `C10`：场景10
- `C11`：场景11
- `C12`：场景12
- `H01`：交接包 A01
- `H02`：交接包 A02
- `H03`：交接包 A03
- `H04`：交接包 A04
- `H05`：交接包 A05
- `H06`：交接包 A06
- `H07`：交接包 A07
- `H08`：交接包 A08
- `H09`：交接包 A09
- `H10`：交接包 A10
- `H11`：交接包 A11
- `H12`：交接包 A12
- `D01`：交接包 D01 审计 HEAD/规范/入口/测试
- `D02`：交接包 D02 锁定 Cline SDK
- `D03`：交接包 D03 六阶段控制器
- `D04`：交接包 D04 DAG 三模式
- `D05`：交接包 D05 上下文与 CodeGraph
- `D06`：交接包 D06 OS 隔离与权限
- `D07`：交接包 D07 恢复与失败分类
- `D08`：交接包 D08 模型路由与成本
- `D09`：交接包 D09 审计与证据索引
- `D10`：交接包 D10 安装/文档/副本同步
- `D11`：交接包 D11 真实联调与 A/B
- `D12`：交接包 D12 冻结与独立验收
- `E01`：任务一 审计现有 CodeGraph 及工作流集成
- `E02`：任务二 项目自动探索机制
- `E03`：任务三 CodeGraph 自动生命周期管理
- `E04`：任务四 项目架构画像
- `E05`：任务五 代码资产地图及复用优先机制
- `E06`：任务六 工程项目规范画像
- `E07`：任务七 接入六阶段实际工作流
- `E08`：任务八 专家上下文分层及按需检索
- `E09`：任务九 新增程序化工程检查
- `E10`：任务十 与统一人工决策机制集成
- `E11`：任务十一 并发、索引一致性及故障恢复
- `E12`：任务十二 安全及大型项目性能治理
- `E13`：任务十三 验收测试设计及实际执行
- `E14`：任务十四 工程产物及证据治理
- `B01`：CB01 项目自动探索
- `B02`：CB02 CodeGraph 自动生命周期
- `B03`：CB03 架构识别准确性
- `B04`：CB04 工程规范识别
- `B05`：CB05 代码资产发现
- `B06`：CB06 复用优先决策
- `B07`：CB07 六阶段主流程接入
- `B08`：CB08 专家按需上下文
- `B09`：CB09 程序化门禁
- `B10`：CB10 索引新鲜度及增量更新
- `B11`：CB11 故障恢复及降级
- `B12`：CB12 成本及性能治理
- `B13`：CB13 重大人工决策
- `B14`：CB14 真实业务 E2E
- `B15`：CB15 独立验收及原功能回归
- `X01`：原始 CodeGraph 指令与 CB 条款正文（已取得，SHA256 `fd670581…59cd`）

### 1.1 全量映射表

| 源条目 | 内容 | 三态 | 落点/依据 |
|---|---|---|---|
| T01 | 审计已有实现并建立统一差距矩阵 | 本次纳入 | REQ 映射；T01 已完成审计 |
| T02 | 项目认知及 CodeGraph 工程改造 | 本次纳入 | REQ 映射；T01 已完成审计 |
| T03 | 需求意图识别及主动缺口发现 | 本次纳入 | REQ 映射；T01 已完成审计 |
| T04 | 多轮需求访谈状态机 | 本次纳入 | REQ 映射；T01 已完成审计 |
| T05 | 需求证据及假设治理 | 本次纳入 | REQ 映射；T01 已完成审计 |
| T06 | 独立需求对抗及质量评审 | 本次纳入 | REQ 映射；T01 已完成审计 |
| T07 | 需求共同理解及最终用户确认 | 本次纳入 | REQ 映射；T01 已完成审计 |
| T08 | 强化 G0 需求就绪门禁 | 本次纳入 | REQ 映射；T01 已完成审计 |
| T09 | 需求变更与重新对齐机制 | 本次纳入 | REQ 映射；T01 已完成审计 |
| T10 | 全宿主统一人工交互集成 | 本次纳入 | REQ 映射；T01 已完成审计 |
| T11 | 专家上下文与需求结构化继承 | 本次纳入 | REQ 映射；T01 已完成审计 |
| T12 | 代码复用与架构感知闭环 | 本次纳入 | REQ 映射；T01 已完成审计 |
| T13 | 六阶段主流程统一接线 | 本次纳入 | REQ 映射；T01 已完成审计 |
| T14 | 效率、并发与故障恢复治理 | 本次纳入 | REQ 映射；T01 已完成审计 |
| T15 | 新增需求访谈真实验收场景 | 本次纳入 | REQ 映射；T01 已完成审计 |
| T16 | 新增需求对齐验收编号 | 本次纳入 | REQ 映射；T01 已完成审计 |
| T17 | A/B 对照及实际效果验证 | 本次纳入 | REQ 映射；T01 已完成审计 |
| T18 | 工程产物及证据治理 | 本次纳入 | REQ 映射；T01 已完成审计 |
| T19 | 程序化门禁五项闭环 | 本次纳入 | REQ 映射；T01 已完成审计 |
| T20 | 无开发上下文继承的独立验收 | 本次纳入 | REQ 映射；T01 已完成审计 |
| A01 | RA01 验收条款 | 本次纳入 | REQ-1；验收证据待 Phase 3 冻结 |
| A02 | RA02 验收条款 | 本次纳入 | REQ-2；验收证据待 Phase 3 冻结 |
| A03 | RA03 验收条款 | 本次纳入 | REQ-3；验收证据待 Phase 3 冻结 |
| A04 | RA04 验收条款 | 本次纳入 | REQ-4；验收证据待 Phase 3 冻结 |
| A05 | RA05 验收条款 | 本次纳入 | REQ-5；验收证据待 Phase 3 冻结 |
| A06 | RA06 验收条款 | 本次纳入 | REQ-6；验收证据待 Phase 3 冻结 |
| A07 | RA07 验收条款 | 本次纳入 | REQ-7；验收证据待 Phase 3 冻结 |
| A08 | RA08 验收条款 | 本次纳入 | REQ-8；验收证据待 Phase 3 冻结 |
| A09 | RA09 验收条款 | 本次纳入 | REQ-9；验收证据待 Phase 3 冻结 |
| A10 | RA10 验收条款 | 本次纳入 | REQ-10；验收证据待 Phase 3 冻结 |
| A11 | RA11 验收条款 | 本次纳入 | REQ-11；验收证据待 Phase 3 冻结 |
| A12 | RA12 验收条款 | 本次纳入 | REQ-12；验收证据待 Phase 3 冻结 |
| A13 | RA13 验收条款 | 本次纳入 | REQ-13；验收证据待 Phase 3 冻结 |
| A14 | RA14 验收条款 | 本次纳入 | REQ-14；验收证据待 Phase 3 冻结 |
| A15 | RA15 验收条款 | 本次纳入 | REQ-15；验收证据待 Phase 3 冻结 |
| C01 | 场景1 | 本次纳入 | test-strategy.md；缺环境项 NOT_EVALUATED |
| C02 | 场景2 | 本次纳入 | test-strategy.md；缺环境项 NOT_EVALUATED |
| C03 | 场景3 | 本次纳入 | test-strategy.md；缺环境项 NOT_EVALUATED |
| C04 | 场景4 | 本次纳入 | test-strategy.md；缺环境项 NOT_EVALUATED |
| C05 | 场景5 | 本次纳入 | test-strategy.md；缺环境项 NOT_EVALUATED |
| C06 | 场景6 | 本次纳入 | test-strategy.md；缺环境项 NOT_EVALUATED |
| C07 | 场景7 | 本次纳入 | test-strategy.md；缺环境项 NOT_EVALUATED |
| C08 | 场景8 | 本次纳入 | test-strategy.md；缺环境项 NOT_EVALUATED |
| C09 | 场景9 | 本次纳入 | test-strategy.md；缺环境项 NOT_EVALUATED |
| C10 | 场景10 | 本次纳入 | test-strategy.md；缺环境项 NOT_EVALUATED |
| C11 | 场景11 | 本次纳入 | test-strategy.md；缺环境项 NOT_EVALUATED |
| C12 | 场景12 | 本次纳入 | test-strategy.md；缺环境项 NOT_EVALUATED |
| H01 | 交接包 A01 | 本次纳入 | 与 REQ-14/REQ-17 对齐；Phase 4 回归核对 |
| H02 | 交接包 A02 | 本次纳入 | 与 REQ-14/REQ-17 对齐；Phase 4 回归核对 |
| H03 | 交接包 A03 | 本次纳入 | 与 REQ-14/REQ-17 对齐；Phase 4 回归核对 |
| H04 | 交接包 A04 | 本次纳入 | 与 REQ-14/REQ-17 对齐；Phase 4 回归核对 |
| H05 | 交接包 A05 | 本次纳入 | 与 REQ-14/REQ-17 对齐；Phase 4 回归核对 |
| H06 | 交接包 A06 | 本次纳入 | 与 REQ-14/REQ-17 对齐；Phase 4 回归核对 |
| H07 | 交接包 A07 | 本次纳入 | 与 REQ-14/REQ-17 对齐；Phase 4 回归核对 |
| H08 | 交接包 A08 | 本次纳入 | 与 REQ-14/REQ-17 对齐；Phase 4 回归核对 |
| H09 | 交接包 A09 | 本次纳入 | 与 REQ-14/REQ-17 对齐；Phase 4 回归核对 |
| H10 | 交接包 A10 | 本次纳入 | 与 REQ-14/REQ-17 对齐；Phase 4 回归核对 |
| H11 | 交接包 A11 | 本次纳入 | 与 REQ-14/REQ-17 对齐；Phase 4 回归核对 |
| H12 | 交接包 A12 | 本次纳入 | 与 REQ-14/REQ-17 对齐；Phase 4 回归核对 |
| D01 | 交接包 D01 审计 HEAD/规范/入口/测试 | 本次纳入 | 与 REQ-2/REQ-17/REQ-20 对齐；Phase 1 复用评估 |
| D02 | 交接包 D02 锁定 Cline SDK | 本次纳入 | 与 REQ-2/REQ-17/REQ-20 对齐；Phase 1 复用评估 |
| D03 | 交接包 D03 六阶段控制器 | 本次纳入 | 与 REQ-2/REQ-17/REQ-20 对齐；Phase 1 复用评估 |
| D04 | 交接包 D04 DAG 三模式 | 本次纳入 | 与 REQ-2/REQ-17/REQ-20 对齐；Phase 1 复用评估 |
| D05 | 交接包 D05 上下文与 CodeGraph | 本次纳入 | 与 REQ-2/REQ-17/REQ-20 对齐；Phase 1 复用评估 |
| D06 | 交接包 D06 OS 隔离与权限 | 本次纳入 | 与 REQ-2/REQ-17/REQ-20 对齐；Phase 1 复用评估 |
| D07 | 交接包 D07 恢复与失败分类 | 本次纳入 | 与 REQ-2/REQ-17/REQ-20 对齐；Phase 1 复用评估 |
| D08 | 交接包 D08 模型路由与成本 | 本次纳入 | 与 REQ-2/REQ-17/REQ-20 对齐；Phase 1 复用评估 |
| D09 | 交接包 D09 审计与证据索引 | 本次纳入 | 与 REQ-2/REQ-17/REQ-20 对齐；Phase 1 复用评估 |
| D10 | 交接包 D10 安装/文档/副本同步 | 本次纳入 | 与 REQ-2/REQ-17/REQ-20 对齐；Phase 1 复用评估 |
| D11 | 交接包 D11 真实联调与 A/B | 本次纳入 | 与 REQ-2/REQ-17/REQ-20 对齐；Phase 1 复用评估 |
| D12 | 交接包 D12 冻结与独立验收 | 本次纳入 | 与 REQ-2/REQ-17/REQ-20 对齐；Phase 1 复用评估 |
| E01 | 任务一 审计现有 CodeGraph 及工作流集成 | 本次纳入 | T01 审计；按 CB 验收 |
| E02 | 任务二 项目自动探索机制 | 本次纳入 | REQ-1；按 CB 验收 |
| E03 | 任务三 CodeGraph 自动生命周期管理 | 本次纳入 | REQ-2；按 CB 验收 |
| E04 | 任务四 项目架构画像 | 本次纳入 | REQ-1；按 CB 验收 |
| E05 | 任务五 代码资产地图及复用优先机制 | 本次纳入 | REQ-16；按 CB 验收 |
| E06 | 任务六 工程项目规范画像 | 本次纳入 | REQ-1/REQ-16；按 CB 验收 |
| E07 | 任务七 接入六阶段实际工作流 | 本次纳入 | REQ-17；按 CB 验收 |
| E08 | 任务八 专家上下文分层及按需检索 | 本次纳入 | REQ-15；按 CB 验收 |
| E09 | 任务九 新增程序化工程检查 | 本次纳入 | REQ-12/REQ-17；按 CB 验收 |
| E10 | 任务十 与统一人工决策机制集成 | 本次纳入 | REQ-14；按 CB 验收 |
| E11 | 任务十一 并发、索引一致性及故障恢复 | 本次纳入 | REQ-18；按 CB 验收 |
| E12 | 任务十二 安全及大型项目性能治理 | 本次纳入 | REQ-18；按 CB 验收 |
| E13 | 任务十三 验收测试设计及实际执行 | 本次纳入 | REQ-19；按 CB 验收 |
| E14 | 任务十四 工程产物及证据治理 | 本次纳入 | REQ-20；按 CB 验收 |
| B01 | CB01 项目自动探索 | 本次纳入 | REQ-1；条款见 evidence/source/codegraph-directive.md §十八 |
| B02 | CB02 CodeGraph 自动生命周期 | 本次纳入 | REQ-2；条款见 evidence/source/codegraph-directive.md §十八 |
| B03 | CB03 架构识别准确性 | 本次纳入 | REQ-1；条款见 evidence/source/codegraph-directive.md §十八 |
| B04 | CB04 工程规范识别 | 本次纳入 | REQ-1/REQ-16；条款见 evidence/source/codegraph-directive.md §十八 |
| B05 | CB05 代码资产发现 | 本次纳入 | REQ-16；条款见 evidence/source/codegraph-directive.md §十八 |
| B06 | CB06 复用优先决策 | 本次纳入 | REQ-16；条款见 evidence/source/codegraph-directive.md §十八 |
| B07 | CB07 六阶段主流程接入 | 本次纳入 | REQ-17；条款见 evidence/source/codegraph-directive.md §十八 |
| B08 | CB08 专家按需上下文 | 本次纳入 | REQ-15；条款见 evidence/source/codegraph-directive.md §十八 |
| B09 | CB09 程序化门禁 | 本次纳入 | REQ-12；条款见 evidence/source/codegraph-directive.md §十八 |
| B10 | CB10 索引新鲜度及增量更新 | 本次纳入 | REQ-2；条款见 evidence/source/codegraph-directive.md §十八 |
| B11 | CB11 故障恢复及降级 | 本次纳入 | REQ-18；条款见 evidence/source/codegraph-directive.md §十八 |
| B12 | CB12 成本及性能治理 | 本次纳入 | REQ-18；条款见 evidence/source/codegraph-directive.md §十八 |
| B13 | CB13 重大人工决策 | 本次纳入 | REQ-14；条款见 evidence/source/codegraph-directive.md §十八 |
| B14 | CB14 真实业务 E2E | 本次纳入 | REQ-19；条款见 evidence/source/codegraph-directive.md §十八 |
| B15 | CB15 独立验收及原功能回归 | 本次纳入 | REQ-20；条款见 evidence/source/codegraph-directive.md §十八 |
| X01 | 原始 CodeGraph 指令与 CB 条款正文 | 本次纳入 | 已取得：evidence/source/codegraph-directive.md（1335 行，SHA256 fd670581…） |

## 原理上限（必须显式登记，不得伪装为已覆盖）

1. **输入不可枚举**：若用户只给散文而拒绝产出编号化清单，则左集合不成立；本 change 已将散文编号化为上表，触发条件 = 下一次出现无编号源材料。
2. **源材料自身不完整**：源材料曾缺 CB 正文与交接包；当前已补齐，但仍可能缺原始冻结文档的附件；判据完备性上限 = 源材料完备性上限。触发条件 = 用户补充附件时重跑闭包。
3. 上述两条不得表述为「已由判据覆盖」。

## 范围内

- 项目自动探索、架构/规范识别、代码资产地图、复用优先决策。
- CodeGraph 自动生命周期（探测/init/sync/新鲜度/隔离/恢复/降级）。
- 六阶段接线、专家上下文分层、程序化门禁、人工决策触发。
- 需求基线/访谈状态机/G0/变更再对齐/多宿主交互。
- 真实 E2E、A/B、独立上下文验收。
## 范围外

- 重定义六阶段；并行派发默认化；伪造宿主/模型/E2E 证据；大样本统计结论。
## 影响

规则层、flow_gate/verify/decision/context/workflow_ctl、runtime-skills、宿主适配器、目标仓安装与索引。workpad 仍是唯一状态源。

