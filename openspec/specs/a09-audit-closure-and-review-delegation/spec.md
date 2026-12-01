# a09-audit-closure-and-review-delegation

## Requirement

系统必须支持旧 decision store 的签名迁移、challenge 复核、归档 change 的显式校验，以及无记忆子代理审核的 L3 授权与报告字段。

## Validation Matrix

| 验证项 ID | 方式 | 通过判据 | 证据 | 阶段/角色 | 分级 |
|---|---|---|---|---|---|
| A09-1 重签可验证 | `decision_ctl verify` | 带 key verified true | `evidence/a09-decision-resign.json` | Phase 3 / testing-integration | fatal |
| A09-2 challenge 持久化 | 单元测试 | 缺/错 challenge 拒绝 | `tests/test_unified_decision.py` | Phase 3 / testing-integration | fatal |
| A09-3 归档校验 | `verify.py archive` | PASS | 命令输出 | Phase 4 / engineering-code-reviewer | fatal |
| A09-4 无记忆授权 | L3 decision + report fields | 字段齐全且 identity true | `dec-e1b38` | Phase 4 / engineering-code-reviewer | fatal |
| A09-5 overlay | 哈希对账 | 旧文件未改且标历史 | `evidence/a09-supersession.json` | Phase 4 / engineering-code-reviewer | fatal |

## Definition of Done

- [ ] 上述 Validation Matrix 全部有证据
- [ ] 旧决策库带 key `verify` 为 true
- [ ] `verify.py archive` 对旧归档 PASS
- [ ] A09 复审报告按 delegated 字段记录
- [ ] 运行时副本已同步，且其派生标记的 `revision` 已更新；未获用户授权时显式声明「运行时副本未同步 ⇒ 运行时不生效（死文档状态）」
