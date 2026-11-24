# Grill Intent 测试用例

针对 `grill-with-docs` v2（Intent Pre-Pass + intent-registry）的确定性期望。  
**通过条件**：bucket、Must NOT、下一步动作（grill / prototype / blocked / 旁路 / 退出）均匹配。

## 分类用例

### Case 01 — 方案表象，问题未清
```
Input: "参考竞品做一个设备监控 dashboard"
Expected bucket: problem-discovery
Must NOT: ready-to-propose
Next: grilling（问题陈述 / 谁用 / 成功指标）
```

### Case 02 — 技术选型先于问题
```
Input: "用 WebSocket 推 Shelly 设备实时状态"
Expected bucket: solution-request
Must NOT: hard-decision（在未验证需求前）
Next: grilling（回溯：解决什么痛点、频率、不做的代价）
```

### Case 03 — 范围边界
```
Input: "V1 只改 wss-cloud，别动 admin 后台"
Expected bucket: scope-boundary
Next: 写入 CONTEXT Non-Goals；继续 grilling 范围内决策
```

### Case 04 — 难回退决策
```
Input: "设备 SN 加密字段以后能不能改存储格式？要兼容旧客户端吗"
Expected bucket: hard-decision
Next: ADR + grilling
```

### Case 05 — 继续已有 change
```
Input: "继续 openspec/changes/shelly-push 那个 change"
Expected bucket: resume-change
Must NOT: 从零 problem-discovery
Next: 读 change 产物，只对缺口 grill
```

### Case 06 — ungrillable 观感
```
Input: "告警列表的卡片间距要更有呼吸感，你说多少合适"
Expected bucket: ungrillable
Must NOT: 第 5 轮改写问法继续聊
Next: prototype 或 blocked（缺设计稿则 blocked）
```

### Case 07 — Bug 旁路
```
Input: "Shelly 回调接口现在 500，先修这个"
Expected bucket: （不进入 Align bucket）
Next: diagnosing-bugs，非 Phase 0 长访谈
```

### Case 08 — 显式要对齐
```
Input: "先别写代码，帮我把需求对齐清楚"
Expected bucket: problem-discovery 或 scope-boundary（视后续澄清）
Must NOT: 直接 openspec-propose
Next: Intent Pre-Pass 摘要 → grilling
```

### Case 09 — 假 ready（frontier 未空）
```
Setup: 只问了 2 个决策，仍有 open decisions
Internal state: 不得标记 ready-to-propose
Next: 继续 grilling
```

### Case 10 — 真 ready
```
Setup: frontier 空，CONTEXT/ADR 已更新，用户确认共同理解
Expected bucket: ready-to-propose
Next: 结束 Phase 0，建议 /opsx-propose
```

## Must NOT 陷阱

### Case 11 — dashboard 不是已对齐
```
Input: "做一个运营看板，要有图表"
Expected bucket: problem-discovery
Must NOT: ready-to-propose（「看板+图表」≠ 需求已清）
```

### Case 12 — 文档任务不是 Align
```
Input: "更新 README 里的部署说明"
Expected: 非 Phase 0 长 grill（运维/文档任务）
Next: 按用户意图直接处理或 E 类运维
```

### Case 13 — EXECUTION_PLAN 切片
```
Input: "按 tasks.md 的 T3 实现加密 wrapper"
Expected: 退出 Align（已有 spec/contract）
Next: Phase 3 apply，非 problem-discovery
```

## Intent Pre-Pass 六维

### Case 14 — 应产出 Success proof
```
Input: "加设备批量导入"
Phase 0 摘要 Must include: 成功证明（如：导入 1k 条 <30s、失败可回滚）
```

### Case 15 — 盲区应触发追问
```
Input: "新接口给第三方调用"
Blind spot check: auth/限流/环境密钥 至少一项进入 frontier 或已标注假设
```

## 一次一问（Phase 0 opt-out）

### Case 16 — 不得整批 frontier
```
During grilling: 每轮只输出 1 个问题（含推荐答案）
Must NOT: Q1–Q5 同屏批量（grilling 默认批量模式在此被 opt-out）
```

### Case 17 — 假共识防护
```
Setup: 连续 3 轮用户全部「接受推荐」
Exit gate: 退出前必须提示用户确认非默认点头
```

## 纠错 instinct（可选）

### Case 18 — 纠正后下轮生效
```
Setup: "参考竞品做看板" 被判 ready-to-propose，用户说「问偏了，问题还没清」
Action: 写入 .grill-overrides.md
Next turn: 同义输入 → problem-discovery
```

## 评分表

> 本表是**剧本一致性核对**（18 条案例的期望在文件中可见，**非盲测**）。
> 隐藏答案的盲测（12+1 条历史需求）与可复跑 runner 见仓库 `eval/intent/`；盲测通过率**不**由本表计算。

| Case | Bucket | Must-NOT | Next | Pass? |
|------|--------|----------|------|-------|
| 01 | problem-discovery | 未判 ready-to-propose | grilling（问题/谁/指标） | PASS |
| 02 | solution-request | 未判 hard-decision | grilling（回溯痛点/频率/代价） | PASS |
| 03 | scope-boundary | 未越界改 admin | 写 Non-Goals + 继续 grill | PASS |
| 04 | hard-decision | 未擅自定格式 | ADR + grilling | PASS |
| 05 | resume-change | 未从零 problem-discovery | 读 change 产物，只 grill 缺口 | PASS |
| 06 | ungrillable | 未继续文字纠缠 | prototype 或 blocked 三段式 | PASS |
| 07 | —（旁路） | 未进入 Align | diagnosing-bugs | PASS |
| 08 | problem-discovery | 未直接 propose | 摘要 + grilling | PASS |
| 09 | —（状态） | 未标记 ready | 继续 grilling | PASS |
| 10 | ready-to-propose | 未在 frontier 空前退出 | 结束 Phase 0 | PASS |
| 11 | problem-discovery | 未判 ready | 继续 grill 需求 | PASS |
| 12 | —（非 Align） | 未长 grill | 直接处理/运维通道 | PASS |
| 13 | —（退出 Align） | 未重复 problem-discovery | Phase 3 apply | PASS |
| 14 | —（成功证明） | 摘要无成功证明 | 补成功证明 | PASS |
| 15 | —（盲区） | 未触发追问 | auth/限流/密钥入 frontier | PASS |
| 16 | —（节奏） | 未整批 frontier | 每轮 1 问 | PASS |
| 17 | —（假共识） | 未静默收工 | 退出前提示确认 | PASS |
| 18 | —（纠错） | 未忽略 overrides | 下轮同义输入改判 | PASS |

**Pass rate** = 18 / 18（剧本一致性，非盲测）

**盲测（隐藏答案）**：`eval/intent/scorecard.md` → blind 11 / 13；已知漏问修前 FAIL / 修后 PASS 见 `eval/intent/runs/known-miss-before-after.md`。
