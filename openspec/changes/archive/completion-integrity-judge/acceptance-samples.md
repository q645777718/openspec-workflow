# 验收样本集: completion-integrity-judge
| 判据 | 正常路径 | 边界/异常路径 |
|---|---|---|
| `V11-R5-1` | 申报段存在 + 命令表含 `completion` + 必需产物齐备 → 通过 | 移除必需产物未申报 → `FAIL`；申报未覆盖该成员 → 仍 `FAIL` |
| `V11-X-1` | 术语 `申报（删除 / 改名）` 含 `_Avoid_` → 通过 | 缺 `_Avoid_` → `FAIL` |
## 未覆盖项
- 申报**理由合理性** —— advisory，本文件不提供样本。
- rename 与 delete 不区分（原理上限 ③）。
