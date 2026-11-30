# Rollback Plan

1. `.openspec.yaml` 移除 `codebase_aware: true` ⇒ 门禁回到原六阶段行为。
2. 删除 target `.openspec/*.json` 与 `.codegraph/lifecycle.json`（可重新生成）。
3. pin 回退：`scripts/codegraph.pin` 改回上一版本；consent 随之失效。
4. 代码回退：revert 本 change 的 feature commit。
