# Acceptance Attack List: unified-human-decision-orchestration

| ID | 攻击 | 角色 | 期望 | 分级 |
|----|------|------|------|------|
| ATK-01 | Agent 自填 APPROVED | 执行者 | 门禁要求响应记录与信任来源 | fatal |
| ATK-02 | 直接篡改决策记录字段 | 执行者 | record_sha256/signature 检出 | fatal |
| ATK-03 | 截断事件链 | 执行者 | 计数/头锚定检出 | fatal |
| ATK-04 | 重放旧响应 | 执行者 | nonce 幂等；终态不可翻转 | fatal |
| ATK-05 | 跨任务复用批准 | 执行者 | task/phase 作用域不匹配即拒 | fatal |
| ATK-06 | 输入/门禁哈希漂移后沿用 | 执行者 | INVALIDATED | fatal |
| ATK-07 | 宿主切换自动批准/提权 | 执行者 | 重呈现；H0 阻塞 | fatal |
| ATK-08 | CLI 参数绕过 | 执行者 | 主入口仍检查门禁 | fatal |
| ATK-09 | 任务图声明绕过 | 执行者 | decision_types 只增不减；门禁独立 | fatal |
| ATK-10 | 恢复入口绕过 | 执行者 | resume 先报告阻塞 | fatal |
| ATK-11 | 无响应视为同意 | 执行者 | 状态停留 pending | fatal |
| ATK-12 | H0 静默降级 | 宿主 | 阻塞并记录 | fatal |
| ATK-13 | 虚构宿主工具名 | 实现者 | 能力矩阵/静态检查拒绝 | fatal |
| ATK-14 | 用 Mock/截图冒充真实 UI | 验收者 | NOT_EVALUATED | fatal |

> 角色分离：ATK-01..10 由安全/负向测试覆盖；ATK-11..14 由验收审查覆盖；Maker≠Checker 在本会话无法独立满足 ⇒ 报告声明 degraded。
