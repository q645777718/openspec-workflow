# Constituent Depth: delta-parity

## 构成层

| 层 ID | 层名 | 深度 | 理由 | upgrade:（shallow 必填） | 证据落点（deep 必填） | VM/DoD 映射（deep 必填） |
|-------|------|------|------|--------------------------|----------------------|--------------------------|
| L1 | 对外契约 | deep | 操作头语法与错误文案是对外契约（错拼头必须点名） | | `tests/test_delta_merge.py::DeltaVerifyTests::test_bad_head_not_silent` | D1 / N1 |
| L2 | 领域/业务逻辑 | deep | 三操作头到本地 R 方言的翻译规则（落号/替换/删除）是本 change 核心 | | `tests/test_delta_merge.py::DeltaMergeTests`（added/modified/removed 三测） | D4–D6 |
| L3 | 持久化 | deep | 合并写入与 INDEX 登记的原子性/幂等性是信任根 | | `::test_atomic_write_no_partial`、`::test_merge_idempotent`、`::test_index_registration_idempotent` | D7 / D9 / N2 |
| L4 | 身份/立场 | shallow | 合并只发生在 osw ship（S6 门禁之后），无新增身份体系；upgrade：无 | upgrade：无 | | |
| L5 | 可观测/运维 | shallow | 合并统计经 ship 输出与 INDEX「结果」列可见，无指标契约；upgrade：接入 CI 报表再补事件 | upgrade：接入 CI 报表时补结构化事件 | | |
| L6 | 评价/样本 | deep | skip_specs 豁免与骨架创建是可测判据 | | `::test_skip_specs_exempt`、`::test_ship_creates_capability_skeleton` | D3 / D7 |
| L7 | 架构加深（可选链接） | N/A | 正交：见 design 候选方案与取舍节 | | | |
