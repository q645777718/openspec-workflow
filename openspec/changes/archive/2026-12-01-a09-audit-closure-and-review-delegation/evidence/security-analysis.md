# Security Analysis: a09-audit-closure-and-review-delegation

**Change**: `a09-audit-closure-and-review-delegation`
**Risk signals**: authz, security（hard，声明 high）
**Owner**: `engineering-software-architect`（分析）/ `engineering-code-reviewer`（复核，见 review-report.md）

本文件分析本 change 真实改动的安全面，依据为 commit `ceccd63` 的实际 diff，不覆盖未改动代码。

## 1. 改动面（真实 diff 点）

| 文件 | 改动 | 安全相关性 |
|------|------|-----------|
| `scripts/wf/decision/store.py` | `verify()` 新增 challenge 绑定校验：响应缺 challenge ⇒ problem；challenge 不匹配 ⇒ mismatch | 防重放/防错挑战复用 |
| `scripts/wf/decision/model.py` | `DecisionResponse` 新增 `challenge` 字段（默认空）与序列化 | 证据链完整性 |
| `scripts/wf/decision/broker.py` | `record()` 把 `challenge` 写入 response | 让响应可回绑呈现挑战 |
| `scripts/decision_ctl.py` | 新增 `resign`：校验 `record_sha256`→回填 challenge→重签→原子写→再 verify | 签名迁移完整性 |
| `eval/intent/runner/identity_verifier.py` | `reviewer in (runner, reviewer_id)` → `reviewer == runner` | 修复误判，收紧独立性判定 |
| `scripts/verify.py` | 新增 `archive` 子命令（归档门禁复算） | 归档证据对账 |

## 2. 威胁模型与对策

| 威胁 | 对策（真实实现） | fail-closed 证据 |
|------|------------------|------------------|
| 篡改决策记录 | `DecisionStore` 以 HMAC key 签名；`verify()` 校验 `record_sha256` 与签名 | record_sha256 不符 ⇒ problem（resign 中 `continue` 不覆盖） |
| 响应复用/错挑战 | 响应必须回填与 `presentation.challenge` 一致的 `challenge` | store.verify：缺 challenge / mismatch ⇒ problem（拒绝） |
| 自批（reviewer==runner） | identity_verifier 判定 `reviewer == runner` 即报 `identity.reviewer 等于 runner` | 修复前用 `in (runner, reviewer_id)` 会误伤 reviewer_id==runner 的合法场景；修复后语义精确 |
| L3 未 hash 绑定 | store.verify 仍要求 L3（非 CANCELLED/INVALIDATED/EXPIRED）具备 `input_hash`+`gate_hash` | 缺则 `L3 decision is not hash-bound` |
| 未签名 store 冒充已批 | `resign` 只重签、不重批：不改变 decision 状态，仅补签名/挑战 | `signed` 写 meta；`store.verify()` 复核 |

## 3. 密钥与身份

- 签名 key 经 `--key-file` 传入（不入库；用户作用域 `.config/openspec-workflow/decision.key`）。
- `identity_verified` 仍仅在 hmac/command/oidc/github 验证通过时为 true（未放宽）。

## 4. 结论

- 本 change 收紧了 challenge 绑定与身份独立性判定，未新增旁路，未弱化签名/身份断言。
- 残余风险：key 文件本身的安全性依赖用户作用域权限（本地文件，mode 600）；跨进程/远端身份提供方未纳入（见 risk-profile 升级触发条件）。

## 5. 覆盖测试

- `tests/test_unified_decision.py`：challenge 缺失/错挑战拒绝、L3 hash 绑定、agent-mediated 拒绝。
- `tests/test_identity_verifier.py`：reviewer==runner 判定。
