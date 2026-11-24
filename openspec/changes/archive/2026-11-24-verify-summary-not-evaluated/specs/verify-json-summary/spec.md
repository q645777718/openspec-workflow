---
capability: verify-json-summary
change: verify-summary-not-evaluated
status: spec'd
---

# 规约：verify-json-summary

> 本规约只描述规则与行为；机制术语以词汇表为准。

## Purpose

让校验器在保留人类输出的同时，提供稳定、可解析的机器摘要，供 CI 与自动化脚本消费；摘要必须与文本同语义，能够区分「通过」「失败」「未评估」。

## Requirements

### R1 机器可读摘要

校验器在带机器摘要选项运行时**必须**：

1. 只向标准输出写一个 JSON 对象，不写人类行；
2. JSON 含 `pass` / `fail` / `skip` / `rows` / `change_filter`（既有键保持）；
3. 新增 `overall`（整体三态）与 `segments`（`openspec` / `business` 两段）；
4. 每个 segment **必须**含 `status` / `pass` / `fail` / `skip` / `evaluated` / `failed_checks` / `skipped_checks`；
5. `rows` 每项含 `check` / `status` / `lines`；
6. 带活动 change 过滤时，`change_filter` 如实记录该名称。

### R2 兼容性与退出码

1. 不带机器摘要选项时，人类输出除分组三态标签外与既有行为一致；
2. 既有 per-check 判定与检查清单不变；
3. 退出码与文本同语义：`0` = 两组皆 pass；`1` = 任一 FAIL；`2` = 无 FAIL 但至少一组未评估；
4. 未知活动 change 仍判失败，并在机器摘要模式下输出失败行（退出码 1）；
5. 不新增第三方依赖。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 验证阶段 / 角色 | 分级 |
|-----------|--------|----------|----------|-----------------|------|
| VJ-R1-1 | JSON 形状与分组计数 | 命令执行 + json.load | 可解析；既有键齐；segments 两段字段齐全；计数与人类输出一致 | Phase 3 / 实现者 + 测试一体化 | fatal |
| VJ-R1-2 | 活动 change 过滤 | 命令执行 | `--json --change` 的 change_filter 正确 | Phase 3 / 测试一体化 | fatal |
| VJ-R2-1 | 人类输出与退出码兼容 | 命令对照 | 不带 --json 时既有检查清单不变；0/1/2 与文本一致 | Phase 3 / 测试一体化 | fatal |
| VJ-R2-2 | 未知 change 失败路径 | 命令执行 | JSON 含 change-filter FAIL；退出码 1 | Phase 3 / 测试一体化 | fatal |

## Definition of Done

- [ ] R1–R2 均有实现落点，Validation Matrix 每条 Requirement ≥ 1 行 fatal
- [ ] JSON 输出可被解析，既有键未改，新增 overall / segments 字段齐全
- [ ] 同输入下 JSON 与文本返回码一致（0/1/2）
- [ ] 未知 change 的 JSON 失败行与退出码已验证
- [ ] 人类输出与既有检查清单未改变
- [ ] 双向样本：正常 JSON 与失败 JSON 均有命令证据
- [ ] 规约内无文件路径与代码片段
- [ ] 非 Goals 未被误完成
