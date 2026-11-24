# 单 Agent / 多 Agent 对照实验（协议 + 当前状态）

**当前状态：EXPLORATORY（已跑 1 次，未重复）。** 2026-11-24 用同一会话 subagent 跑了 3 组小工具任务；
三组均通过可见 + 隐藏测试，但多 Agent 更慢、token 约 2.5 倍，未显示质量收益。详见
[`results.json`](results.json) 与 `collab_eval.py compare`。

## 协议

1. 选至少 3 组任务类型相近、范围可控的变更（例如：一个小 bugfix、一个两模块 feature、一个文档/契约变更）；
2. 单 Agent 与多 Agent 使用**同一输入、同一模型、同一验收标准**；
3. 资源允许时每组重复 ≥2 次；重复不足只能标 `exploratory`；
4. 记录：完成时间、token/成本、返工轮数、有效缺陷/遗漏、误报、无依据扩展、文件冲突数、
   测试通过、评审发现与修复率；记录模型、提示词、代码基线、任务差异；
5. 用 [`runner/collab_eval.py`](runner/collab_eval.py) 校验结构并汇总；`results.json` 保存原始记录。

## 本次实验（探索性）

- 3 组小工具任务（safe_div / initials / parse_kv），single 与 multi 使用同一 baseline 提交、
  同一契约、同一隐藏验收测试；
- multi = 实现 Agent + 测试 Agent 并行（写集不重叠）+ 汇合校验；single = 单 Agent 全包；
- 记录：完成时间、subagent token、返工、冲突、测试、隐藏漏测、评审 findings；
- **结果**：三组均 hidden 100% 通过，P0–P2=0，冲突 0，返工 0；multi 完成时间更长、
  token 约 2.5 倍，review findings 略多（均 P3）。见 `collab_eval.py compare`。
- 限制：只跑 1 次 ⇒ `exploratory`；cost 无定价 ⇒ NOT EVALUATED；评审是同一模型的 independent
  reviewer subagent，非人工独立评审；不能外推到大型/跨模块任务。

## 复现命令

```bash
# 结构校验（当前 results.json 为 not_evaluated ⇒ 退出 2）
python3 eval/collaboration/runner/collab_eval.py check

# 有真实记录后汇总
python3 eval/collaboration/runner/collab_eval.py compare --file eval/collaboration/results.json
```

## 结论边界

在真实记录出现前，不声称“多 Agent 有稳定收益”。可运行的任务状态机、worktree、双轴评审和汇合门禁
见 [`docs/ext/flow-entry.md`](../../docs/ext/flow-entry.md) 与
[`docs/ext/multi-agent-tasks.md`](../../docs/ext/multi-agent-tasks.md)。
