# Delta: gate-quality

## ADDED Requirements

### R12 Phase 3 出口增列 Refactor 收口行形状（fatal）

Phase 3 出口检查项**必须**含「Refactor 收口行形状」且标 **fatal**：已完成实现票的台账收口行合规；由收口行核对子命令判定。构造参数软预算**不得**写入本项为 fatal。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 | 分级 |
|-----------|--------|----------|----------|----------|------|
| V2-R12-1 | G3 含收口行 fatal | 检索核对 | Phase 3 出口可检索「Refactor 收口」或子命令名且标 fatal | Phase 2 | fatal |

## Definition of Done

- [ ] Phase 3 出口清单已增列 fatal 项
- [ ] 与 `tdd-loop-readability` R2/R3 一致

## Test Strategy

### 双向样本

- **`G-V2-R12-1`**：Phase 3 出口含 fatal 收口项 ⇒ 通过。
- **`B-V2-R12-1`**：将该项标为 advisory 或删除 ⇒ 不通过。

### 既有缺口登记

- 未改行不追溯。触发条件 = 其下次被修改。
