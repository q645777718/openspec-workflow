# 隐私 / 计费评审

- 账本只记录 token/cost/usage 摘要，`redact()` 过滤密钥字段。
- 不存储用户原始输入全文；evidence 只存哈希与路径。
- 金额来自显式价格表或保守上限，`estimate=true` 明确标记；无价格且有成本预算时拒绝调用。
- 未接入真实供应商账单 ⇒ 对账结论为 NOT_EVALUATED。
