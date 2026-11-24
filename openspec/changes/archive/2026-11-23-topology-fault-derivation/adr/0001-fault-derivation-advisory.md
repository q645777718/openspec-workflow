# ADR-0001: fault-derivation 默认 ADVISORY

## Status
Accepted

## Context
拓扑故障推导需要机械核，但多数存量 change 尚未填 §4′；若默认 FAIL 会大面积挡流水线。

## Decision
`fault-derivation` 默认 ADVISORY；`--strict` 升 FAIL；Phase 3 出口增加 fatal *形状* 核对项（对齐），不改变默认分级。

## Consequences
- 必须在台账/证据记录 advisory 结论
- dogfood change（E）可再评估是否升默认

## Revisit Triggers
- 连续两个目标项目 change 因缺 §4′ 漏测上线
- Change E dogfood 结论要求升默认 FAIL
