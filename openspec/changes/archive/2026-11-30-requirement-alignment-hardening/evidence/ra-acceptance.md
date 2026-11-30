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
| RA08 | PASS | 独立 review `RV1` + 4 findings（含 1 条 blocking）全量导入 store；基线记录 `finding_ids` / `findings_digest`；blocking 未关时基线被拒，改任一 finding 触发哈希漂移（`tests/test_ra_hardening_closure.py`）。历史 17 条未逐条落库的缺口由本机制关闭；归档基线 v3 已冻结、不可回填，证据见 `evidence/ra08-independent-review.json` |
| RA09 | PASS（ZCode） | ZCode 真实 response（dec-fb41... host-native）；其余宿主 NE |
| RA10 | PASS | L3 baseline |
| RA11 | PASS | G0 + negative |
| RA12 | PASS | change_impact |
| RA13 | PASS | context 注入 |
| RA14 | PASS | 新基线由仓库外 HMAC 密钥签名；篡改后重算明文哈希仍被拒；无密钥时 gate 不 pass（归档 v3 历史基线保持只读）（`SignedBaselineTest` / `SignedGateTest`）。生产密钥由用户放在仓库外并经 `OPENSPEC_REQUIREMENT_HMAC_KEY_FILE` 提供 |
| RA15 | PASS（链） | 新链 `scripts/e2e/ra_full_chain.py`：访谈→独立 findings→blocking 阴性→签名基线→设计→红→绿→知识更新→requirement gate PASS；`evidence/ra15-full-chain.md`。确认环节为 harness `terminal` trust，真实宿主弹窗证据仍归 RA09 |
