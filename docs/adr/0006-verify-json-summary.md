# ADR-0006: 校验器增加 `--json` 摘要

- **Status**: accepted
- **Date**: 2026-11-22
- **Deciders**: 架构师 + 实现（本 change）
- **Change**: `verify-json-summary`

## Context

CI 与自动化脚本需要稳定、可解析的校验结果；现有输出只有人类行，自动化解析易受措辞变化影响。

## Decision

在 `Report` 上增加 `json_payload()`，CLI 增加 `--json`；设置后只输出 JSON，退出码保持不变。

## Options Considered

| 选项 | 说明 | 结论 |
|------|------|------|
| A 人类输出后追加 JSON | 改动最小，但解析方需过滤前文 | 否决 |
| B `Report` 序列化 + `--json` | 输出干净、字段稳定 | 采纳 |
| C 独立子命令 | 关注点分离，但入口增多 | 否决 |

## Decision Factors

- 机器可解析性优先；
- 不破坏现有人类输出；
- 不新增依赖；
- 退出码兼容 CI。

## Consequences

- 新增 `pass/fail/skip/rows/change_filter` 字段。
- 后续只能追加字段，不能删除既有键。
- `selftest --json` 不在本次范围。

## Revisit Triggers

- 需要 schema 版本号时；
- 需要只输出计数、不输出 rows 时；
- 多个消费方对字段命名产生冲突时。
