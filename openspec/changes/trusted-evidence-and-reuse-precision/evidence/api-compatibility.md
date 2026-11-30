# 接口兼容性说明（trusted-evidence-and-reuse-precision）

## 1. 收紧的接口

| 接口 | 旧行为 | 新行为 | 兼容性 |
|------|--------|--------|--------|
| `code_assets.verify_applied(analysis, text)`（NEW） | 字段齐全 + `source/trust` 字符串即可 | 按 query_id 回读签名记录并核对 | 破坏性；旧分析必须重新执行搜索 |
| `code_assets.verify_applied`（REUSE/EXTEND/REFACTOR） | 同名声明可能被判为调用 | 声明优先拒绝；弱引用/歧义拒绝 | 破坏性（假阳性被移除） |
| `capabilities.resolve(change_dir)` | 自声明 legacy 可关闭能力 | 只认签名登记；新增 `_legacy_caps` | 破坏性（自声明不再生效） |
| `capabilities.is_current_profile` | 任意 legacy ⇒ False | 以 `decision_gate` 是否启用为准 | 语义收紧 |
| `verify.py reuse-first` | NEW 只查 hits/字段 | 调用 `verify_search_evidence` | 结论可能由 PASS 变 FAIL（正确收紧） |
| `flow_gate` codebase-aware | NEW 只查字段 | 额外做可信校验 | 结论可能由 PASS 变 FAIL（正确收紧） |

## 2. 新增接口

| 接口 | 用途 | 兼容性 |
|------|------|--------|
| `code_assets.record_search(..., change=None, task=None)` | 记录 change/task 绑定 | 新增可选参数 |
| `code_assets.verify_search_evidence(analysis)` | 门禁共用校验 | 新增 |
| `code_assets.lookup_search(target, query_id)` | 只读回放 | 新增 |
| `capabilities.register_legacy(...)` | 运维登记 | 新增 |
| `capabilities.verify_registry(repo_root)` | 登记自检 | 新增 |
| `scripts/legacy_ctl.py` | 登记运维命令 | 新增 |

## 3. 不受影响

- 预算/Tokens、审批/决策、审计证据、上下文隔离：本次未改其行为；回归测试通过。
- `new_change.py` 仍写 `capability_profile: current-2026-11` 与四项 true。

## 4. 结论

无 FE/BE/HTTP/MQ/事件跨端契约；变更限于仓库内 Python 模块与本地文件。所有收紧均为 fail closed，符合用户指令“不得自动降级为只看字段通过”。
