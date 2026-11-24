# Clarify: verify-summary-not-evaluated

**Change**: `verify-summary-not-evaluated`
**Owner**: product-manager
**状态**: dor-ready

## 0. 需求画像

| 字段 | 值 |
|------|-----|
| 需求类型 | enhancement |
| 变更面 | integration |
| 风险等级 | medium |
| 未知度 | low |
| 必答维度 | 功能范围与行为, 非功能质量属性, 边界与失败处理, 约束与权衡, 完成信号 |
| 可 N/A 维度及理由 | 交互与 UX 流程: 无 UI；领域与数据模型: 无持久化实体；集成与外部依赖: 无外部依赖 |
| 本轮问题预算 | 6 |
| 停止条件 | 必答维度 Clear 或 Missing 已处置；预算耗尽则 escalate |

## 0′. 方向锚

| 项 | 内容 | 来源（用户/假设） |
|----|------|-------------------|
| 谁 + 场景 | 维护者在干净克隆或空闲仓库运行 `verify.py all`，需要知道业务门禁到底有没有被评估 | 用户 |
| 成功标准（可度量） | 无活动 change 时业务段输出 NOT EVALUATED 且退出 2；有活动 change 且全过时两组 pass 且退出 0；任一 FAIL 退出 1 | 用户 |
| 非目标 | 不改 CI 工作流文件；不改 G0–G5 分级；不新增子命令；不引入 WARN | 用户 |
| 硬约束 | SKIP 不计通过；per-check 判定不变；命令表保持 42/42；JSON 与文本同返回码 | 用户 |

## 1. 需求对象卡

| 字段 | 内容 |
|------|------|
| 角色 | 仓库维护者 / CI 编排者 |
| 任务/旅程 | 运行 `all` → 读分组结论 → 据退出码决定是否放行 |
| 数据与实体 | 检查行（check / status）、分组集合、计数、退出码 |
| 接口/集成 | 人类摘要与 `--json` 两个出口 |
| 质量属性 | 诚实性（不把未评估说成通过）、可复算、向后兼容既有键 |
| 约束 | 不新增状态；不改既有判定；不改命令表 |
| 未知 | 无阻断未知；既有 CI 是否消费退出码见假设 A2 |

## 1′. 需求条目

| REQ-ID | 需求陈述 | 来源（用户/推断/假设） | 优先级 | 验收信号 | 状态 |
|--------|----------|------------------------|--------|----------|------|
| REQ-TRI | 分组三态判定 | 用户 | P0 | 空组/全 SKIP/有 PASS 三种输入得到三种状态 | decided |
| REQ-NEV | 空组或全 SKIP ⇒ NOT EVALUATED | 用户 | P0 | 输出含 NOT EVALUATED 且不含该组 pass | decided |
| REQ-EXIT | 退出码 0/1/2 且 FAIL 优先 | 用户 | P0 | 四种夹具退出码符合表 | decided |
| REQ-JSON | JSON 含 overall 与 segments | 用户 | P0 | 字段齐全且与文本一致 | decided |
| REQ-SELF | 量具自证新增五类断言 | 用户 | P0 | selftest 输出新增断言行且退出 0 | decided |
| REQ-DOC | 四份规则层文档同步 | 用户 | P0 | 四份文档均含新语义 | decided |
| REQ-COPY | 运行时副本 revision 同步 | 用户 | P0 | revision / copies 均 PASS | decided |
| REQ-GUARD | 既有判定与命令表不变（空闲态业务检查收敛为 SKIP 除外） | 用户 | P0 | commands 42/42；既有 selftest 全绿 | decided |

## 2. 覆盖网格

> 状态 ∈ {Clear, Partial, Missing}。适用性 ∈ {必答, 条件, N/A}。

| # | 维度 | 检查点 | 适用性 | 状态 | 证据/处置 |
|---|------|--------|--------|------|-----------|
| 1 | 功能范围与行为 | 仅改汇总出口与空闲态分支；检查名单不变 | 必答 | Clear | proposal §2；design 候选 A |
| 2 | 领域与数据模型 | 无持久化实体；检查行是内存结构 | N/A | Clear | N/A: 无数据库/文件状态 |
| 3 | 交互与 UX 流程 | 无 UI；人类输出仅多一行未评估标签 | N/A | Clear | N/A: 无前端/无新页面 |
| 4 | 非功能质量属性 | 汇总为 O(n) 行遍历；不引入依赖 | 必答 | Clear | design QAS-PERF；selftest 运行时间 |
| 5 | 集成与外部依赖 | 无外部服务；只改标准库代码 | 条件 | Clear | design §结构；无网络调用 |
| 6 | 边界与失败处理 | 空组、全 SKIP、FAIL+未评估并存 | 必答 | Clear | test-strategy §4′；selftest 四夹具 |
| 7 | 约束与权衡 | 退出码 2 会改变既有 CI 预期 | 必答 | Clear | proposal §4；clarify Q2 |
| 8 | 术语与一致性 | 新术语 NOT EVALUATED 入词汇表 | 条件 | Clear | glossary 新增词条 |
| 9 | 完成信号 | 干净态退出 2；活动态业务段 pass；selftest 绿 | 条件 | Clear | evidence/verify-all.txt |
| 10 | 占位符/模糊表述 | 全文无角度括号占位；N/A 均附理由 | 必答 | Clear | 全文检索无 `<…>` 占位 |

## 2′. 歧义扫描

| # | 歧义类 | 候选缺口（原文 / 代码事实） | 为何两者都合理 | 变成例子（WHEN…THEN…） | 处置（Q-id / A-id / 接受） |
|---|--------|------------------------------|----------------|------------------------|---------------------------|
| 1 | 边界 | 「空组」是否包含「有行但全 SKIP」 | 字面空 vs 语义无评估 | WHEN 组内 20 项全 SKIP THEN 视为未评估 | Q1 |
| 2 | 失败语义 | FAIL 与未评估同时存在时退出几 | 未评估优先 vs 失败优先 | WHEN 业务段 1 FAIL 且另一段未评估 THEN 退出 1 | Q3 |
| 3 | 度量 | 「至少有 1 个非 SKIP 就 pass」是否把 SKIP 混入 | 有 PASS 也有 SKIP vs 只有 PASS | WHEN 组内 1 PASS + 1 SKIP THEN 该组 pass | Q4 |
| 4 | 所有权 | JSON 与文本谁定义退出码 | 两处各自计算 vs 单一出口 | WHEN JSON 与文本同输入 THEN 两者返回码相等 | A1 |

## 2″. 示例映射

| 规则 ID | 规则（一句话） | 例子（WHEN…THEN…） | 待决问题 | 落到（Q-id / AS-id / Non-Goal） |
|---------|----------------|-------------------|----------|--------------------------------|
| REQ-TRI | 分组三态由「有无 FAIL / 有无非 SKIP」决定 | WHEN 组内 0 FAIL 且 0 非 SKIP THEN 状态 not_evaluated | 无 | AS-TRI-01 |
| REQ-NEV | 未评估不得说成通过 | WHEN 业务段全 SKIP THEN 输出 NOT EVALUATED | 无 | Q1 |
| REQ-EXIT | FAIL 优先 | WHEN 另一段未评估且本段 FAIL THEN 退出 1 | 无 | Q3 |
| REQ-JSON | JSON 与文本同语义 | WHEN 文本退出 2 THEN JSON overall=not_evaluated 且返回 2 | 无 | AS-JSON-01 |
| REQ-SELF | 自证覆盖五类 | WHEN 运行 selftest THEN 出现「分组三态」断言行 | 无 | AS-SELF-01 |
| REQ-DOC | 四份文档同步 | WHEN 检索 NOT EVALUATED THEN 四份文档均命中 | 无 | AS-DOC-01 |
| REQ-COPY | 副本 revision 同步 | WHEN 运行 revision/copies THEN 均 PASS | 无 | AS-COPY-01 |
| REQ-GUARD | 既有判定不变 | WHEN 运行 commands THEN 42/42 | 无 | AS-GUARD-01 |

## 3. 问题卡

| ID | 问题 | 改变的决策 | 影响产物 | 影响(1-5) | 不确定(1-5) | 分数 | 选 A 的后果 | 选 B 的后果 | 回答 | 来源 | 默认假设（若用户不答） | 优先级 |
|----|------|------------|----------|-----------|-------------|------|-------------|-------------|------|------|------------------------|--------|
| Q1 | 「空组」指字面无行，还是也含全 SKIP | 未评估判定 | design / selftest / spec | 5 | 1 | 5 | 全 SKIP 也判未评估，语义诚实 | 全 SKIP 仍算有评估，可能假 pass | 空组与全 SKIP 都算未评估 | 用户明确 | 默认两者都算 | P0 |
| Q2 | 退出码 2 是否可接受 | 对外兼容 | 文档 / CI 说明 | 4 | 2 | 8 | CI 可区分未评估 | 兼容但继续假 pass | 接受 2；文档明写 CI 不得当 pass | 用户明确 | 默认接受 2 | P0 |
| Q3 | FAIL 与未评估并存时谁优先 | 退出码 | spec / selftest | 5 | 1 | 5 | 失败优先，退出 1 | 未评估优先，掩盖失败 | FAIL 优先 | 用户明确 | 默认 FAIL 优先 | P0 |
| Q4 | PASS+SKIP 是否算 pass | 分组判定 | spec / selftest | 4 | 1 | 4 | 有非 SKIP 即 pass | 必须全 PASS 才 pass | 有至少 1 个非 SKIP 且 0 FAIL 即 pass | 用户明确 | 默认算 pass | P1 |

## 4. 假设

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | JSON 与文本可共用同一退出码函数 | 现有 `emit_json` 与 `print_summary` 同源 Report | 两出口分叉，自动化误判 | selftest JSON 对齐断言 | verify-maintainer | validated | 2026-11-24 |
| A2 | 现有 CI 尚未把退出 0 当唯一绿灯，或可同步更新 | 仓库内无 `.github/workflows` 引用 verify | 升级后 CI 误判 | `rg "verify.py all" .github scripts` 核对 | verify-maintainer | validated | 2026-11-24 |
| A3 | 空闲态业务检查可安全收敛为 SKIP | 这些检查的对象就是活动 change | 接线漂移延迟暴露 | 登记为已知风险并由活动态 `all` 覆盖 | architect | open | 2026-12-31 |

## 5. 决策账本

| ID | 决策 | 结论 | 来源 | 影响产物 | 状态 |
|----|------|------|------|----------|------|
| D1 | 分组状态 | 三态 pass / fail / not_evaluated | 用户（Q1） | spec / design / selftest | decided |
| D2 | 退出码 | 0 / 1 / 2，FAIL 优先 | 用户（Q2/Q3） | spec / 文档 | decided |
| D3 | 空组判定 | 空组与全 SKIP 同为未评估 | 用户（Q1） | spec / selftest | decided |
| D4 | PASS+SKIP | 有非 SKIP 且 0 FAIL 即 pass | 用户（Q4） | spec / selftest | decided |
| D5 | 空闲态检查 | 业务段检查统一 SKIP | 架构裁定 | design / contract | decided |

## 6. DoR

- [x] 网格无未处置 Missing
- [x] 高影响问题已关闭
- [x] 假设有影响与验证
- [x] 验收可测
- [x] 非目标明确
- [x] 决策账本可追溯
- [x] 需求画像已定
- [x] REQ 条目已编号

## 7. 问题召回双统计

| 指标 | 计数 | 清单（可写「无」） |
|------|------|-------------------|
| 漏问 | 0（已核对） | 无 |
| 加戏 | 0（已核对） | 无 |
