# Test Strategy: codebase-aware-workflow-orchestration

## 1. 风险清单

| 风险 | 层级 | 说明 |
|---|---|---|
| 项目画像伪造/过期仍进入设计 | 高 | discovery/freshness 检查必须拒绝 |
| CodeGraph 未初始化却宣称可用 | 高 | lifecycle 返回 BLOCKED/DEGRADED，不得当 OK |
| 架构识别仅凭目录名 | 高 | 必须内容标记 + 源码证据 + unknown |
| 复用优先变成“只声明复用” | 高 | 生成后核对；NEW 需 ≥2 次检索 |
| 项目知识污染独立评审 | 高 | FRESH_CONTEXT 仍拒绝 session/草稿 |
| 真实模型/宿主证据被 Mock 冒充 | 高 | 真实 SDK/模型/隔离证据分离 |

## 2. 每层对应的 L1/L2/L3

| 风险层级 | 主测层级 | 说明 |
|---|---|---|
| 高 | L1 + L2 + L3 | 单元 + 控制器集成 + 真实模型/Docker E2E |
| 中 | L1 + L2 | 画像缓存/预算/降级 |
| 低 | L1 | 版本比较与默认值 |

## 3. 功能测试范围

项目发现与画像、CodeGraph 生命周期（probe/consent/init/sync/fingerprint/degrade）、
架构与规范识别（MVC/DDD/混合/unknown）、代码资产注册、复用决策（REUSE/EXTEND/REFACTOR/NEW）、
项目知识进入上下文、四个 verify 检查、真实 Java 单任务 E2E。

## 4. 非功能测试范围

| 类别 | 是否适用 | 范围与方法 |
|---|---|---|
| 性能 | 是 | 画像/指纹扫描上限（MAX_FILES/MaxScan）；重复运行复用 lifecycle state，不全量重建 |
| 安全 | 是 | 目标仓写入需 consent；敏感路径过滤；Docker read-only rootfs、无宿主挂载 |
| a11y | 否 | 无 UI |
| 契约 | 是 | profile/lifecycle/reuse JSON 字段与 verify 检查形状 |
| 故障注入 | 是 | 缺工具/版本不符/无 consent/init 失败/索引过期/伪造 profile |
| 可运维性 | 是 | 每次 action 记录命令、退出码、输出哈希；DEGRADED 原因可读 |
| 成本 | 是 | 真实模型 usage 记录（input/output/cacheRead/toolCalls） |

## 4′. 结构性风险 → 用例 → 断言

| 信号 ID | 识别信号 | 触发证据（需求 / 代码路径） | 应推导用例 | 断言口径（可观察） | 层次 | 环境 / 工具 | 绑定 AS-id |
|---|---|---|---|---|---|---|---|
| S1 | 时间边界 | 触发：索引指纹含 mtime；索引过期 | 修改源文件后 ensure | 状态 STALE/触发 sync，不返回 OK | L1 | unittest | AS-CB10 |
| S2 | 跨节点乱序 | 未触发：单写者/串行派发 | N/A | N/A | L1 | unittest | AS-CB07 |
| S3 | 重复投递/并发 | 触发：同一目标重复 ensure | 连续两次 ensure | 只 init 一次（幂等） | L1 | unittest | AS-CB02 |
| S4 | 部分成功后崩溃 | 触发：init 失败/索引损坏 | 模拟 init 退出非 0 | 返回 DEGRADED，不写 OK | L1 | unittest | AS-CB11 |
| S5 | 极端负载 | 触发：超大仓库 | 超过 MAX_FILES | 标记 truncated，不静默截断 | L1 | unittest | AS-CB12 |
| S6 | 依赖变慢/断连 | 触发：工具缺失/版本不符 | PATH 无 codegraph / 版本 9.9.9 | DEGRADED + 原因 | L1 | unittest | AS-CB02 |
| S7 | 多实例共享状态 | 触发：多 worktree/并行任务 | N/A：本切片未做 worktree 级索引隔离 | 已知缺口，CB10 PARTIAL | L1 | unittest | AS-CB10 |

## 4″. 反向验证

| 风险 | 反向注入 | 结果 | 结论 |
|---|---|---|---|
| 无 consent 自动写目标仓 | 删除 consent 文件后 ensure | 返回 BLOCKED，未 init | 抓住 |
| 版本不符仍当可用 | fake codegraph 版本 9.9.9 | 返回 DEGRADED | 抓住 |
| 索引过期仍当 OK | 修改文件后禁用 sync | 返回 STALE | 抓住 |
| 仅目录名判架构 | `domain/` 放普通 class | 返回 unknown | 抓住 |
| 无检索直接 NEW | 空需求/无术语 | 返回 BLOCKED | 抓住 |

## 4‴. 分布式/并发场景推导

| ID | 场景 | 断言 |
|---|---|---|
| D1 | 多 worktree 并行 | 本切片未实现 worktree 级索引隔离 ⇒ CB10 PARTIAL |
| D2 | 并行任务共享基线 | lifecycle state 按 target 路径隔离；跨 target 不共享 |
| D3 | 候选未合并 | 未合并候选不写入主工作区画像 |
| D4 | 合并后缓存失效 | 合并改变指纹 ⇒ 下次 ensure 触发 sync/STALE |
| D5 | 任务恢复 | 恢复时重算指纹，不复用过期 state |
| D6 | 重复初始化 | 幂等：第二次 ensure 不重复 init |
| D7 | 并发初始化 | 本切片未加锁；已知缺口，CB11/CB12 PARTIAL |

## 5. 证据命令

```bash
python3 -m unittest tests.test_codegraph_lifecycle tests.test_project_discovery \
  tests.test_code_assets tests.test_project_knowledge_context
python3 -m unittest tests.test_flow_integration
python3 scripts/verify.py project-discovery
python3 scripts/verify.py index-freshness
python3 scripts/verify.py reuse-first
python3 scripts/verify.py architecture-consistency
```

## 6. 已知限制

- CB14 仅有 Phase 3 单任务真实 E2E；完整六阶段链路未跑。
- 多宿主真实交互仅 ZCode；其余 NOT_EVALUATED。
- worktree 级索引隔离/并发初始化锁未实现。
