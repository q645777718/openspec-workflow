# FH12 OS 级 SIGKILL 恢复证据

**Base revision**: `e168234`
**Status**: PASS（OS 级 kill -9 已实际执行）
**Test**: `tests.test_fault_injection.ResumeTests.test_os_sigkill_after_candidate_then_resume_without_model`
**Raw output**: `evidence/fh12-os-kill.txt`（`Ran 1 / OK / exit 0`）

## 1. 场景

控制器在**候选已应用、尚未 commit**的时间窗内被 `SIGKILL`（真实子进程，非进程内异常注入）。随后执行 `recover_incomplete`，且把 worker 替换为“若被调用即失败”的断言，证明恢复不重新调用模型。

## 2. 实测断言

| 断言 | 结果 |
|------|------|
| 子进程在候选应用点写入 marker | 通过 |
| `os.kill(pid, SIGKILL)` 后返回码 `-SIGKILL` | 通过 |
| 候选文件存在（不丢失） | 通过 |
| `recover_incomplete` 恢复 1 个任务 | 通过 |
| 任务状态到 `review` | 通过 |
| 目标工作树源码未被候选污染（`VALUE=1` 保持） | 通过 |
| 恢复过程未调用模型（`AssertionError` 未触发） | 通过 |
| audit 哈希链校验通过 | 通过 |

## 3. 暴露并修复的真实缺陷

首次运行 OS kill 测试时，`recover_incomplete` 失败：

```
wf.errors.NotEvaluated: cannot create worktree:
fatal: 'openspec/demo/T01' is already used by worktree at '.../.openspec-wt-demo-T01-<old-pid>'
```

原因：`SIGKILL` 绕过 `Worktree.cleanup()`，旧 worktree 仍占用任务分支。修复：
- `scripts/workflow_ctl.py` `Worktree.__enter__` 调用 `_prune_stale()`；
- 仅清理**同一 change/task 分支**（`refs/heads/openspec/<change>/<task>`）或同名前缀的 stale worktree；
- 清理后执行 `git worktree prune`，不影响其它任务。

## 4. 覆盖边界

- 已覆盖：单控制器进程在候选后/提交前的硬崩溃与恢复。
- 未覆盖：断电/文件系统损坏、多进程同时恢复、跨机器重启；这些保持 **NOT_EVALUATED**，不因本测试转 PASS。
