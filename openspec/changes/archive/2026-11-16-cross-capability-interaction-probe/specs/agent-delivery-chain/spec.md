# Delta: agent-delivery-chain（cross-capability-interaction-probe）

## MODIFIED Requirements

### R1 需求拆解出口

系统 SHALL 要求 Phase 0 需求拆解至少含：**跨能力业务交互**（WHEN→THEN 表，或合法「无跨能力联动」声明含理由），以及既有业务点、接口清单、约束、风险与需求源模式声明。多能力却既无交互行又无无联动声明时 MUST NOT 宣称 G0 对齐结束。

### R8 机械门禁

系统 SHALL 在交付链机械检查中核对：需求拆解模板含跨能力交互节字段；活动 change 的拆解文件满足交互表数据行或无联动声明形状；失败输出含错误原因与修复提示。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 | 分级 |
|-----------|--------|----------|----------|----------|------|
| ADC-R1-1 | 需求拆解出口含跨能力交互成文 | 静态检索规程与模板 | 命中跨能力业务交互/WHEN/THEN/无跨能力联动与需求源模式 | G2 | fatal |
| ADC-R8-1 | 交付链机械检查含交互形状 | 命令：delivery-chain | 好样本 PASS；空交互活动拆解 FAIL 且含 FIX | G3 | fatal |

## Definition of Done

- [x] R1/R8 增量已写入权威源与共享规约
- [x] **运行时副本已同步，且其派生标记的 `revision` 已更新**
- [x] 双向样本与可证伪证据齐备
- [x] 本 change fatal 验证项通过；advisory 已记录
- [x] 范围未超出 proposal Non-Goals

## Test Strategy

### 双向样本（good / bad）

| ID | 必过 G（构造） | 必失败 B（构造） |
|----|----------------|------------------|
| G-ADC-R1-1 / B-ADC-R1-1 | 模板含跨能力交互节全字段 | 删除「跨能力业务交互」节 |
| G-ADC-R8-1 / B-ADC-R8-1 | 活动拆解含 IX 行 → delivery-chain PASS | 清空 IX 且无无联动勾选 → FAIL |

### 既有验证项缺口登记

- ADC-R2-1…ADC-R9-1 等未改行：不追溯。触发条件 = 其下次被修改。
