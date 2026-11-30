# Concurrency Analysis

- 每个 change 独立 `.flow/requirements.json`；无跨 change 共享。
- 写入使用 tempfile+os.replace 原子替换；并发写以最后一次为准（WIP=1 串行派发）。
- 基线哈希覆盖 requirements/assumptions/questions/adversarial；并发修改会导致哈希漂移并被拒绝。
