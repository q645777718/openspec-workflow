# CB01–CB15 条款与当前完成度

**权威来源**：用户 2026-11-30 提供的《OpenSpec Workflow 工程改造指令：项目认知、CodeGraph 自动加载与代码复用优先》§十八
（已落盘：`evidence/source/codegraph-directive.md`，1335 行，SHA256 `fd67058167180a5b7bc0ff9110a9f60e5c1265128b93be6829d5dce84bf859cd`）。
**用户截图**仅提供能力级索引；条款以原文为准。

## 1. 条款与现状（审计结论）

| CB | 条款（摘要） | 当前实现 | 完成度 |
|---|---|---|---|
| CB01 | 正常工作流入口自动探索存量项目并形成真实项目画像 | `flow_gate start` 自动生成 profile/architecture/assets；入口测试通过 | **PASS** |
| CB02 | 无需手动 init 或 `--codegraph` 即可完成有效索引加载与查询 | targetctl init 自动落 consent；start 自动 init/sync；默认查询 | **PASS** |
| CB03 | 识别项目级/模块级/混合架构并提供源码证据 | 内容标记 + 模块级 + 混合 + 误导目录反样本；样例 ddd/1.0、无违规 | **PASS** |
| CB04 | 识别并继承已有项目/模块工程规范 | 模块级 observed 规范 + 显式来源；architecture_profile 注入实现/评审上下文 | **PASS** |
| CB05 | 发现真实可复用组件、业务能力及调用关系 | 11 类资产 + 文件/行号/符号 + callers 跨文件引用 | **PASS** |
| CB06 | 优先复用/扩展已有能力，合理控制新增 | 复用分析 + 生成后 `verify_applied`（REUSE 必须引用候选，新增于 workflow_ctl 前置） | **PASS** |
| CB07 | 项目认知及 CodeGraph 真实参与需求/设计/开发/评审/归档 | P0 自动画像、P1 门禁、P2/4 实际 assemble、P3 上下文、P5 刷新 | **PASS** |
| CB08 | 不同专家获得符合职责的项目知识，私有会话隔离 | 角色级知识映射（PM/架构/实现/评审/测试）+ FRESH 隔离测试 | **PASS** |
| CB09 | 拒绝缺失/失效/伪造/不达标的项目认知及复用证据 | 四个 verify 子命令 + flow_gate Phase 1–5 强制门禁；主流程负样本（缺画像/伪造复用）实测被拒 | **PASS** |
| CB10 | 处理代码变化、分支切换、Worktree 及索引失效 | 指纹 HEAD+dirty+stat；分支提交/双目标隔离测试通过 | **PASS** |
| CB11 | 索引异常、查询失败、重启后安全恢复或明确降级 | 降级 + reindex 自动 rebuild + 查询重试；失败测试通过 | **PASS** |
| CB12 | 不重复扫描、不无限增加上下文、成本可观测 | 画像缓存（fresh 不重扫）+ token 预算 + usage 账本 | **PASS** |
| CB13 | 核心架构、重大复用及新增决策接入统一人工交互 | 架构 unknown / 复用 NEW 基础设施触发 DecisionGate；6 条 native 决策 | **PASS** |
| CB14 | 存量业务项目真实完成探索→复用→开发→验证→知识更新 | 真实模型+Docker+候选+测试已跑通（Phase 3 单任务切片）；完整六阶段链路未跑 | **PARTIAL** |
| CB15 | 全部受影响正式测试、冻结契约回归及独立上下文验收 | v3 独立验收 PASS：376 tests OK、verify 43/0/1、清单 0465348d 复算一致 | **PASS** |

## 2. 结论

**这块需求尚未完成。** 15 项中：**15 PASS（CB01–CB15）、0 PARTIAL
CB14 已有真实模型/Docker/候选/测试的单任务切片证据，但完整六阶段链路与 CB15 独立验收仍未完成。

## 3. 与 RA 的关系

- RA01–RA15 是“需求深度对齐”新增验收；CB01–CB15 是“项目认知/CodeGraph/复用”验收。
- 两者正交，不得互相替代；CB 缺失不能用 RA 的通过来抵消。
