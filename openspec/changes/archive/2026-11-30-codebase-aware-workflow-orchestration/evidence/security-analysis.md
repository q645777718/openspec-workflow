# Security Analysis

- 审批：L2/L3 + hash/trust/identity；本 change 6 条 host-native APPROVED。
- CodeGraph：安装期 consent；AUTO init 仅在有 consent；敏感路径过滤。
- 执行：worker/model Docker enforced；测试宿主运行如实记录。
- 伪造：REUSE 需候选源码证据；NEW 需 ≥2 检索；画像指纹可复算。
