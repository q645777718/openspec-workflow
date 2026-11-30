# CB09 程序化门禁：接线与实测

> 本文件按**当前冻结代码**重生成；此前的旧输出（含 `DEGRADED … exit=0`）已作废。

## 门禁逻辑

`flow_gate.py::_codebase_aware_gate()` 对声明 `codebase_aware: true` 的 change，在 Phase 1–5 入口强制：

1. 项目画像存在 + 指纹新鲜（缺失/过期 ⇒ FAIL）；
2. 架构画像存在 + 无违规依赖 + 指纹新鲜；
3. `evidence/reuse-analysis.json` 存在、实际检索 ≥2、REUSE 有候选源码、NEW 有理由；
4. 索引生命周期状态存在且指纹匹配（缺失 ⇒ FAIL）。

## 实测（主仓，已有 consent + 1.6.4 索引）

```text
$ python3 scripts/flow_gate.py phase --change-dir <change> --phase 1
PASS: phase-1
  · 规则包已加载：['core', 'phase-1']；35178 tokens（approx:cjk+ascii/4）
  · 人工决策门禁: enforced（无阻塞）
exit=0
```

## 负样本（同一入口）

```text
# 删除 .openspec/project-profile.json
FAIL: phase-1
  ✗ codebase-aware: 缺项目画像（先运行 targetctl.py profile）
exit=1

# 伪造复用：decision=REUSE 但 candidates=[]
FAIL: phase-1
  ✗ codebase-aware: 复用结论缺候选源码证据
exit=1

# 恢复后
PASS: phase-1
exit=0
```

## 干净工作区（无 `.codegraph/`）

```text
FAIL: phase-1
  ✗ codebase-aware: 无索引生命周期状态 ⇒ 先在 start 自动 init 或授予 consent（不得无索引继续）
exit=1
```

这是**预期行为**：冻结树不携带 `.codegraph` 与 per-target consent；正路径要求先在目标环境
`start`（有 consent 自动 init）或授权后 init。**不得**把干净树的这个 FAIL 写成 PASS。

## 主流程测试

`tests/test_codebase_aware_gate.py`：
- opted-in + 缺画像 ⇒ 非 PASS；
- 未 opted-in ⇒ PASS（不影响存量 change）。
