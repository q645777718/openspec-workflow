# 安全分析

| 面 | 风险 | 控制 | 剩余风险 |
|----|------|------|----------|
| 审批凭据 | 同机可读/伪造 host-mediated | nonce 单次、decision/run/input/gate 哈希绑定、trust 分级、跨 run 拒绝 | 无宿主签名/OS 隔离时无法密码学排除，已登记 |
| 密钥 | HMAC 密钥可能被读取 | 密钥只从仓库外 env/文件读取，不写入 change | 同机同权限仍可读 |
| Worker 直调 | 绕过门禁 | 直调产物无 run.json/audit/evidence，verify 判 NOT_STARTED/INCOMPLETE | 理论上可伪造整套运行元数据（同权限） |
| 注入 | 账本/证据路径 | 路径规范化、非 symlink、原子写 | — |
