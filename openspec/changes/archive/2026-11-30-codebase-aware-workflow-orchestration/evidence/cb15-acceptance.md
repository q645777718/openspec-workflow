# CB15 独立工作区验收（v3）

## 冻结方式

- 验收目录：`/Users/mjl/openspec-acceptance`
- 分支：`accept/codebase-aware`；冻结 commit = 该分支 HEAD（`git rev-parse HEAD`）
- 清单算法：
  1. 排除 `.git/.openspec/.codegraph/.flow/.decisions/.zcode/node_modules/target/__pycache__/.pytest_cache`；
  2. 再排除清单文件自身 `openspec/changes/codebase-aware-workflow-orchestration/evidence/acceptance-manifest-stable.txt`（避免自引用）；
  3. 按相对路径排序，每行 `<sha256>  <rel>`，对整份清单 sha256。
- 清单文件在验收树内：`evidence/acceptance-manifest-stable.txt`，可按上述算法复算。

## 必须复跑

```bash
cd /Users/mjl/openspec-acceptance
python3 scripts/verify.py all
python3 -m unittest discover -s tests -p 'test_*.py'
python3 -m unittest tests.test_codebase_aware_gate tests.test_project_cognition_entry tests.test_profile_cache
```

## v1/v2 问题与当前状态（v3 PASS）

- v1 发现并修复：CB09 旧证据、门禁无测试、架构注释误判、profile status、清单漂移。
- v2 RETURN：CB07/CB02 过度声称、CB15 证据过期 → 已修正（CB07 增加 Phase 2/4 实际 assemble；
  CB02 consent 前移到 targetctl init；清单与文档重生成）。
- 本 v3 冻结为最终候选；CB14 已补真实复用+合并+知识更新证据。

## 隔离披露

独立工作区 + 独立冻结提交 + 新上下文验收 Agent；同一机器/同一模型 provider，保留 git 历史
（无开发聊天上下文）。不冒充另一台机器。

## v3 实测（当前）

| 项 | 值 |
|---|---|
| 冻结 commit | `d0defaf8c223a1e5fd2a7737a92d831423e437bb` |
| 清单 | 2050 files，SHA256 `0465348d81b700f3951f9f820b81a02211d058dd233e8cf86d9b3d2c2218be75`（自排除清单文件；复跑 audit 后重算一致） |
| verify all | 43 PASS / 0 FAIL / 1 SKIP（clean tree 无 CodeGraph 索引） |
| 全量测试 | 376 tests OK（5 skipped） |
| 独立验收 | **PASS**（v3；两处文档陈旧已在验收后修正，未改代码） |

## v3 独立验收结论

新上下文验收 Agent：**VERDICT: PASS**，CB01–CB15 全部 PASS。

- `verify all`：43/0/1（clean tree 无索引，SKIP 如实）。
- 全量测试：376 OK（5 skipped）。
- 清单：2050 files / `0465348d…`，复算一致。
- 验收后仅修正两处文档陈旧（CB14 行、CB15 行与 CB14 指纹表述），未改代码；主仓最终 `verify all` 为 44/0/0。
