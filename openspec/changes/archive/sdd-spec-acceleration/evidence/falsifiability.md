# 可证伪证据 SA-R1-1

## 基线（种红前）
```
$ grep -n '填写顺序' templates/design.md
9:## 0. 填写顺序（AI 填 / 人工逐步确认）
```

## 种红
动作：删除标题行 `## 0. 填写顺序（AI 填 / 人工逐步确认）`
```
$ grep -n '填写顺序' templates/design.md || true
(no matches — RED as expected)
```

## 回滚
```
$ grep -n '填写顺序' templates/design.md
9:## 0. 填写顺序（AI 填 / 人工逐步确认）
```

**结论**：种红后检索失败，回滚后复绿。绑定 AS-id = SA-R1-1。
