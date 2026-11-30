# Security Analysis: expert-context-governance

## 威胁模型

| 威胁 | 通道 | 缓解 | 残留风险 |
|---|---|---|---|
| 评审读取实现者会话 | FRESH_CONTEXT 上下文 | 控制器拒绝 session/handoff；worker 不接收 messages；污染扫描 | 无（本 change 范围内） |
| 下游读取私有推理 | ARTIFACT_ONLY | handoff 只含七字段；session 不跨专家 | 模型可能在 handoff 文本中自述私有内容；依赖污染扫描与评审 |
| Session 错配/重放 | SESSION_RESUME | task/owner/version/input/gate 五项校验；记录自哈希 | 本机文件系统信任边界 |
| 越权来源 | 角色权限 | allowed/forbidden 白黑名单；未声明即拒绝 | 角色定义需与 agents 文件一致 |
| 未授权写/读 | worker | 虚拟工具 + writePaths + 读清单；穿越/越权写整单拒绝 | 无 OS 沙箱时依赖 worker 进程边界；建议 Docker |
| 污染标记注入 | specs/handoff | 扫描 `[[IMPLEMENTER-PRIVATE]]` 等标记并拒绝 | 未列标记可能漏检（advisory） |
| 密钥泄漏 | 会话/证据 | 密钥只经子进程环境变量；session 不进候选/证据 | 宿主日志可能含 provider 错误（已脱敏） |

## 结论

失败关闭；未发现 P0/P1 未缓解项。跨机器 session 与人类评审替代不在本 change 范围。
