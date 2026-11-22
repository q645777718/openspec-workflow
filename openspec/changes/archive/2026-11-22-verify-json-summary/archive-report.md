# Archive Report: verify-json-summary

**归档日**: 2026-11-22
**结论**: 完成并归档

## 交付摘要

- 校验器新增 `--json` 机器摘要：`change_filter` / `pass` / `fail` / `skip` / `rows`，`rows[]` 含 `check` / `status` / `lines`。
- JSON 分支只写 stdout 一个对象；退出码语义与人类输出分支一致（存在 FAIL ⇒ 1，否则 0）。
- 未知活动 change 在 JSON 模式下输出 `change-filter` 失败行并退出 1。
- 不新增第三方依赖；人类输出路径未改。
- 证据：`evidence/probe.md`（7 条命令实测）与 `evidence/coverage-matrix.md`（7 行，全部 passing）。

## 门禁

| gate | 结论 | verified |
|------|------|----------|
| G0 | pass | true |
| G2 | pass | true |
| G3 | pass | true |
| G4 | pass | true |
| G5 | pass（本归档） | true |

## 遗留风险

- 报告模板 `templates/review-report.md` 与 `templates/qc-report.md` 的 `**返工模式**（...）：` 写法不被 `_field` 解析器接受；本 change 的报告已改用裸字段，模板本身未在本 change 范围内修改（属独立缺陷，触发条件 = 下一次报告形状核对失败时）。
- `seed_sample_change()` 生成的 workpad 使用 `### 进度`，而 `check_metrics` 只识别 `## 进度`；已在本 change 手工修正，种子函数未改（属独立缺陷，触发条件 = 下一次使用种子夹具统计进度时）。
- 无 git 元数据，R2.1「人类输出不变」由代码路径比对 + 计数/结论实测支撑，非字节级 diff。
- `--json` 对 `selftest` / `record-skills` 静默忽略；help 文本已注明作用域，契约亦声明 `selftest --json` 非目标。

## L 项

- 无新增 L 项；沿用「证据必须仓库内可复跑」纪律。
