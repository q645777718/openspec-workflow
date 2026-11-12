# Design: acceptance-coverage-anti-lazy

## Architecture Overview

在既有 Phase 1 协同面上加一条 **完备度流水线**（不改 6 阶段）：

```
规约判据 → [样本作者] 等价类清单 → 验收样本（映射行）
                ↓
         [验收对抗者] 缺口攻击清单（high/low）
                ↓
         关闭（补样本 / 改上游 / 推迟）+ 活库勾选
                ↓
              G2 机械核对
```

## Seams

| Seam | 说明 |
|------|------|
| S-inventory | 清单形状、映射、推迟 |
| S-adversary | 对抗专家边界与产物 |
| S-close | 关闭动作与严重度规则 |
| S-probes | 活库存在性与勾选 |
| S-gate | G2 / 配置清单 / verify 接线 |
| S-density | advisory 密度公式 |

## Key Decisions

1. 对抗者 = 新专家 `testing-acceptance-adversary`（自建）  
2. high 触发：资金 / 权限越权 / 持久数据丢失或损坏 / 跨租户隔离 / 对外 API·契约破坏  
3. 活库默认落点（目标项目）：`docs/testing/missed-test-probes.md`（可在 design 声明替代路径，但必须仓内可版本管理）  
4. 清单与攻击清单落在 change 目录，不进 specs/  

## 结构影响面

N/A — 本 change 仅改规则集文档/专家/校验器，无目标产品代码 seam。

## 落地顺序

专家文件 → 规约 → 配置/模板/词汇表/WORKFLOW/AGENTS → verify → 运行时副本同步  
