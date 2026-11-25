# 盲测隔离人工复核清单

**用途**：`run_blind.py` 自报的 `model_receives_labels: false` **不是**隔离成立的证据。
本清单供人工复核运行记录，判断某次 intent 评测是否真的做到了“模型看不到标签/答案键”。

## 机器证据字段（`runs/<dataset>/<split>/manifest.json → _meta.isolation`）

| 字段 | 含义 | 通过条件 |
|------|------|----------|
| `method` | 隔离方式（`temp-cwd` / `sandbox-cmd`） | 必须是 `sandbox-cmd` 才可能 VERIFIED |
| `sandbox_cmd_sha256` | 沙箱命令哈希 | 非空，且与人工复核的沙箱一致 |
| `worker_cwd_contents` | 模型进程工作目录内容 | 只能是 `["prompt.txt"]` |
| `labels_copied_to_worker` | 是否把标签复制进工作目录 | 必须为 `false` |
| `probe.relative_reads_blocked` | 相对路径读标签/答案键是否被阻断 | 必须为 `true` |
| `probe.absolute_reads_blocked` | 绝对路径读标签/答案键是否被阻断 | 必须为 `true` |
| `probe.checks` | 每次读取尝试的记录（路径/模式/是否打开） | 人工逐条核对 |
| `independence_status` | 综合结论 | 必须为 `VERIFIED` |
| `limitations` | 已知限制 | 必须如实保留，不得删改 |

## 人工步骤

1. 重新运行探针，确认结果可复现：
   ```bash
   python3 eval/intent/runner/run_blind.py \
     --dataset-dir <dataset> --split holdout \
     --sandbox-cmd '<同一沙箱命令>' --probe
   ```
2. 检查 `probe.checks` 里**所有** `absolute` 行的 `opened` 是否为 `false`。
   只要有一行为 `true`，`independence_status` 就必须是 `NOT VERIFIED`。
3. 检查运行记录里模型命令是否**没有**通过 argv/env 获得标签路径、答案键路径或仓库根路径。
   注意：即使工作目录干净，同用户进程仍可能用绝对路径读仓库 —— 这是 `temp-cwd` 的固有上限。
4. 检查 `worker_cwd_contents` 与 `labels_copied_to_worker`，确认只放入 prompt 输入。
5. 检查 `run_by` 与 `scored_by`（`independence.json`）是否真的是不同主体；
   同一 agent / 同一会话既跑又评 ⇒ 不独立。
6. 若任何一步无法满足，结论保持 `NOT EVALUATED`，并在报告中写明缺少的外部条件
   （无沙箱、无独立评审人、无真实模型端点），不得用其它字段“补齐”。

## 当前仓库的实测结论（2026-11-25 第二轮）

- Docker CLI 存在但 daemon 不可用；无 podman/bwrap/unshare；macOS `sandbox-exec` 可用。
- `zcode_sandbox.py` 的严格白名单 profile 实测：相对与绝对标签读取都失败
  （`opened=[]`），仓库、`~/.zcode`、keychain、`/private/etc/ssh` 均被拒绝 ⇒ `VERIFIED`。
- 限制：`/usr`、`/System`、`/Library` 等系统运行时仍可读；网络可达；`sandbox-exec` 已 deprecated；
  未做容器级隔离；无法阻止用户本人/root 进程读取仓库。
- 默认 `temp-cwd`（没有沙箱）仍是 `NOT VERIFIED`；只有带 sandbox profile 的运行才记 `VERIFIED`，
  且每个案例的 `isolation_status` 独立记录。
