# Assumptions: delta-parity

**Change**: `delta-parity`
**Owner**: engineering-software-architect

> 假设台账。状态域：open | validated | invalidated | expired

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 操作头匹配键（标题归一化）足以定位主 spec 的 R 段 | design §关键设计；主 spec 标题唯一由既有 R 命名惯例保证 | MODIFIED/REMOVED 误定位 ⇒ fail closed 拒绝即可发现 | `pytest -q tests/test_delta_merge.py -k modified` | architect | validated | 2027-01-31 |
| A2 | 全篇重写型 change（存量/兼容路径）不需要自动合并 | hitl 等先例走 INDEX 手工登记 | 若用户要求追溯合并 ⇒ 增量迁移义务重评（改门禁不可消红，须新 change） | `verify.py all`（存量全绿） | architect | validated | 2027-01-31 |
| A3 | ADDED 必须自带 V-ID 行可被作者接受（否则主 spec R↔V 变红） | verify 合并后 R↔V 覆盖核对 | 作者体验变重 ⇒ 文档已写明 + 模板给占位示例 | `pytest -k added_without_matrix_row_rejected` | architect | validated | 2027-01-31 |
