# Concurrency Analysis

- 索引/consent/state 按 target 路径隔离；两个目标互不复用。
- worktree：每个 worktree 独立 target 目录与 `.codegraph`；候选在独立 worktree 生成/测试。
- 串行派发（WIP=1）；无并行写同一 target。
- 已知缺口：无显式 `git worktree` 单测；以双目标隔离测试覆盖。
