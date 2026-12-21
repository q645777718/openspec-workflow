# 工作台: hitl-hard-gate

## 进度

| 阶段 | 状态 | 产物 |
|------|------|------|
| S0 | 完成 | issue.md |
| S1 | 完成 | plan.md |
| S2 | 完成 | design.md |
| S3 | 待跑 | review.md |
| S4 | 待跑 | checks.json |
| S5 | 待跑 | verdict.json |
| S6 | 待跑 | MANIFEST.json |

## 决策记录

- **fail closed**：未初始化即阻断。理由：用户明确要求不做默认不阻断；否则门禁等于不存在。
- **判定只在命令入口**：库层 `advance()` 不内置门禁，避免测试夹具与批量迁移被误伤；
  直接调库绕过会在 `verify.py decision` 被抓住。
- **`--force` 不跳过决策门禁**：否则等于给 agent 一把万能钥匙。
- **发布前判定先于写入**：被拒时不得留下 `MANIFEST.json`。
- **归档 change 豁免**：冻结历史由基线哈希守护，不追溯现行门禁。

## 已知边界

- 只能证明「有记录且未被篡改」，**不能**证明「用户真的说过」；宿主 UI 证据需另附。
- 既有活动 change 在补齐真实决策前会变红——这是有意的破坏性变更。
- `evaluate` 保持纯查询：`unconfigured` 时不在查询层造出缺失，fail-closed 在执法点。

## 申报（删除 / 改名）

无。
