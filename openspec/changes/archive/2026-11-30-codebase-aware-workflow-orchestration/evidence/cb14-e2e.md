# CB14 真实业务 E2E（Phase 3 单任务切片）

**执行时间**：2026-11-30　｜　**模型**：DeepSeek `deepseek-flash`（真实调用）
**命令**：

```bash
python3 scripts/cline_java_e2e_real.py --from-zcode deepseek --sandbox docker \
  --test-sandbox off --timeout 240 --test-timeout 420 \
  --evidence-dir /tmp/openspec-e2e-java-run --json
```

## 结果（summary.json 原文摘要）

| 项 | 值 |
|---|---|
| status | **PASS** |
| task_status | `review`（候选已生成，未自动 done） |
| worker isolation | Docker `enforced=true`，rootfs read-only，无宿主挂载 |
| test isolation | `false`（Maven 测试在宿主运行；harness 明确报告，不冒充） |
| usage | input 154881 / output 699 / cacheRead 115840 / toolCalls 4 |
| base_tree_untouched | true |
| worktree_has_edit | true |
| audit_verified / evidence_verified | true / true |
| duration | 54.07s |

候选与测试证据：

- `run/candidates/T01-1.json`（sha256 `4575edbe…`）
- `run/tests/T01-1.log`：`Tests run: 1, Failures: 0, Errors: 0, Skipped: 0`
  （`OrderExportRowTest`）

## 诚实边界

- 这是 **Phase 3 单任务真实模型 E2E**：真实 SDK、真实模型、Docker 隔离、候选代码、声明测试通过。
- **不是** CB14 条款要求的完整链路：尚未覆盖“项目探索 → 复用决策 → 六阶段 → 项目知识更新”。
- 首次运行因证据目录在仓内被 harness 拒绝（`evidence path must be outside business and workflow repos`）——该拒绝已记录，第二次改仓外目录后 PASS。

因此 CB14 = **PARTIAL**（真实 E2E 切片有证据；完整链路仍缺）。
