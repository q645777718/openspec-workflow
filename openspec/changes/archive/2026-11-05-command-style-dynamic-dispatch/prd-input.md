# PRD 输入归档（需求源模式 B）

change: `command-style-dynamic-dispatch`  
来源：本轮 SDD Phase 0 会话（用户调研 LangGraph 动态节点 → 选定 Command 式引入 SDD）  
日期：2026-11-05

## 原始诉求

参考 https://github.com/langchain-ai/langgraph 的动态节点调用，引入 SDD 工作流，避免流程写死；通过 worker 引入与动态分配子专家实现弹性编排。

## 用户已拍板边界

- 形态：Command 式（状态 + 下一跳），非 Send 并行 fan-out
- 不引入 LangGraph 运行时
- 保留串行派发与 WIP=1
