# 可证伪证据 SA-R4-1

## 基线
```
$ test -f templates/qc-report.md && echo EXISTS
EXISTS
```

## 种红：mv qc-report.md aside
```
$ test -f templates/qc-report.md; echo exit=$?
exit=1 RED as expected
```

## 回滚
```
EXISTS restored
```

**结论**：种红后文件缺失检测失败，回滚复绿。绑定 SA-R4-1。
