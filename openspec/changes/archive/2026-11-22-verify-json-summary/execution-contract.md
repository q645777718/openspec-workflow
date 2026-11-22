# 执行契约：verify-json-summary

- **Title**: T01 增加 --json 摘要输出
- **What it delivers**: `Report.json_payload`、CLI `--json` 分支、未知 change 的 JSON 失败行
- **执行者**: —
- **Blocked by**: —
- **Status**: done
- **attempt**: 1
- **DoD 层**: L3
- **落地文件集**:
  - `scripts/verify.py`
- **AS refs**: `VJ-R1-1`, `VJ-R1-2`, `VJ-R2-1`, `VJ-R2-2`
- **implementation notes**: 只改输出分支，不改检查逻辑；`selftest --json` 非目标
- **Acceptance criteria**:
  - [x] `all --json` 可被 `json.load` 解析
  - [x] 计数与人类输出一致
  - [x] 未知 change JSON 失败行 + exit 1
  - [x] 人类输出不变

## W0 — Walking Skeleton

- **DoD 层**: L3

`all --json` 最小端到端路径：运行检查 → JSON → stdout。

## 闭环门闩

闭环 N/A — 无跨 seam 业务主路径；单 CLI 输出增强。
