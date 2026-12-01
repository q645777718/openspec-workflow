# a09-audit-closure-and-review-delegation

## Requirement

系统必须支持旧 decision store 的签名迁移、challenge 复核、归档 change 的显式校验，以及无记忆子代理审核的 L3 授权与报告字段。

需求口径以签名基线为准：**REQ-1**（旧 decision store 可用外部 key 重签并验证）、**REQ-2**（归档 change 有显式 verify 入口）。其余为支撑验证项（见 Validation Matrix 的 A09-4 / A09-5）。

## Validation Matrix

| 验证项 ID | 方式 | 通过判据 | 证据（描述，无路径） | 阶段/角色 | 分级 |
|---|---|---|---|---|---|
| A09-1 重签可验证 | 决策库验签 | 带外部 key 时 verified true | 决策库验签记录（带 key） | Phase 3 / testing-integration | fatal |
| A09-2 challenge 绑定 | 决策域单元测试 | 缺 challenge / 错 challenge 必须拒绝 | 决策域单测结果 | Phase 3 / testing-integration | fatal |
| A09-3 归档校验 | 归档校验子命令 | PASS（哈希一致、门禁行成立） | 归档校验输出 | Phase 4 / engineering-code-reviewer | fatal |
| A09-4 无记忆授权（衍生） | L3 decision + 报告字段 | 字段齐全且 identity true | 委派审查记录 | Phase 4 / engineering-code-reviewer | fatal |
| A09-5 overlay 对账（衍生） | 哈希对账 | 旧文件未改且标历史 | overlay 对账记录 | Phase 4 / engineering-code-reviewer | fatal |

## Definition of Done

- [x] 上述 Validation Matrix 全部有证据（单测/验签/归档校验/委派记录/overlay 对账）
- [x] 旧决策库带 key 验签为 true
- [x] 归档校验对旧归档 PASS
- [x] A09 复审报告按 delegated 字段记录
- [x] 运行时副本已同步，且其派生标记的 `revision` 已更新（实测 revision = 668283ec7367，两副本一致，verify.py revision/copies PASS）
