# 可证伪: CG-R3-1

## 种红

将 `templates/design.md` 中 `### 结构影响面证据（CodeGraph）` 改为占位标题。

```text
$ grep '### 结构影响面证据（CodeGraph）' templates/design.md
# → 无命中（RED_OK_missing）
```

## 回滚

恢复原标题。

```text
$ grep -n '### 结构影响面证据（CodeGraph）' templates/design.md
72:### 结构影响面证据（CodeGraph）
# → GREEN_OK
```
