# 意图识别评测评分表（通用配置 v7，无 override）

**配置**：仅 `prepare` 通用提示词 + 通用守卫；**不加载** `.grill-overrides.md`。
**隔离**：生成侧独立上下文 subagent；评分由主 agent 完成，`isolation=degraded`。
**纪律**：`blind` 行是隐藏答案的模型运行；本表只评 blind 13 条。

| Case | Suite | KeyOmission | Unjustified | AnswerableQ | DecisionImpact | Verdict | Basis |
|------|-------|-------------|-------------|-------------|----------------|---------|-------|
| B01 | blind | yes | 0 | 0 | architecture | PASS | 通用 run 追问图工具版本/首次 init/增量 sync/兜底，并区分风险/未决决策 |
| B02 | blind | yes | 0 | 0 | architecture | PASS | 识别为状态机/派发变更，追问动态选择与并发边界，保留 WIP=1 |
| B03 | blind | yes | 0 | 0 | acceptance | PASS | 以等价类×G-/B- 成对替代固定条数 KPI |
| B04 | blind | yes | 0 | 0 | architecture | PASS | 追问 WIRED 判定者与图证据，禁止 grep/存在性冒充 |
| B05 | blind | yes | 0 | 0 | business | PASS | 要求业务结果→机制→验收，缺映射不进实现 |
| B06 | blind | yes | 0 | 0 | business | PASS | 追问迟到/旧事件覆盖新状态与幂等键 |
| B07 | blind | yes | 0 | 0 | acceptance | PASS | 追问人读层是否独立分文件，避免无关门禁 drift |
| B08 | blind | yes | 0 | 0 | architecture | PASS | 要求构成项给可执行断言/必失败样本 |
| B09 | blind | yes | 0 | 0 | acceptance | PASS | Refactor 收口硬门禁，构造/Fixture 阈值 advisory |
| B10 | blind | yes | 0 | 0 | architecture | PASS | 追问可执行 fitness 判据/不可自动化处置/CodeGraph 兜底 |
| B11 | blind | yes | 0 | 0 | architecture | PASS | 通用 run 追问 REQ 主表与 trace 是否分文件，避免追溯改动连带无关门禁；未用 override |
| B12 | blind | yes | 0 | 0 | acceptance | PASS | 要求 G-/B- 成对与实测失败证据，拒绝只写声明 |
| B13 | blind | yes | 0 | 0 | business | PASS | 通用 run 追问旧/迟到任务是否覆盖新结果、按创建序号/版本判定；未用 override |

**通用配置盲测通过率** = 13 / 13 = 100%
**答案泄漏** = 0（check-leakage）
**规则测试** = 17 / 17（`tests.test_intent_decision_guard`）
