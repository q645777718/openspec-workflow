# Design: business-closed-loop-check

**Change**: `business-closed-loop-check`  
**范围权威**: proposal + 需求拆解  
**前置假设**: 用户授权一路落地至归档；目标仓 CodeGraph 在业务 change 可用

> 用户 `/sdd` 授权按设计落地：S1–S5 **human-ok**。

## 0. 填写顺序

| 步 | 状态 |
|----|------|
| S1–S5 | **human-ok** |

## 1. Architecture Overview

```text
[IX/AS hops] → [business-closed-loop-check]
                    → [CodeGraph explore]
                    → [evidence/closed-loop.md]
                    → [verify.py closed-loop] → G3
```

**结构影响面证据**：本 change 为规则集 → **N/A + 理由**。

## 2. QAS

| QAS | 刺激 | 响应 | fitness |
|-----|------|------|--------|
| QAS-1 | 跨 seam 有 IX | hop 表产出 | `verify.py closed-loop` |
| QAS-2 | BROKEN 无 ACCEPT | G3/形状 FAIL | 种红 |
| QAS-3 | 规则集无运行时主路径 | 闭环 N/A | 契约声明 |

## 3. Candidates

采纳：薄技能 + CodeGraph + 形状校验（否决 vendor 整包）。

## 4. Seams

| Seam | 删除测试 |
|------|----------|
| S-HopEvidence | 删 hop 节 → closed-loop FAIL |
| S-SkillBCL | 删技能 → closed-loop FAIL |
| S-VerifyCL | 有 BROKEN 无 ACCEPT → FAIL |

## 5–14

失败模式见技能不可用出口。API/DDL：**N/A**。W0：**N/A**（规则集；以 closed-loop 种红为闭环）。落地：模板→技能→verify→计数→同步。
