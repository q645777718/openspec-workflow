# Data Migration Plan: a09-audit-closure-and-review-delegation

**Change**: `a09-audit-closure-and-review-delegation`
**Risk signal**: data-migration（hard）
**Owner**: `engineering-backend-architect` / 证据 `evidence/a09-decision-resign.json`

本文件描述 decision store「未签名 → 已签名」的迁移方案，实现依据为 `scripts/decision_ctl.py` 的 `resign`（commit `ceccd63`）。

## 1. 迁移对象

- 旧 decision store：`<change>/.decisions/`（gitignored 运行态，records `dec-*.json`）。
- 迁移前形态：记录可能未签名、`DecisionResponse.challenge` 为空（旧版本未回填）。
- 迁移后形态：每条记录 `record_sha256` 重算 + `signature` 以 decision key 签名；响应 `challenge` 回填至 `presentation.challenge`；store meta `signed=true`。

## 2. 迁移步骤（幂等、可 dry-run）

1. 读取 key（`--key-file`），构造 `DecisionStore(..., require_signature=True)`。
2. 逐条读取 `dec-*.json`，`sha256_canon(payload)` 与 `record_sha256` 比对：
   - 不符 ⇒ 记 problem 并 **跳过**（不覆盖，防篡改）。
3. challenge 回填：以 `presentation.challenge` 为期望；响应缺 challenge ⇒ 回填；已存且不一致 ⇒ 记 problem（拒绝）。
4. 重算 `after_sha256`，`store._sign(payload)` 产出签名；`--dry-run` 时只报告不写。
5. `_atomic_write` 原子落盘 + `store.event("decision-resigned", {before, after, backfilled, key_id})`。
6. 写 store meta `signed=true/key_id/resigned_at`，最后 `store.verify()` 复核。

## 3. 回填/双写策略

- 不双写：单 store 原地迁移；但保留每条记录的 `before_sha256 → after_sha256` 审计事件，可追溯。
- 幂等：对已签名且 challenge 一致记录重跑 `resign` 不改变内容（sha256 一致、签名一致），不产生副作用。
- dry-run：先 `--dry-run` 报告所有 problem，通过后再正式执行。

## 4. 迁移前哈希校验

- 每个记录在迁移前校验 `record_sha256 == sha256_canon(payload)`；不符即拒绝该条。迁移后事件日志记录 before/after 哈希。

## 5. 证据

- `evidence/a09-decision-resign.json`：记录迁移结果（status/key_id/records[before,after,backfilled]/problems）。
- 结果：`decision_ctl verify` 带 key `verified:true`（见 `evidence/a09-acceptance-summary.md`、A09-1 验证项）。

## 6. 回退依据

- 见 `evidence/rollback-plan.md`：迁移只在再 `verify()` 成功时保留 meta 变更；失败路径见回滚方案。
