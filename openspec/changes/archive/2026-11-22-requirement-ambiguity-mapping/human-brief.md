# 人读摘要: requirement-ambiguity-mapping

## 一句话问题

Phase 0 经常漏掉「两种合理解释会导向不同实现」的歧义，也缺少把缺口变成可判例子的纪律。

## 关键决策

| ID | 决策 | 为何这样选 |
|----|------|------------|
| D1 | 仅 medium+ 未知或 high+ 风险强制扫描 | 避免低风险 change 负担 |
| D2 | 来源四枚举，废弃「用户」 | 可区分明确/推断/推荐 |
| D3 | ambiguity-scan 默认 advisory | 与 intake/trace 一致，可用 --strict 升严 |

## 不做

- 不重写 grill-with-docs
- 不改上游技能
- 不做完整 Event Storm

## 验收一句话

ambiguity-scan 与 clarify 双绿；commands 含新子命令；selftest 抓住删节/越域/缺计数。

## 任务依赖概览

```text
T00 → T01 → T02 → T03 → T04
```
