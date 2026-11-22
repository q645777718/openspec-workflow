# 可证伪证据 ADC-R1-1

检查器：`requirements-decomposition.md` 首行以 `# 需求拆解` 开头，且前 10 行含 `**需求源模式**`。

## 基线（种红前）
```
PASS: title 需求拆解 + 需求源模式 header
```

## 种红
动作：改标题并删除需求源模式行
```
FAIL: title=False mode=False
(exit non-zero — RED as expected)
```

## 回滚
```
PASS: title 需求拆解 + 需求源模式 header
```

**结论**：种红后检查器 FAIL，回滚后 PASS。绑定 AS-id = ADC-R1-1。覆盖 S-artifact「空与缺失」。
