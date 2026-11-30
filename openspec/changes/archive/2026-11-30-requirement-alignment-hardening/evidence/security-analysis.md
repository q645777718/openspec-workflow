# Security Analysis

- 基线确认绑定真实 decision id；伪造/篡改哈希在 `requirements.verify` 与门禁拒绝。
- 来源枚举禁止 agent_inference 冒充 user_input（需 evidence/assumption）。
- 宿主交互：仅 host-native/terminal 用于 L3；agent-mediated 不允许。
- 阻塞问题/对抗项未关闭 ⇒ 基线不成立。
