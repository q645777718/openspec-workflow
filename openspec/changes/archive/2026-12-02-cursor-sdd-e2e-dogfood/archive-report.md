# Archive Report: cursor-sdd-e2e-dogfood

**Change**: `cursor-sdd-e2e-dogfood`
**Archived**: 2026-12-02
**Type**: Type A Cursor SDD e2e dogfood（控制面通跑；非产品代码）

## 结果

- 宿主：Cursor H1 fallback；`decision_ctl probe --host cursor` → level=H1；**未**声称原生弹窗。
- 门禁：G0 / G2 / G3 / G4 台账均有 `pass` + `verified=true` + baseline-hash；G5 待 L3 `release_irreversible` 绑定后写入。
- Phase 3：复跑既有脚本；证据在 `evidence/`（含 `replay-commands.txt`、`g3-integration-check.md`、`host-probe.json`）。
- H1：Phase 3 前 privilege=`none` / budget=`hold` / rollback=`first-run` 已批。
- 范围：无新业务能力、无默认主线实现修改、无新增可执行程序（Q2/Q3）。

## 同步

- 变更局部规约 `specs/cursor-sdd-e2e-dogfood/spec.md` → 共享规约 `openspec/specs/cursor-sdd-e2e-dogfood/`（见 `sync-report.md`）。

## 已知限制 / advisory

- Phase 0 `REQ-n` 与规约 `R-n` 编号不对齐（以 spec R/V 为验收权威）。
- `test-evidence` advisory：安全 N/A 理由、故障注入状态域、coverage `static-check` 类型。
- G4 契约「落地文件集」不可解析为静态集 ⇒ G4 台账记语义审查不可复算（不判失败）。

## 结论声明

本归档证明：**在 Cursor H1 回退下，本流水线可走完 G0→G5 狗粮路径**。不宣称产品代码正确性、安全渗透或性能达标。
