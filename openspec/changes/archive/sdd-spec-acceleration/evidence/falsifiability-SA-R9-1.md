# 可证伪证据 SA-R9-1

## 基线（三处）
```
== /Users/mjl/Documents/project/openspec-workflow-work/openspec-workflow-master ==
9:## 0. 填写顺序（AI 填 / 人工逐步确认）
== /Users/mjl/.cursor/openspec-workflow ==
9:## 0. 填写顺序（AI 填 / 人工逐步确认）
== /Users/mjl/.zcode/workspace/default/openspec-workflow ==
9:## 0. 填写顺序（AI 填 / 人工逐步确认）
```

## 种红：去掉 Cursor design 的填写顺序标题行
```
$ grep Cursor design 填写顺序 || true
(no matches — RED; 三处不一致)
```

## 回滚
```
9:## 0. 填写顺序（AI 填 / 人工逐步确认）
```

**结论**：种红后 Cursor 侧无命中（与权威源不一致），回滚复绿。绑定 SA-R9-1。
