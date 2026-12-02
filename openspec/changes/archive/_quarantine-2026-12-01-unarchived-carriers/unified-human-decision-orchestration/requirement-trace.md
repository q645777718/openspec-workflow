# Requirement Trace: unified-human-decision-orchestration

## 0. 意图 → 需求映射

| INT | 意图 | REQ | 说明 |
|-----|------|-----|------|
| INT-1 | 核心决策可靠交互与授权 | R1–R8 | 九组件 + 矩阵 + 协议 + 暂停恢复 + 协调 + 安全 + 证据 |

## 1. 需求 → 设计/任务/验收/测试

| REQ | 设计 | 任务 | 验收样本 | 测试 |
|-----|------|------|----------|------|
| R1 | design §1 | T01/T02 | AS-UHD-01/13 | 单元：架构组件 |
| R2 | design §4 | T02 | AS-UHD-09/11 | 单元：probe/registry |
| R3 | design §0 D1 | T01 | AS-UHD-11/12 | 单元：policy/gate |
| R4 | design §2 | T01/T02 | AS-UHD-01 | 单元：broker/state |
| R5 | design §7 | T03 | AS-UHD-01/02/03/12 | 集成：wiring |
| R6 | design §5/§6 | T03 | AS-UHD-06/07/08 | 单元/集成：dedupe/resume |
| R7 | design §3/§5 | T01/T03 | AS-UHD-10 | 负向：security |
| R8 | design §6 | T05 | AS-UHD-14 | 验收/回归 |

## 2. 关键假设/风险/待决策状态

| ID | 类型 | 状态 | 理由 |
|----|------|------|------|
| A-1 | 假设 | 待验证 | 真实宿主交互依赖环境 |
| A-2 | 假设 | 已确认 | 同机共享文件系统 |
| RISK-SEC | 风险 | 已登记 | 同机防伪边界 |
| RISK-UI | 风险 | NOT_EVALUATED | 其他宿主未安装 |
