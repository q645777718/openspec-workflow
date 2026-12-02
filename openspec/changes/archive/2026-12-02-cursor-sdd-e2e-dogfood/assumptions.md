# Assumptions: cursor-sdd-e2e-dogfood

**Change**: `cursor-sdd-e2e-dogfood`
**Owner**: product-manager

| ID | 假设 | 依据 | 错了的影响 | 验证方式 | Owner | 状态 | 到期 |
|----|------|------|------------|----------|-------|------|------|
| A1 | 默认不改主线即可推进本轮 e2e；暴露实现洞则停住另开修复 change | 用户明确选择 Q2=A | 本轮无法过 G2/G3；需升档或新 change | 本轮 diff 范围；workpad Confusions | product-manager | validated | 2026-12-02 |
| A2 | Cursor 保持 H1 fallback；全程不声称原生弹窗 | `decision_ctl probe` + approval-profile | 证据不诚实 / 审批通道假绿 | `python3 scripts/decision_ctl.py probe --host cursor` | product-manager | validated | 2026-12-02 |
| A3 | G3 切片=复跑既有脚本 + change 内证据/台账即可按本轮约定验收 | 用户明确选择 Q3=A | fatal 形状仍可能挡住；届时按 A1 停住 | Phase 3 evidence/；verify 输出 | product-manager | validated | 2026-12-02 |
