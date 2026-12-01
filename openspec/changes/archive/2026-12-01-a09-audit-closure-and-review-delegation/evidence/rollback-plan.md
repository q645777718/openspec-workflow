# Rollback Plan: a09-audit-closure-and-review-delegation

**Change**: `a09-audit-closure-and-review-delegation`
**Risk signal**: irreversible（hard）
**Owner**: `engineering-backend-architect`

`resign` 是对 decision store 的**不可逆内容改写**（签名与 challenge 回填）。本文件给出回滚与保全方案，依据 `scripts/decision_ctl.py` 实现。

## 1. 不可逆点

- `resign` 非 dry-run 时以 `_atomic_write` 覆盖 `dec-*.json` 并更新 store meta（`signed=true`）。
- 覆盖前的内容以 `before_sha256` 记入 `decision-resigned` 审计事件。

## 2. 保全措施（写前）

1. **迁移前哈希校验**：`record_sha256 == sha256_canon(payload)` 才处理，否则跳过（不覆盖）。
2. **原子写**：`_atomic_write` 避免半写损坏。
3. **审计事件**：每条记录 `before_sha256 → after_sha256` 落 event log，可逐条追溯。
4. **dry-run 前置**：先 `resign --dry-run` 报告全部 problem，0 problem 再正式执行。
5. **迁移前快照**：`evidence/a09-decision-resign.json` 记录迁移结果；原 store 可由 runtime bundle（`openspec/runtime-bundles/`）恢复。

## 3. 回滚步骤

1. 若 `store.verify()` 在 resign 后失败：停止，不继续后续门禁。
2. 从 runtime bundle `__decisions__/` 恢复原 `dec-*.json` 与 `store.json`（`python3 scripts/runtime_restore.py restore --bootstrap`），覆盖被改记录。
3. 复核：`decision_ctl verify`（不带本次新签名）/审计事件前态，确认回到迁移前哈希。
4. 若只部分记录迁移：因逐条 `continue` 跳过问题记录且每步原子，未处理记录保持原样，可按事件日志定位并逐条回退。

## 4. 不可逆性声明

- 删除审计事件或 runtime bundle 后，原始 before/after 追溯能力下降；因此 bundle 与 event log 必须随归档保留（见 `evidence/runtime-copy-status.md`）。
- 本 change 未提供「in-place 反向重签为未签名」入口（有意：不弱化签名）；回滚依赖 bundle 快照。
