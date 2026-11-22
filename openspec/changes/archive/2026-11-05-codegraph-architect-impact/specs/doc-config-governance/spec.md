# Delta for capability: doc-config-governance

## Purpose

将技能数量允许清单与权威口径从「29 = 24 + 5」更新为「30 = 24 + 5 + 1 本仓自建（codegraph-impact）」，并要求校验器允许清单同步。

## MODIFIED Requirements

### Requirement: 技能数量口径

系统 SHALL 以规则文档「专家与技能清单」为技能数量唯一定义点。口径 MUST 为：

**30 个技能 = 24 个上游内嵌技能 + 5 个 OpenSpec 自带技能 + 1 个本仓自建技能**。

允许清单片段 MUST 含「30 个技能」「24 个上游内嵌技能」「5 个 OpenSpec 自带技能」「1 个本仓自建技能」。  
规则文档 / 执行文档 / 引导文档 / 运行时协议中 MUST NOT 再使用「29 个技能」作为现行口径（归档历史除外）。  
校验器允许清单 MUST 与上述片段同步。

#### Scenario: 权威口径可检索

- **WHEN** 检索规则文档技能清单节
- **THEN** 命中「30 个技能」与「1 个本仓自建技能」且 `verify.py skill-count` PASS
