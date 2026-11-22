# Architecture: test-effectiveness-and-readability

## 上下文

规则集量具增强；无新运行时服务。

## 构件

| 构件 | 职责 |
|------|------|
| 模板集 | test-results / quality-metrics / test-strategy §5 / review 节 |
| 校验器 | test-evidence / quality-metrics；强化 coverage / refactor-log |
| 规则/配置 | AGENTS advisory；WORKFLOW 命令表与检查项；config G3 evidence 并集 |

## 决策

内嵌于既有 verify.py（不另起脚本进程依赖）。
