# PRD 输入（需求源模式 B · 本会话归档）

**Change**: `tdd-readability-hardening`  
**来源**: 用户指出 TDD 实现阶段喜欢堆大量构造函数，可读性差；希望按「恢复 RGR + 构造/Fixture 纪律」设计走完整 SDD。

## 问题陈述

本流水线 Phase 3 的 `tdd` skill 写明 **「Refactoring is not part of the loop」**（把重构推迟到 code-review）。  
结果：Green 阶段的「最短可过代码」——尤其是冗长构造注入与测试里裸 `new`——缺少每 slice 的收口，可读性持续恶化。

## 上轮设计草案（待 Phase 0 裁定）

1. 每 slice 必须走完 **Refactor**（不再把结构债攒到 Phase 4）
2. 生产侧：只注入边界/非确定性依赖；领域对象用命名工厂 / 参数对象
3. 测试侧：Factory / Test Data Builder / Object Mother；禁止测试堆满裸构造
4. 与既有 `codebase-design`（深模块）显式挂钩
5. V1 **不**新建独立 skill（优先补丁/规则层口径）

## 参考来源（外部，非范围权威，仅灵感）

- obra/superpowers · test-driven-development（完整 RGR）
- kambleakash0/agent-skills · incremental-tdd + deep-modules
- SkillMedev · test-data-builder；sarven/unit-testing-tips（Object Mother / Builder）
