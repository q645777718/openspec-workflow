# CB14 真实复用 + 合并 + 知识更新（PASS）

## 场景

Java 订单导出样例中预置真实组件 `CurrencyFormatter`；任务要求 `OrderExportRow.format`
复用该组件，而不是新增 formatter 或硬编码币种。

## 实际链路

| 步骤 | 结果 |
|---|---|
| 复用分析 | `decision=REUSE`，候选 `CurrencyFormatter`（formatter 资产） |
| Phase 3（真实模型） | 候选 `T01-1.json`，内容实际调用 `CurrencyFormatter.format(...)`；`verify_applied` 通过 |
| 测试 | `Tests run: 1, Failures: 0, Errors: 0`（`OrderExportRowTest`，宿主运行） |
| 合并 | 候选应用到主树并提交 `b70926547a781250911a798313477d7ebcc5cf57` |
| 合并后测试 | `mvn -Dtest=OrderExportRowTest test` exit=0 |
| Phase 4/5 | `flow_gate phase --phase 4/5` 均 PASS |
| 知识更新 | 合并后重新画像：`.openspec` 三个产物更新（`git diff --stat` 31/18），资产 `formatter=1`。指纹含 mtime 不适合作为长期常量，故以 diff 与资产计数为证 |

## 证据

- `candidates/T01-1.json`（候选内容引用 CurrencyFormatter）
- `tests/T01-1.log`（Failures: 0）
- `merged.diff` / `merged-stat.txt`（合并提交）
- `audit.jsonl`、`evidence.json`、`cost-ledger.json`

结论：CB14 满足“真实复用 + 合并 + 验证 + 知识更新”。
