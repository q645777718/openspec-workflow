# Tasks: verify-json-summary

## 0. 扫读摘要

| 字段 | 内容 |
|------|------|
| 本轮要交付 | `verify.py --json` 摘要输出 |
| 票数 / 主路径 | 1 张；T01 |
| 明确不做 | schema 版本、selftest --json、门禁语义变更 |

## 任务清单

- [x] T01 增加 `Report.json_payload` 与 CLI `--json` 分支；验证 JSON 可解析、计数一致、退出码不变
