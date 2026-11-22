# Tasks: verify-honesty-and-scope

## 0. 扫读摘要

| 字段 | 内容 |
|------|------|
| 本轮要交付 | 校验三分计+双结论、`--change` 隔离、G3 绑定重钉（含 evidence、排除 workpad）、selftest、副本同步 |
| 票数 / 主路径 | 6 张；主路径 T01→T06 |
| 明确不做 | 不重钉 G4/G5 paths；不做半文件哈希 |

## 任务清单

- [x] T01 WORKFLOW + `openspec/config.yaml` G3 artifacts/paths + `docs/glossary.md` 机制术语
- [x] T02 `scripts/verify.py` 汇总三分计 + 双结论出口（任 FAIL ⇒ 非 0）
- [x] T03 `--change` 过滤接到全部 `change_dirs` 消费者
- [x] T04 G3 `gate_files` 覆盖 specs/contract/落地/evidence，排除 workpad；进度无关哈希
- [x] T05 selftest：共用清单；隔离 + 哈希 + 汇总/缺证据夹具；证据落入 `evidence/**`
- [x] T06 运行时副本同步（授权）或 advisory 死文档声明

## 依赖

```text
T01 → T02 → T03 → T04 → T05 → T06
```

## 显式不做（防止误勾）

- [ ] ~~重钉 G4/G5 paths~~（Non-Goals）
- [ ] ~~workpad 半文件哈希~~（Non-Goals）
