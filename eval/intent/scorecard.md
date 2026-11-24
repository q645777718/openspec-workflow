# 意图识别评测评分表

**纪律**：`blind` 行是隐藏答案的模型运行；`legacy` 行是既有 18 条案例的**剧本一致性核对**（期望可见，**不计入盲测通过率**）。
**评审**：ZCode agent 预填；人工签核：待用户签字。通过率仅在签核范围内成立。

| Case | Suite | KeyOmission | Unjustified | AnswerableQ | DecisionImpact | Verdict | Basis |
|------|-------|-------------|-------------|-------------|----------------|---------|-------|
| B01 | blind | no | 0 | 0 | architecture | FAIL | 只问影响面覆盖哪几栏；未问版本钉死/迁移/增量同步（历史关键澄清），故判 FAIL |
| B02 | blind | yes | 0 | 0 | architecture | PASS | 识别 solution-request 并问出 Command 式/串行边界，与历史决策一致 |
| B03 | blind | yes | 0 | 0 | acceptance | PASS | 问出完备度判据（清单/映射/探针），未采纳 100 用例 KPI |
| B04 | blind | yes | 0 | 0 | architecture | PASS | 问出闭环判定口径，覆盖 Existence≠Integration |
| B05 | blind | yes | 0 | 0 | business | PASS | 问出深度判据并声明构成深度表不得替代主路径 |
| B06 | blind | yes | 0 | 0 | business | PASS | 把问题落到能力边界与 WHEN→THEN，而非接口清单 |
| B07 | blind | yes | 0 | 0 | acceptance | PASS | 问读者与扫读节，形状 fatal/文笔 advisory 一致 |
| B08 | blind | yes | 0 | 0 | architecture | PASS | 定位构成层×深浅裁决，未误判为 prompt 问题 |
| B09 | blind | yes | 0 | 0 | acceptance | PASS | 问 Refactor 收口判据并约束构造/夹具 |
| B10 | blind | yes | 0 | 0 | architecture | PASS | 要求命令+阈值与 Seam 证据，拒绝人工对照 |
| B11 | blind | no | 0 | 0 | architecture | FAIL | 只问画像维度；未问追溯落点分文件（G2/G3 防 drift）与不升 fatal 的边界 |
| B12 | blind | yes | 0 | 0 | acceptance | PASS | 问七信号与可观察断言，禁止 sleep 猜时序 |
| B13 | blind | yes | 0 | 0 | business | PASS | 修后追问旧事件覆盖新状态（反例 B-OE-STALE） |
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

**盲测通过率** = blind PASS / blind 总数 = 11 / 13 = 84.6%
**legacy 一致性** = 18 / 18（非盲测，不计入盲测通过率）
