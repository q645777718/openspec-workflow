# 实现切片 1：CodeGraph 生命周期底座

**日期**：2026-11-30　｜　**对应 CB**：CB02、CB10、CB11、CB12（部分）
**状态**：已实现并测试；**G2 尚未通过**，因此这不是正式的 Phase 3 交付，不能计入 CB PASS。

## 1. 变更

| 文件 | 内容 |
|---|---|
| `scripts/wf/codegraph_lifecycle.py` | probe（版本/pin）、consent（按目标仓+pin 的一次性授权）、index_status、fingerprint（HEAD+dirty+文件 stat）、ensure（init/sync/降级/阻塞）、lifecycle state |
| `tests/test_codegraph_lifecycle.py` | 8 个正反样本（缺工具/版本不符/无 consent/init/幂等/指纹变化 sync/禁用 sync 报 STALE/init 失败） |
| `scripts/flow_gate.py` | `start` 接入 `_codegraph_lifecycle()`：有 consent 则自动 ensure；无 consent 记录 DEGRADED 到 `.flow/codegraph-lifecycle.json`，不静默、不写目标仓 |

## 2. 实际执行证据

```text
python3 -m unittest tests.test_codegraph_lifecycle -v
Ran 8 tests in 1.270s
OK

python3 -m unittest tests.test_codegraph_lifecycle tests.test_flow_integration
Ran 27 tests in 6.024s
OK

python3 scripts/flow_gate.py start --change-dir openspec/changes/codebase-aware-workflow-orchestration --phase 0
PASS: start
  · CodeGraph 生命周期: DEGRADED（未授权自动 init；见 .flow/codegraph-lifecycle.json）
```

## 3. CB 增量

| CB | 之前 | 现在 | 仍缺 |
|---|---|---|---|
| CB02 | FAIL | PARTIAL | 查询结果默认进入专家上下文；MCP；无 consent 时的安装引导 |
| CB10 | FAIL | PARTIAL | 分支/Worktree 级索引隔离；删除/重命名检测的更强指纹 |
| CB11 | FAIL | PARTIAL | 查询失败有限重试；索引损坏后的重建策略 |
| CB12 | FAIL | PARTIAL | 查询预算/去重/项目级缓存统计 |

## 4. 明确未做

- 未接入 `wf/context.py` 的默认查询路径；当前仍是显式查询。
- 未实现 Project Discovery / Architecture Profiler / Code Asset Registry。
- 未新增 `verify.py` 子命令与门禁强制（CB09 仍 FAIL）。
- 未执行真实 CodeGraph E2E（CB14 NOT_EVALUATED）。
