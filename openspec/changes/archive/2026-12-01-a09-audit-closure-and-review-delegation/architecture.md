# Architecture: a09-audit-closure-and-review-delegation

**Change**: `a09-audit-closure-and-review-delegation`

## 1. Context / Container（C4）

主 Agent → decision_ctl → decision store；主 Agent → verify.py archive → 归档证据。

## 2. 关键路径时序

验收者 → decision_ctl verify → signed store；验收者 → verify.py archive → G0–G5。

## 3. 数据所有权与一致性边界

decision store 归 change 所有；归档证据只读；overlay 在新 change。

## 4. 失败模式与降级

签名失败/挑战不符/身份失败均 fail-closed。

## 5. 安全

信任边界为本地 OS 用户与外部 key；PII 无。
