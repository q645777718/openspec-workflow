# 实现切片 2：项目探索、架构/规范画像、资产与复用

**对应 CB**：CB01、CB03、CB04、CB05、CB06（部分）
**状态**：已实现并测试；G2 尚未通过，不计入 CB PASS。

## 1. 变更

| 文件 | 内容 |
|---|---|
| `scripts/wf/project_discovery.py` | 语言/构建/模块/入口/配置/测试/基础设施/规范来源；指纹与新鲜度；不支持语言显式列出 |
| `scripts/wf/architecture_profiler.py` | 基于**源码内容标记**识别 MVC/DDD/六边形/分层/混合/unknown；模块级风格；领域→基础设施违规；观察到的工程规范 |
| `scripts/wf/code_assets.py` | 代码资产注册（幂等/锁/缓存/结果/异常/消息/重试/线程池/追踪/序列化/校验）+ 复用分析（REUSE/EXTEND/REFACTOR/NEW，NEW 需 ≥2 次实际检索） |
| `scripts/targetctl.py` | 新增 `profile` 子命令；`init` 后自动执行画像（`--no-profile` 可关） |
| `scripts/flow_gate.py` | `start` 输出项目画像新鲜度（缺失/STALE/OK），不静默 |
| `tests/test_project_discovery.py` | 8 个正反样本（MVC/DDD/误导目录/混合/规范/新鲜度/缺构建） |
| `tests/test_code_assets.py` | 5 个正反样本（发现/REUSE/NEW 检索门槛/废弃→REFACTOR/无术语 BLOCKED） |

## 2. 实际执行证据

```text
python3 -m unittest tests.test_project_discovery -v        # 8 OK
python3 -m unittest tests.test_code_assets -v              # 5 OK
python3 -m unittest tests.test_codegraph_lifecycle tests.test_project_discovery \
    tests.test_code_assets tests.test_flow_integration      # Ran 40 tests, OK
python3 scripts/targetctl.py profile --target <demo>
PARTIAL: profile <demo>
  project: OK
  architecture: unknown (confidence 0.0)
  assets: 0
```

## 3. CB 增量

| CB | 之前 | 现在 | 仍缺 |
|---|---|---|---|
| CB01 项目自动探索 | FAIL | PARTIAL | 接入 SDD Phase 0 的实际上下文；多语言深度（仅通用启发式） |
| CB03 架构识别 | FAIL | PARTIAL | 更细的依赖方向/聚合边界；CodeGraph 结构证据 |
| CB04 工程规范 | FAIL | PARTIAL | 显式规范来源解析；候选/强制区分 |
| CB05 代码资产 | FAIL | PARTIAL | 资产适用条件/限制/调用方的深度验证 |
| CB06 复用优先 | FAIL | PARTIAL | 生成后候选代码核对；语义匹配判定 |

## 4. 未做

- CB07：项目知识尚未注入 Phase 0–5 的专家上下文（`wf/context*.py`）。
- CB08：无 L1/L2 知识层与角色差异化检索。
- CB09：未新增 verify 子命令/门禁；`project-discovery`、`index-freshness`、`reuse-first`、`architecture-consistency` 仍未强制。
- CB14/CB15：未做真实 E2E 与独立验收。
