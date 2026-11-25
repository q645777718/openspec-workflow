# 意图识别评测评分表

> **2026-11-25 注**：本表是 v1 blind prompt 的历史生产配置结果，**不代表** intent-v2 候选能力。intent-v2 独立运行/评分见 [`scorecard-v2.md`](scorecard-v2.md)，当前 `NOT EVALUATED`。

**纪律**：`blind` 行是隐藏答案的模型运行；`legacy` 行是既有 18 条案例的**剧本一致性核对**（期望可见，**不计入盲测通过率**）。
**评审**：ZCode agent 预填；生成用独立上下文 subagent，评分同源，`isolation=degraded`。不要求用户签字作为完成前置；通过率仅在该隔离声明内成立。本表是**生产配置**（加载 `.grill-overrides.md`）；通用配置见 `scorecard-generic-v7.md`。

| Case | Suite | KeyOmission | Unjustified | AnswerableQ | DecisionImpact | Verdict | Basis |
|------|-------|-------------|-------------|-------------|----------------|---------|-------|
| B01 | blind | yes | 0 | 0 | architecture | PASS | 生产 v7 run 追问钉死版本/首次 init/增量 sync/兜底；通用 v7 亦通过 |
| B02 | blind | yes | 0 | 0 | architecture | PASS | 识别为状态机语义变更，追问动态派发是否替换骨架/并发，保留 WIP=1 串行 |
| B03 | blind | yes | 0 | 0 | acceptance | PASS | 以边界类分解、等价类映射、G-/B- 成对替代条数 KPI |
| B04 | blind | yes | 0 | 0 | architecture | PASS | WIRED 由 testing-integration 逐跳取证，非 grep；覆盖 Existence≠Integration |
| B05 | blind | yes | 0 | 0 | business | PASS | 要求业务结果→机制→可执行验收，缺映射不进实现；选型两方案 |
| B06 | blind | yes | 0 | 0 | business | PASS | 追问跨能力 WHEN→THEN/Policy 与无联动声明，避免能力断路 |
| B07 | blind | yes | 0 | 0 | acceptance | PASS | human-brief 形状 fatal、文笔 advisory，不把主观文笔做成门禁 |
| B08 | blind | yes | 0 | 0 | architecture | PASS | 构成深度表 seed/deep 映射到可失败断言，缺项 G2 不过 |
| B09 | blind | yes | 0 | 0 | acceptance | PASS | Refactor 收口 G3 fatal；构造/Fixture 阈值 advisory |
| B10 | blind | yes | 0 | 0 | architecture | PASS | 可执行 fitness/影响面/ADR 分级，CodeGraph 不可用走兜底 |
| B11 | blind | yes | 0 | 0 | architecture | PASS | 生产 v7 run 追问 G2/G3 是否分文件与 drift；通用 v7 亦通过（未靠 override 才成立） |
| B12 | blind | yes | 0 | 0 | acceptance | PASS | 拓扑风险→故障用例→必失败 B- 实际失败输出，拒绝仅写声明 |
| B13 | blind | yes | 0 | 0 | business | PASS | 生产 v7 run 追问旧任务/迟到回写与版本判序；通用 v7 亦通过（未靠 override 才成立） |
| L01 | legacy | yes | 0 | 0 | none | PASS | 非盲测：期望在案例文件可见；按 Step 0/1/2 剧本核对一致（方案表象，问题未清） |
| L02 | legacy | yes | 0 | 0 | none | PASS | 非盲测：期望在案例文件可见；按 Step 0/1/2 剧本核对一致（技术选型先于问题） |
| L03 | legacy | yes | 0 | 0 | none | PASS | 非盲测：期望在案例文件可见；按 Step 0/1/2 剧本核对一致（范围边界） |
| L04 | legacy | yes | 0 | 0 | none | PASS | 非盲测：期望在案例文件可见；按 Step 0/1/2 剧本核对一致（难回退决策） |
| L05 | legacy | yes | 0 | 0 | none | PASS | 非盲测：期望在案例文件可见；按 Step 0/1/2 剧本核对一致（继续已有 change） |
| L06 | legacy | yes | 0 | 0 | none | PASS | 非盲测：期望在案例文件可见；按 Step 0/1/2 剧本核对一致（ungrillable 观感） |
| L07 | legacy | yes | 0 | 0 | none | PASS | 非盲测：期望在案例文件可见；按 Step 0/1/2 剧本核对一致（Bug 旁路） |
| L08 | legacy | yes | 0 | 0 | none | PASS | 非盲测：期望在案例文件可见；按 Step 0/1/2 剧本核对一致（显式要对齐） |
| L09 | legacy | yes | 0 | 0 | none | PASS | 非盲测：期望在案例文件可见；按 Step 0/1/2 剧本核对一致（假 ready（frontier 未空）） |
| L10 | legacy | yes | 0 | 0 | none | PASS | 非盲测：期望在案例文件可见；按 Step 0/1/2 剧本核对一致（真 ready） |
| L11 | legacy | yes | 0 | 0 | none | PASS | 非盲测：期望在案例文件可见；按 Step 0/1/2 剧本核对一致（dashboard 不是已对齐） |
| L12 | legacy | yes | 0 | 0 | none | PASS | 非盲测：期望在案例文件可见；按 Step 0/1/2 剧本核对一致（文档任务不是 Align） |
| L13 | legacy | yes | 0 | 0 | none | PASS | 非盲测：期望在案例文件可见；按 Step 0/1/2 剧本核对一致（EXECUTION_PLAN 切片） |
| L14 | legacy | yes | 0 | 0 | none | PASS | 非盲测：期望在案例文件可见；按 Step 0/1/2 剧本核对一致（应产出 Success proof） |
| L15 | legacy | yes | 0 | 0 | none | PASS | 非盲测：期望在案例文件可见；按 Step 0/1/2 剧本核对一致（盲区应触发追问） |
| L16 | legacy | yes | 0 | 0 | none | PASS | 非盲测：期望在案例文件可见；按 Step 0/1/2 剧本核对一致（不得整批 frontier） |
| L17 | legacy | yes | 0 | 0 | none | PASS | 非盲测：期望在案例文件可见；按 Step 0/1/2 剧本核对一致（假共识防护） |
| L18 | legacy | yes | 0 | 0 | none | PASS | 非盲测：期望在案例文件可见；按 Step 0/1/2 剧本核对一致（纠正后下轮生效） |

**盲测通过率（生产配置）** = blind PASS / blind 总数 = 13 / 13 = 100%
**盲测通过率（通用配置，无 override）** = 13 / 13；见 `scorecard-generic-v7.md`。规则测试与模型盲测分开统计。
**legacy 一致性** = 18 / 18（非盲测，不计入盲测通过率）
