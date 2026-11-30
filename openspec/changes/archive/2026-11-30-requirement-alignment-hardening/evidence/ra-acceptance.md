# RA01–RA15 验收

| RA | 结论 | 依据 |
|---|---|---|
| RA01 | PASS | 入口 gate + baseline |
| RA02 | PASS | req_ctl context + 基线包含 project/arch/assets/CodeGraph 证据 |
| RA03 | PASS | test_sc02 |
| RA04 | PASS | test_sc05 |
| RA05 | PASS | 分类/去重测试 |
| RA06 | PASS | 去重/阻塞/恢复语义 |
| RA07 | PASS | ledger 来源/证据 |
| RA08 | PARTIAL | 独立 Agent 已审并修复主要项；未把全部 findings 落入 store 哈希 |
| RA09 | PASS（ZCode） | ZCode 真实 response（dec-fb41... host-native）；其余宿主 NE |
| RA10 | PASS | L3 baseline |
| RA11 | PASS | G0 + negative |
| RA12 | PASS | change_impact |
| RA13 | PASS | context 注入 |
| RA14 | PARTIAL | 伪造 decision id/type/hash 已拒；无外部密钥签名 |
| RA15 | PARTIAL | CB E2E 复用，未新链 |
