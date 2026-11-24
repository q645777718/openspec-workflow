# Acceptance Attack List

| ID | 攻击 | 严重度 | 角色 | 状态 | 关闭依据 |
|----|------|--------|------|------|----------|
| ATK-1 | 业务票写整表 N/A 偷懒 | high | adversary | 覆盖 | 语义审查 + 词汇表 Avoid |
| ATK-2 | 只写 CodeGraph 无复用行号 | high | adversary | 覆盖 | path:line 核 / AS-H3 |
| ATK-3 | 改 implement 技能「顺便」 | critical | adversary | 覆盖 | Non-Goals + skills 基线 |
