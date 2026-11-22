# 可证伪证据 ADC-R9-1

检查器：抽取 `### R9` 节正文须同时含「契约左移」「联调回修」「发布校验」，且全文含矩阵行 `ADC-R9-1`。

## 基线（种红前）
```
PASS: R9 body has three terms + ADC-R9-1 row
```

## 种红
动作：将 R9 节内三词改为 XXX/YYY/ZZZ
```
R9 body missing ['契约左移', '联调回修', '发布校验']
(exit non-zero — RED as expected)
```

## 回滚
```
PASS: R9 body has three terms + ADC-R9-1 row
```

**结论**：种红后检查器 FAIL，回滚后 PASS。绑定 AS-id = ADC-R9-1。
