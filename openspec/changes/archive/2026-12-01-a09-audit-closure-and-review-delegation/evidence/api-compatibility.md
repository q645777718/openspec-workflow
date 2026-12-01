# API Compatibility: a09-audit-closure-and-review-delegation

**Change**: `a09-audit-closure-and-review-delegation`
**Risk signal**: public-api-compat（hard）
**Owner**: `engineering-software-architect`

本文件核对本 change 对对外接口/数据的兼容性，依据 `ceccd63` 的 diff。

## 1. 新增对外入口（纯增量）

| 入口 | 类型 | 兼容性 |
|------|------|--------|
| `python3 scripts/decision_ctl.py resign --change-dir … --key-file … [--dry-run] [--json]` | 新 CLI 子命令 | 增量；不影响既有子命令 |
| `python3 scripts/verify.py archive [--change <name>]` | 新校验子命令 | 增量；只聚合 archive 段 |

## 2. 既有入口不变

- `decision_ctl` 既有子命令（`init/present/respond/verify/selfcheck/...`）签名与行为未改。
- `verify.py all` 等既有子命令未改语义；`archive` 为新增（不在 `all` 中执行，避免污染全量）。

## 3. 数据结构兼容

| 字段 | 变化 | 兼容性 |
|------|------|--------|
| `DecisionResponse.challenge` | 新增，默认 `""` | 旧记录缺该字段 ⇒ 反序列化默认空；`store.verify()` 在「期望挑战存在但记录为空」时判 problem（见迁移/回填）；`resign` 负责回填 |
| store meta `signed` / `key_id` / `resigned_at` | 新增/更新 | 旧 meta 缺则视为未签名（`signed` 默认 false），不破坏读取 |

- 判断：旧 store 可被读取；`resign` 后 challenge 补齐，`verify()` 才要求绑定——即「迁移后才强制」，未突然置既有数据为非法（除非期望挑战存在却长期未回填，此时属应迁移项）。

## 4. CLI 输出契约

- `resign --json` 返回 `{status, dry_run, key_id, records[], problems[]}`；`status` ∈ {PASS, FAIL}。
- 旧调用方无需改动（未改既有 stdout 结构）。

## 5. 结论

- 对外接口为**纯增量**，未破坏既有 CLI/数据读取；风险在于旧 store 未迁移前 challenge 绑定校验的触发条件（见 §3 与 data-migration-plan.md）。
