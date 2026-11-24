# Proposal: topology-fault-derivation

## Why

流水线对「高并发 / 跨进程 / 跨能力」类拓扑已有交付链与闭环门闩，但**缺测试策略层的故障推导**：实现票与 AS 往往只覆盖快乐路径与静态边界，对 Flaky、时钟、多实例、顺序出口、死信、投递语义等故障面没有强制清单。Change C 把 **7 信号表 + 反向校验** 固化为模板与 `fault-derivation` advisory 机械核，并把 Phase 3 出口 fatal 形状从 5 扩到 6（新增「拓扑故障推导对齐」）。

## What Changes

### 1.0 模板与样本指针
- `templates/test-strategy.md` 增 §4′（S1–S7）与 §4″（反向校验表）
- `templates/acceptance-samples.md` / `templates/execution-contract.md` 增加指针节（不复制表体）

### 1.1 校验器与规则接线
- `scripts/verify.py` 新增 `fault-derivation` 子命令（默认 ADVISORY；`--strict` 升 FAIL）
- 接入 `ALL_CHECKS` / selftest 三负样本 / 命令表双向差集
- `AGENTS.md` advisory 扩为 12；Phase 3 出口 fatal 形状 5→6
- `WORKFLOW.md` 命令表 + Phase 3 检查项；`docs/glossary.md` 三术语

### 1.2 运行时副本
- 规则变更类 change：运行时副本派生标记 `revision` 与规则集当前 revision 对齐

## Out of Scope

| 条目 | 理由 |
|------|------|
| Temporal / 工作流引擎接入 | 本 change 只做策略与机械核，不引入运行时编排依赖 |
| 把 `fault-derivation` 默认升为 FAIL | 保持 ADVISORY；仅 `--strict` 升 FAIL |
| 改写上游 `tdd` / `implement` 技能正文 | 规则层有意覆盖，不改字节 |
| Change E dogfood | 独立后续 change |

## Capabilities

### New Capabilities
- `fault-derivation`: 拓扑故障推导（7 信号 + 反向校验）的模板形状与 advisory 机械核

### Modified Capabilities
- （无既有 capability delta；本 change 为规则集增量）

## Impact

- 目标项目在 Phase 1 填 `test-strategy` 时须齐备 §4′/§4″（或合法整表 N/A）
- Phase 3 G3 新增「拓扑故障推导对齐」fatal 形状核对入口
- 校验器子命令集合 +1（命令表须保持双向差集为空）

## 跨能力业务交互

| WHEN | THEN | Policy |
|------|------|--------|
| Phase 1 写出含并发/跨进程路径的 design + test-strategy | Phase 2/3 可对 §4′/§4″ 做形状与对齐核对 | `fault-derivation` ADVISORY；G3 fatal 形状第 6 项 |
| selftest 注入缺行/缺反向/非法枚举 | `fault-derivation` 检出 FAIL（strict） | Maker≠Checker：自测负样本 ≠ 生产 change 自判 pass |

## 人读摘要入口

见同目录 `human-brief.md`。
