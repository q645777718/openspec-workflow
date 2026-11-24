# Handoff: <task-id>

> 干净交接：下一个 Agent（或下一次 resume）只读本文件即可继续。**不是总结文件**；状态仍写回 workpad。
> 形状核对 = `python3 scripts/task_graph.py handoff --file <this>`。

**Task**: `<T01>`
**From**: `<slug>`
**To**: `<slug 或 next-agent>`
**协作模式**: `<serial / read_only_parallel / isolated_parallel>`
**输入版本**: `<artifact>@<sha256:...|revision:...>`（每个输入一行）

## 1. 已完成

- `<改了什么；对应 diff 范围>`

## 2. 修改文件

- `<file:line 或目录；来自 write_set>`

## 3. 测试命令与结果

```text
$ <command>
<关键输出>
exit=0
```

## 4. 未决项

- 无
> 或逐条：`- <未决项> — owner: <slug> — 到期: <时间/条件>`

## 5. 阻塞项

- 无
> 或逐条：`- <缺什么> — 为什么阻塞验收 — 需要人做什么具体动作`

## 6. 下一步

- `<下一张票 / 复审范围 / 需要读的文件>`

## 7. 产物位置

- 证据：`<evidence/...>`
- 评审：`<task-review 文件>`
- 任务图：`<task-graph.json>`
