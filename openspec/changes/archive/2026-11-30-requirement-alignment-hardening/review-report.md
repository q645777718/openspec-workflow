# Review Report: requirement-alignment-hardening

**Change**: `requirement-alignment-hardening`
**Fixed point**: working tree
**结论**: `pass`
**返工模式**：`—`
**attempt**: `1`
**被审产物集**: scripts/wf/requirements.py、scripts/req_ctl.py、flow_gate、verify、tests

## Standards
- 复用 wf 原子写与错误语义；失败关闭（A 类无证据拒绝、阻塞项拒绝基线）。
- 测试覆盖去重/篡改/失效/伪造。

### 本轴未覆盖
- 正确性缺陷：不由本轴判定；通道 = 独立测试。
- 安全专项/渗透：不由本轴判定；通道 = 架构级检查 + 安全专项。
- 性能退化：不由本轴判定；通道 = 性能基准（只出证据）。

## Spec
- R1–R15 有实现/测试；RA02/09/15 明示 PARTIAL。

### 本轴未覆盖
- 人类业务合理性：通道 = 独立需求评审。

## Architecture & Risk
- 状态机/台账/基线复用 decision/session；G0 入口拒绝缺失/篡改。
- 失败模式：伪造/跳阶段/恢复绕过均有拒绝路径。

### 隔离状态
- 独立 sub-agent：是（只读、新上下文）
- 只读工具：是
- 未隔离时不得宣称独立验证

### 本轴未覆盖
- 正确性缺陷：无归属角色（已知空白）。
- 安全漏洞：架构级检查不替代安全专项。
- 性能退化：性能基准只出证据。

## 闭合复核（2026-11-30）

- **RA08**：findings 现由 requirements store 承载并进入 `semantic-v2` 基线哈希；基线记录 `finding_ids` / `findings_digest`。证据：`tests/test_ra_hardening_closure.py`、`evidence/ra08-independent-review.json`、`evidence/ra15-requirements.json`（4 findings，含 blocking 阴性）。
- **RA14**：基线哈希由仓库外 HMAC 密钥签名；无密钥、签名不符、篡改后重算明文哈希均拒绝。证据：`tests/test_ra_hardening_closure.py::SignedBaselineTest`、`tests/test_requirement_gate.py::SignedGateTest`。
- **RA15**：新增独立全链 E2E（不是复用 CB14）；red→green、签名基线、知识更新、requirement gate PASS。证据：`scripts/e2e/ra_full_chain.py`、`evidence/ra15-full-chain.md`。
- **残余**：RA15 的确认环节由 harness 以 `terminal` trust 签发，真实宿主原生确认仍以 RA09 的 ZCode 证据为准；RA14 的生产密钥由用户负责放在仓库外。
- 结论仍只对三轴覆盖范围成立；不表示“代码没有问题”。
