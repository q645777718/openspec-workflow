# CB14 有序全链证据（探索 → 复用分析 → 真实 Phase 3 → Phase 4/5 → 知识更新）

**模型**：DeepSeek `deepseek-flash`（真实调用）　**隔离**：worker/模型调用 Docker enforced；Maven 测试在宿主运行（`isolation=false`，如实记录）
**执行顺序**（这次按 CB14 的顺序）：

1. 复制存量 Java 样例到独立工作区；
2. 先运行 `targetctl profile`（项目/架构/资产画像）；
3. 生成 `evidence/reuse-analysis.json`（实际检索 ≥2）；
4. 运行 `workflow_ctl.py run --phase 3`（真实模型，带项目知识上下文）；
5. Phase 4/5 阶段门禁；
6. 将候选应用到副本并重新画像（知识更新）。

## 实际结果

| 步骤 | 结果 |
|---|---|
| 项目画像 | OK（Java/Maven，架构 ddd，资产 7） |
| 复用分析 | decision=NEW（0 候选），检索策略执行 |
| Phase 3 | T01 `review`，candidate + tests PASS，commit `8d05fc5d…` |
| Phase 4/5 | `flow_gate phase --phase 4` / `--phase 5` 均 PASS |
| 知识更新 | 应用候选后重算指纹：`74517f45032f` → `fb8285ac7970`（changed=true） |

候选与测试：`candidates/T01-1.json`、`tests/T01-1.log`（`OrderExportRowTest` 通过）。

## 诚实边界

- Phase 0–2 的产物由既有 E2E 夹具预置，不是本次真实访谈/设计生成；CB14 的“真实”部分集中在画像、复用检索、Phase 3 真实模型与验证。
- 候选只在副本上应用以验证知识更新，**未合并到主工作区**；`task_status=review`。
- 复用分析结论为 NEW（该样例没有匹配的幂等/锁候选），因此“实际复用已有组件”未在此样例中演示。

结论：CB14 仍为 **PARTIAL**（链路已跑通且顺序正确，但真实复用与合并/归档未完成）。
