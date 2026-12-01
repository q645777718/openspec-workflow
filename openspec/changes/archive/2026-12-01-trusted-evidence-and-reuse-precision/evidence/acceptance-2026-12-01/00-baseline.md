# 验收基线（Step 0）

**日期**: 2026-12-01
**仓库**: `/Users/amireux/Documents/project/openspec-workflow`（Gitee `origin/master`）
**基线提交**: `1e3fb0e900e49327c300fffc02ca90ca96802e0c`
**提交说明**: `test(acceptance): 环境洁净度修复——sandbox 未达 enforcement 转 NOT_EVALUATED skip；git/历史依赖测试无 .git 时 skip`

## 工作区

- 提交前：20 项未提交改动（17 modified + 3 untracked）。
- 提交后：`git status --short` 为空（clean）。
- 本轮验收产生的证据写入 `evidence/acceptance-2026-12-01/`，会作为后续证据提交，不改变被测代码。

## 重打包

```bash
git archive --format=zip --prefix=openspec-workflow-master/ HEAD \
  -o /tmp/openspec-workflow-master-1e3fb0e.zip
```

| 项 | 值 |
|----|----|
| ZIP | `/tmp/openspec-workflow-master-1e3fb0e.zip` |
| SHA-256 | `520c1b9b2415ec2c0237d8c02b713a3c27da5c59e72254ab670424df1b3bbdcf` |
| 文件数 | 2757 |
| `.git` 条目 | 0（裸 ZIP） |

裸 ZIP 解包到 `/tmp/zip-acceptance/openspec-workflow-master` 后用于“无 `.git` 全量回归”。
