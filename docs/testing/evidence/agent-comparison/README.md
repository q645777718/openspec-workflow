# Single vs Multi Agent 对照（exploratory，2026-11-24）

**状态**：EXPLORATORY —— 每组只跑 1 次，未重复；不能做强结论。
**模型**：同一会话的 subagent（deepseek-flash 运行时）；**isolation=degraded**（评审也是同模型 subagent，非人工独立评审）。
**成本**：subagent token 已记录；无定价 ⇒ `cost_usd = NOT EVALUATED`。

## 任务

三组同类小工具任务，single 与 multi 使用同一 baseline 提交、同一契约、同一隐藏验收测试：

| 组 | baseline | 任务 |
|----|----------|------|
| G1 | `02b9cf3` | `safe_div`：float 返回；零除 ValueError；非数字 TypeError |
| G2 | `3e299ee` | `initials`：空白切分/大写首字母；空输入 ""；非 str TypeError |
| G3 | `dd24952` | `parse_kv`：`a=1;b=2`；trim；缺 `=` ValueError；重复键后者胜；非 str TypeError |

- single：1 个 Agent 同时改 `src/` 与 `tests/`。
- multi：实现 Agent（只改 `src/`）+ 测试 Agent（只改 `tests/`）并行；写集不重叠；父 Agent 汇合后跑测试。

## 结果

| 组 | 模式 | 完成时间 | tokens | 返工 | 冲突 | 隐藏测试 | 评审 P0–P2 / P3 |
|----|------|----------|--------|------|------|----------|-----------------|
| G1 | single | 28.3s | 2,451,238 | 0 | 0 | 3/3 | 0 / 1 |
| G1 | multi | 58.3s | 4,935,462 | 0 | 0 | 3/3 | 0 / 2 |
| G2 | single | 25.1s | 2,173,740 | 0 | 0 | 4/4 | 0 / 0 |
| G2 | multi | 27.3s | 3,802,414 | 0 | 0 | 4/4 | 0 / 3 |
| G3 | single | 16.8s | 1,357,236 | 0 | 0 | 5/5 | 0 / 2 |
| G3 | multi | 53.9s | 6,034,000 | 0 | 0 | 5/5 | 0 / 2 |

- multi 完成时间取两个并行 subagent 的 max；token 取两者之和。
- 批次墙钟：single ≈42s，multi ≈69s（并发批处理，非单任务）。
- 评审 subagent 额外约 1,703,888 tokens / 100.7s，未计入上表。
- 可见测试：G1 12/13、G2 9/20、G3 9/7（single/multi），全部通过；隐藏测试全部通过。
- 没有文件冲突、没有返工、没有 P0–P2；multi 的 P3 主要是重复测试、dead filter、缺既有 helper 回归。

## 结论（仅限本实验）

这三类**小工具任务**上，多 Agent **没有质量收益**（隐藏测试同为 100%），但完成时间更长、
token 约 2.5 倍，review findings 略多。因此：**默认串行；只有更大、可真正并行、且需要独立评审的
任务才考虑多 Agent**。该结论不能外推到大型/跨模块任务。

## 限制

- 只跑 1 次 ⇒ exploratory；没有统计显著性。
- 评审是同一模型的独立 subagent，不是人工独立评审；`isolation=degraded`。
- cost 无定价 ⇒ NOT EVALUATED。
- 实验在 `/tmp` 临时目录执行；本目录保留最终源码/测试、隐藏测试、契约与汇总。
- 原始结构化记录：[`eval/collaboration/results.json`](../../../eval/collaboration/results.json)；
  汇总命令：`python3 eval/collaboration/runner/collab_eval.py compare`。

## 文件

- `g1|g2|g3/{single,multi}/{src,tests}/`：最终代码与测试；
- `g1|g2|g3/*/TASK.md`：给 Agent 的契约；
- `hidden/test_g*.py`：隐藏验收测试（Agent 未被授权读取）。
